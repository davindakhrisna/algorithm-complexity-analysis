from __future__ import annotations

import tempfile
import threading
from collections.abc import Sequence
from pathlib import Path
from typing import Any

try:
    import fcntl
except ImportError:
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None

from flask import Flask, jsonify, render_template, request

from src.benchmark import ALGORITHMS, DEFAULT_SCENARIOS, run_benchmark_case
from src.data_loader import (
    DEFAULT_CSV_PATH,
    Transaction,
    generate_scenario,
    load_transactions,
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATE_DIR = BASE_DIR / "templates"
DEFAULT_DATASET_PATH = BASE_DIR / DEFAULT_CSV_PATH
MAX_WEB_SIZE = 10000
DEFAULT_RUNS = 3
PREVIEW_LIMIT = 5
LOCK_PATH = Path(tempfile.gettempdir()) / f"{BASE_DIR.name}-benchmark.lock"


def _serialize_preview(transactions: Sequence[Transaction]) -> list[dict[str, Any]]:
    return [
        {"row_id": row_id, "amount": amount}
        for row_id, amount in transactions[:PREVIEW_LIMIT]
    ]


def _acquire_file_lock(path: Path) -> Any | None:
    handle = path.open("w", encoding="utf-8")
    if fcntl is not None:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.close()
            return None
        return handle
    if msvcrt is not None:
        handle.write("0")
        handle.flush()
        handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            handle.close()
            return None
    return handle


def _release_file_lock(handle: Any) -> None:
    try:
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        elif msvcrt is not None:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    finally:
        handle.close()


def _parse_algorithms(payload: dict[str, Any]) -> list[str]:
    raw = payload.get("algorithms")
    if raw is None:
        return ["iterative", "recursive"]
    if isinstance(raw, str):
        raw_list = [raw]
    elif isinstance(raw, list):
        raw_list = raw
    else:
        raise TypeError("algorithms harus berupa daftar.")

    if not raw_list:
        raise ValueError("Pilih minimal satu algoritma.")

    seen: list[str] = []
    for item in raw_list:
        if not isinstance(item, str) or item not in ALGORITHMS:
            raise ValueError(
                f"Algoritma tidak dikenal: {item!r}. Pilih iterative atau recursive."
            )
        if item not in seen:
            seen.append(item)
    return seen


def _parse_size(payload: dict[str, Any], max_size: int) -> int:
    raw = payload.get("n")
    if raw is None or raw == "":
        raise ValueError("Ukuran input n wajib diisi.")
    if isinstance(raw, bool):
        raise TypeError("Ukuran input n harus berupa bilangan bulat.")
    try:
        if isinstance(raw, float) and not raw.is_integer():
            raise ValueError
        n = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError("Ukuran input n harus berupa bilangan bulat.") from exc
    if n < 1:
        raise ValueError("Ukuran input n harus minimal 1.")
    if n > max_size:
        raise ValueError(
            f"Ukuran input n terlalu besar; maksimal {max_size} baris dataset."
        )
    return n


def create_app(
    data: Sequence[Transaction] | None = None,
    *,
    dataset_path: str | Path = DEFAULT_DATASET_PATH,
    max_size: int = MAX_WEB_SIZE,
) -> Flask:
    dataset = list(data) if data is not None else load_transactions(dataset_path)
    effective_max = min(max_size, len(dataset))
    benchmark_lock = threading.Lock()

    app = Flask(
        __name__,
        static_folder=str(STATIC_DIR),
        static_url_path="/static",
        template_folder=str(TEMPLATE_DIR),
    )
    app.config["DATASET_SIZE"] = len(dataset)
    app.config["MAX_SIZE"] = effective_max
    app.config["RUNS"] = DEFAULT_RUNS
    sample_transactions = ", ".join(
        f"({row_id}, {amount:g})" for row_id, amount in dataset[:5]
    )

    @app.get("/")
    def index() -> Any:
        return render_template(
            "index.html",
            max_size=effective_max,
            dataset_size=len(dataset),
            sample_transactions=sample_transactions,
        )

    @app.post("/api/benchmark")
    def benchmark() -> Any:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Body request harus berupa JSON."), 400

        try:
            n = _parse_size(payload, effective_max)
            algorithms = _parse_algorithms(payload)
            scenario = payload.get("scenario", "random")
            if not isinstance(scenario, str) or scenario not in DEFAULT_SCENARIOS:
                raise ValueError(
                    "Skenario tidak dikenal; pilih random, sorted_asc, "
                    "sorted_desc, atau nearly_sorted."
                )
        except (TypeError, ValueError) as exc:
            return jsonify(error=str(exc)), 400

        if not benchmark_lock.acquire(blocking=False):
            return (
                jsonify(error="Benchmark lain sedang berjalan. Tunggu hingga selesai."),
                429,
            )
        file_lock = _acquire_file_lock(LOCK_PATH)
        if file_lock is None:
            benchmark_lock.release()
            return (
                jsonify(error="Benchmark lain sedang berjalan. Tunggu hingga selesai."),
                429,
            )
        runs = int(app.config["RUNS"])
        try:
            scenario_data = generate_scenario(dataset, n, scenario=scenario, seed=42)
            preview = {
                "source": "creditcard.csv",
                "dataset_size": len(dataset),
                "scenario": scenario,
                "sample_size": n,
                "before": _serialize_preview(scenario_data),
                "after": _serialize_preview(
                    sorted(scenario_data, key=lambda pair: pair[1])
                ),
            }
            results = run_benchmark_case(
                dataset,
                n,
                scenario=scenario,
                algorithms=algorithms,
                runs=runs,
                aggregate="median",
            )
        finally:
            _release_file_lock(file_lock)
            benchmark_lock.release()
        serialized: list[dict[str, Any]] = []
        for result in results:
            status = "OK"
            if result["status"] == "RecursionError":
                status = "gagal (RecursionError)"
            serialized.append(
                {
                    "algorithm": result["algorithm"],
                    "n": result["n"],
                    "time_ms": result["time_ms"],
                    "comparisons": result["comparisons"],
                    "max_depth_or_stack": result["max_depth_or_stack"],
                    "status": status,
                }
            )

        series = [
            {
                "algorithm": result["algorithm"],
                "points": (
                    []
                    if result["status"] != "OK"
                    else [{"n": n, "time_ms": result["time_ms"]}]
                ),
            }
            for result in serialized
        ]
        return jsonify(
            n=n,
            results=serialized,
            series=series,
            runs=runs,
            preview=preview,
        )

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
