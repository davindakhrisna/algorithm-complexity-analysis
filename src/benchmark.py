from __future__ import annotations

import argparse
import csv
import statistics
import time
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import Any

from src.data_loader import (
    DEFAULT_CSV_PATH,
    Transaction,
    generate_scenario,
    generate_scenarios,
    load_transactions,
)
from src.quicksort import quicksort_iterative, quicksort_recursive

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS_PATH = REPO_ROOT / "results" / "benchmark_results.csv"
DEFAULT_SIZES = (500, 1000, 2000, 5000, 10000)
DEFAULT_SCENARIOS = ("random", "sorted_asc", "sorted_desc", "nearly_sorted")
DEFAULT_ALGORITHMS = ("iterative", "recursive")
DEFAULT_RUNS = 3
RESULT_FIELDS = (
    "scenario",
    "n",
    "algorithm",
    "time_ms",
    "comparisons",
    "max_depth_or_stack",
    "status",
)

ALGORITHMS: dict[str, Callable[[list[Transaction]], dict[str, int]]] = {
    "iterative": quicksort_iterative,
    "recursive": quicksort_recursive,
}


def _aggregate(values: Sequence[float], method: str) -> float:
    if method == "mean":
        return statistics.mean(values)
    if method == "median":
        return statistics.median(values)
    raise ValueError(f"unknown aggregate method: {method!r}")


def benchmark_algorithm(
    data: Sequence[Transaction],
    algorithm: str,
    *,
    runs: int = DEFAULT_RUNS,
    aggregate: str = "mean",
) -> dict[str, Any]:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unknown algorithm: {algorithm!r}")
    if runs < 1:
        raise ValueError("runs must be at least 1")

    sort_fn = ALGORITHMS[algorithm]
    times_ms: list[float] = []
    comparisons: int | None = None
    max_depth_or_stack: int | None = None
    status = "OK"

    for _ in range(runs):
        items = list(data)
        started = time.perf_counter()
        try:
            metrics = sort_fn(items)
        except RecursionError:
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return {
                "algorithm": algorithm,
                "time_ms": round(elapsed_ms, 4),
                "comparisons": None,
                "max_depth_or_stack": None,
                "status": "RecursionError",
            }
        times_ms.append((time.perf_counter() - started) * 1000.0)
        comparisons = metrics["comparisons"]
        if "max_depth" in metrics:
            max_depth_or_stack = metrics["max_depth"]
        else:
            max_depth_or_stack = metrics["max_stack_size"]

    return {
        "algorithm": algorithm,
        "time_ms": round(_aggregate(times_ms, aggregate), 4),
        "comparisons": comparisons,
        "max_depth_or_stack": max_depth_or_stack,
        "status": status,
    }


def run_benchmark_case(
    data: Sequence[Transaction],
    n: int,
    *,
    scenario: str = "random",
    algorithms: Iterable[str] = DEFAULT_ALGORITHMS,
    runs: int = DEFAULT_RUNS,
    aggregate: str = "median",
    seed: int = 42,
) -> list[dict[str, Any]]:
    selected = tuple(algorithms)
    if not selected:
        raise ValueError("at least one algorithm must be selected")
    for algorithm in selected:
        if algorithm not in ALGORITHMS:
            raise ValueError(f"unknown algorithm: {algorithm!r}")

    scenario_data = generate_scenario(data, n, scenario, seed=seed)
    results: list[dict[str, Any]] = []
    for algorithm in selected:
        result = benchmark_algorithm(
            scenario_data, algorithm, runs=runs, aggregate=aggregate
        )
        results.append({"n": n, "scenario": scenario, **result})
    return results


def run_benchmark(
    data: Sequence[Transaction],
    *,
    sizes: Sequence[int] = DEFAULT_SIZES,
    scenarios: Sequence[str] = DEFAULT_SCENARIOS,
    algorithms: Sequence[str] = DEFAULT_ALGORITHMS,
    runs: int = DEFAULT_RUNS,
    aggregate: str = "mean",
    seed: int = 42,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for n in sizes:
        generated = generate_scenarios(data, n, seed=seed)
        for scenario in scenarios:
            if scenario not in generated:
                raise ValueError(f"unknown scenario: {scenario!r}")
            for algorithm in algorithms:
                result = benchmark_algorithm(
                    generated[scenario], algorithm, runs=runs, aggregate=aggregate
                )
                rows.append({"scenario": scenario, "n": n, **result})
    return rows


def write_results(rows: Sequence[dict[str, Any]], output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "scenario": row["scenario"],
                    "n": row["n"],
                    "algorithm": row["algorithm"],
                    "time_ms": row["time_ms"],
                    "comparisons": (
                        "" if row["comparisons"] is None else row["comparisons"]
                    ),
                    "max_depth_or_stack": (
                        ""
                        if row["max_depth_or_stack"] is None
                        else row["max_depth_or_stack"]
                    ),
                    "status": row["status"],
                }
            )
    return path


def format_summary(rows: Sequence[dict[str, Any]]) -> str:
    header = (
        f"{'scenario':<14} {'n':>7} {'algorithm':<10} "
        f"{'time_ms':>12} {'comparisons':>12} {'depth/stack':>11}  status"
    )
    lines = [header, "-" * len(header)]
    for row in rows:
        comparisons = "-" if row["comparisons"] is None else str(row["comparisons"])
        depth = (
            "-" if row["max_depth_or_stack"] is None else str(row["max_depth_or_stack"])
        )
        lines.append(
            f"{row['scenario']:<14} {row['n']:>7} {row['algorithm']:<10} "
            f"{row['time_ms']:>12.4f} {comparisons:>12} {depth:>11}  {row['status']}"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark Quick Sort scenarios")
    parser.add_argument(
        "--dataset",
        default=str(REPO_ROOT / DEFAULT_CSV_PATH),
        help="path to creditcard.csv",
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_RESULTS_PATH),
        help="path to benchmark_results.csv",
    )
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=list(DEFAULT_SIZES),
        help="input sizes to benchmark",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=DEFAULT_RUNS,
        help="number of runs per combination",
    )
    args = parser.parse_args(argv)

    data = load_transactions(args.dataset)
    rows = run_benchmark(data, sizes=args.sizes, runs=args.runs)
    output = write_results(rows, args.output)
    print(format_summary(rows))
    print(f"\nSaved {len(rows)} rows -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
