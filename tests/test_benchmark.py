from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from src.benchmark import (
    RESULT_FIELDS,
    benchmark_algorithm,
    format_summary,
    run_benchmark,
    run_benchmark_case,
    write_results,
)


class BenchmarkTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.data = [(index, float(index % 37)) for index in range(1200)]

    def test_benchmark_algorithm_returns_metrics(self) -> None:
        sample = self.data[:100]

        for algorithm in ("iterative", "recursive"):
            with self.subTest(algorithm=algorithm):
                result = benchmark_algorithm(sample, algorithm, runs=2)
                self.assertEqual(result["algorithm"], algorithm)
                self.assertEqual(result["status"], "OK")
                self.assertGreaterEqual(result["time_ms"], 0.0)
                self.assertGreater(result["comparisons"], 0)
                self.assertGreater(result["max_depth_or_stack"], 0)

    def test_benchmark_algorithm_does_not_mutate_input(self) -> None:
        sample = self.data[:50]
        original = list(sample)

        benchmark_algorithm(sample, "iterative", runs=1)
        benchmark_algorithm(sample, "recursive", runs=1)

        self.assertEqual(sample, original)

    def test_recursive_reports_recursion_error_on_sorted_data(self) -> None:
        sorted_data = [(index, float(index)) for index in range(1200)]

        result = benchmark_algorithm(sorted_data, "recursive", runs=1)

        self.assertEqual(result["status"], "RecursionError")
        self.assertIsNone(result["comparisons"])
        self.assertIsNone(result["max_depth_or_stack"])

    def test_iterative_handles_large_sorted_data(self) -> None:
        sorted_data = [(index, float(index)) for index in range(1200)]

        result = benchmark_algorithm(sorted_data, "iterative", runs=1)

        self.assertEqual(result["status"], "OK")
        self.assertGreater(result["comparisons"], 0)

    def test_run_benchmark_case_uses_requested_scenario(self) -> None:
        results = run_benchmark_case(
            self.data,
            n=50,
            scenario="sorted_asc",
            algorithms=("iterative",),
            runs=1,
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["scenario"], "sorted_asc")
        self.assertEqual(results[0]["algorithm"], "iterative")
        self.assertEqual(results[0]["n"], 50)

    def test_run_benchmark_case_rejects_invalid_scenario(self) -> None:
        with self.assertRaises(ValueError):
            run_benchmark_case(self.data, n=10, scenario="unknown")

    def test_run_benchmark_covers_all_scenarios_and_algorithms(self) -> None:
        rows = run_benchmark(
            self.data,
            sizes=(20,),
            runs=1,
            algorithms=("iterative", "recursive"),
        )

        combinations = {(row["scenario"], row["algorithm"]) for row in rows}
        expected = {
            (scenario, algorithm)
            for scenario in ("random", "sorted_asc", "sorted_desc", "nearly_sorted")
            for algorithm in ("iterative", "recursive")
        }
        self.assertEqual(combinations, expected)

    def test_write_results_creates_csv(self) -> None:
        rows = run_benchmark(self.data, sizes=(20,), runs=1)
        with tempfile.TemporaryDirectory() as tmp:
            output = write_results(rows, Path(tmp) / "nested" / "results.csv")
            self.assertTrue(output.is_file())
            with output.open(newline="", encoding="utf-8") as handle:
                reader = csv.DictReader(handle)
                self.assertEqual(tuple(reader.fieldnames or ()), RESULT_FIELDS)
                saved = list(reader)
            self.assertEqual(len(saved), len(rows))

    def test_format_summary_mentions_status(self) -> None:
        rows = run_benchmark(self.data, sizes=(20,), runs=1)

        summary = format_summary(rows)

        self.assertIn("scenario", summary)
        self.assertIn("OK", summary)


if __name__ == "__main__":
    unittest.main()
