from __future__ import annotations

import hashlib
import math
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
WEB_DIR = BASE_DIR / "web"
DEFAULT_DATASET_PATH = BASE_DIR / DEFAULT_CSV_PATH
MAX_WEB_SIZE = 10000
MAX_SIZES = 100
DEFAULT_RUNS = 3
SEARCH_LIMIT = 1000
LOCK_PATH = Path(tempfile.gettempdir()) / f"{BASE_DIR.name}-benchmark.lock"


def _asset_version() -> str:
    digest = hashlib.sha256()
    for name in ("app.js", "style.css"):
        path = WEB_DIR / name
        if path.is_file():
            digest.update(path.read_bytes())
    return digest.hexdigest()[:12]


ASSET_VERSION = _asset_version()


def _serialize_transactions(
    transactions: Sequence[Transaction],
) -> list[dict[str, Any]]:
    return [{"row_id": row_id, "amount": amount} for row_id, amount in transactions]


def _parse_amount(text: str, label: str) -> float:
    try:
        value = float(text.strip().replace(",", "."))
    except ValueError as exc:
        raise ValueError(f"{label} harus berupa angka.") from exc
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{label} harus berupa angka non-negatif.")
    return value


def _parse_amount_range(raw: Any) -> tuple[float, float]:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Nominal wajib diisi.")
    parts = raw.strip().split("-")
    if len(parts) == 1:
        value = _parse_amount(parts[0], "Nominal")
        return value, value
    if len(parts) == 2:
        low = _parse_amount(parts[0], "Batas awal")
        high = _parse_amount(parts[1], "Batas akhir")
        if low > high:
            raise ValueError("Batas awal tidak boleh lebih besar dari batas akhir.")
        return low, high
    raise ValueError("Format nominal harus berupa nilai atau rentang awal-akhir.")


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


def _parse_size_value(raw: Any, max_size: int) -> int:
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


def _parse_sizes(payload: dict[str, Any], max_size: int) -> list[int]:
    raw = payload.get("sizes")
    if raw is None:
        return [_parse_size_value(payload.get("n"), max_size)]
    if not isinstance(raw, list):
        raise TypeError("Ukuran input sizes harus berupa daftar.")
    if not raw:
        raise ValueError("Isi minimal satu ukuran input.")
    sizes: list[int] = []
    for item in raw:
        n = _parse_size_value(item, max_size)
        if n not in sizes:
            sizes.append(n)
    if len(sizes) > MAX_SIZES:
        raise ValueError(f"Jumlah ukuran input terlalu banyak; maksimal {MAX_SIZES}.")
    return sorted(sizes)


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
        static_folder=str(WEB_DIR),
        static_url_path="/static",
        template_folder=str(WEB_DIR),
    )
    app.config["DATASET_SIZE"] = len(dataset)
    app.config["MAX_SIZE"] = effective_max
    app.config["RUNS"] = DEFAULT_RUNS

    @app.get("/")
    def index() -> Any:
        return render_template(
            "index.html",
            max_size=effective_max,
            dataset_size=len(dataset),
            max_sizes=MAX_SIZES,
            asset_version=ASSET_VERSION,
        )

    @app.post("/api/search")
    def search() -> Any:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Body request harus berupa JSON."), 400
        try:
            low, high = _parse_amount_range(payload.get("query"))
        except (TypeError, ValueError) as exc:
            return jsonify(error=str(exc)), 400

        matches: list[dict[str, Any]] = []
        total = 0
        for row_id, amount in dataset:
            if low - 1e-9 <= amount <= high + 1e-9:
                total += 1
                if len(matches) < SEARCH_LIMIT:
                    matches.append({"row_id": row_id, "amount": amount})
        return jsonify(results=matches, total=total, limit=SEARCH_LIMIT)

    @app.post("/api/benchmark")
    def benchmark() -> Any:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Body request harus berupa JSON."), 400

        try:
            sizes = _parse_sizes(payload, effective_max)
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
            preview_n = max(sizes)
            scenario_data = generate_scenario(
                dataset, preview_n, scenario=scenario, seed=42
            )
            preview = {
                "source": "creditcard.csv",
                "dataset_size": len(dataset),
                "scenario": scenario,
                "sample_size": preview_n,
                "before": _serialize_transactions(scenario_data),
                "after": _serialize_transactions(
                    sorted(scenario_data, key=lambda pair: pair[1])
                ),
            }
            results: list[dict[str, Any]] = []
            for n in sizes:
                results.extend(
                    run_benchmark_case(
                        dataset,
                        n,
                        scenario=scenario,
                        algorithms=algorithms,
                        runs=runs,
                        aggregate="median",
                    )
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
                    "scenario": result["scenario"],
                    "n": result["n"],
                    "time_ms": result["time_ms"],
                    "comparisons": result["comparisons"],
                    "max_depth_or_stack": result["max_depth_or_stack"],
                    "status": status,
                }
            )

        series_points: dict[str, list[dict[str, Any]]] = {
            algorithm: [] for algorithm in algorithms
        }
        for result in serialized:
            if result["status"] == "OK":
                series_points[result["algorithm"]].append(
                    {"n": result["n"], "time_ms": result["time_ms"]}
                )
        series = [
            {"algorithm": algorithm, "points": series_points[algorithm]}
            for algorithm in algorithms
        ]
        return jsonify(
            n=sizes[0],
            sizes=sizes,
            results=serialized,
            series=series,
            runs=runs,
            preview=preview,
        )

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
