from __future__ import annotations

import csv
import random
import tempfile
import unittest
from pathlib import Path

from src.data_loader import AMOUNT_COLUMN, generate_scenarios, load_transactions
from src.quicksort import quicksort_iterative, quicksort_recursive

REPO_ROOT = Path(__file__).resolve().parents[1]
REAL_DATASET = REPO_ROOT / "creditcard.csv"
SCENARIO_NAMES = {"random", "sorted_asc", "sorted_desc", "nearly_sorted"}


class DataLoaderTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp_path = Path(self._tmp.name)

    def _write_csv(self, amounts: list[float], column: str = AMOUNT_COLUMN) -> Path:
        path = self.tmp_path / "transactions.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["Time", column, "Class"])
            for index, amount in enumerate(amounts):
                writer.writerow([index, amount, 0])
        return path

    def test_loads_row_id_amount_pairs(self) -> None:
        path = self._write_csv([0.0, 12.5, 3.75, 99.99])

        data = load_transactions(path)

        self.assertEqual(data, [(0, 0.0), (1, 12.5), (2, 3.75), (3, 99.99)])
        self.assertTrue(all(isinstance(amount, float) for _, amount in data))

    def test_limit_keeps_first_rows(self) -> None:
        path = self._write_csv([5.0, 4.0, 3.0, 2.0, 1.0])

        self.assertEqual(load_transactions(path, limit=2), [(0, 5.0), (1, 4.0)])
        self.assertEqual(load_transactions(path, limit=0), [])
        self.assertEqual(len(load_transactions(path, limit=None)), 5)

    def test_missing_column_raises(self) -> None:
        path = self._write_csv([1.0], column="Nominal")

        with self.assertRaises(ValueError):
            load_transactions(path)

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_transactions(self.tmp_path / "does-not-exist.csv")

    def test_negative_limit_raises(self) -> None:
        path = self._write_csv([1.0])

        with self.assertRaises(ValueError):
            load_transactions(path, limit=-1)


class ScenarioGeneratorTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.data = [(index, float(index)) for index in range(200)]

    def test_all_scenarios_have_requested_length(self) -> None:
        scenarios = generate_scenarios(self.data, n=50)

        self.assertEqual(set(scenarios), SCENARIO_NAMES)
        for name, scenario in scenarios.items():
            with self.subTest(scenario=name):
                self.assertEqual(len(scenario), 50)

    def test_scenarios_are_deterministic(self) -> None:
        first = generate_scenarios(self.data, n=50, seed=7)
        second = generate_scenarios(self.data, n=50, seed=7)
        other = generate_scenarios(self.data, n=50, seed=8)

        self.assertEqual(first, second)
        self.assertNotEqual(first["random"], other["random"])

    def test_random_scenario_samples_the_dataset(self) -> None:
        scenarios = generate_scenarios(self.data, n=50)

        self.assertTrue(set(scenarios["random"]) <= set(self.data))

    def test_sorted_scenarios_are_ordered(self) -> None:
        scenarios = generate_scenarios(self.data, n=50)
        amounts_asc = [amount for _, amount in scenarios["sorted_asc"]]
        amounts_desc = [amount for _, amount in scenarios["sorted_desc"]]

        self.assertEqual(amounts_asc, sorted(amounts_asc))
        self.assertEqual(amounts_desc, sorted(amounts_desc, reverse=True))

    def test_nearly_sorted_keeps_the_sorted_multiset(self) -> None:
        scenarios = generate_scenarios(self.data, n=50)
        nearly_sorted = scenarios["nearly_sorted"]
        sorted_asc = scenarios["sorted_asc"]

        self.assertEqual(sorted(nearly_sorted), sorted(sorted_asc))
        mismatches = sum(
            left != right for left, right in zip(nearly_sorted, sorted_asc, strict=True)
        )
        self.assertLessEqual(mismatches, 2 * int(0.05 * 50))

    def test_zero_size_produces_empty_scenarios(self) -> None:
        scenarios = generate_scenarios(self.data, n=0)

        self.assertTrue(all(scenario == [] for scenario in scenarios.values()))

    def test_invalid_sizes_raise(self) -> None:
        with self.assertRaises(ValueError):
            generate_scenarios(self.data, n=-1)
        with self.assertRaises(ValueError):
            generate_scenarios(self.data, n=len(self.data) + 1)


@unittest.skipUnless(
    REAL_DATASET.is_file(), "run `python import_dataset.py` to create creditcard.csv"
)
class RealDatasetTestCase(unittest.TestCase):
    def test_dataset_is_not_empty(self) -> None:
        data = load_transactions(REAL_DATASET, limit=1000)

        self.assertEqual(len(data), 1000)
        self.assertTrue(all(isinstance(amount, float) for _, amount in data))

    def test_real_sorted_scenarios_are_ordered(self) -> None:
        data = load_transactions(REAL_DATASET, limit=1000)
        scenarios = generate_scenarios(data, n=500)
        amounts_asc = [amount for _, amount in scenarios["sorted_asc"]]
        amounts_desc = [amount for _, amount in scenarios["sorted_desc"]]

        self.assertTrue(amounts_asc)
        self.assertEqual(amounts_asc, sorted(amounts_asc))
        self.assertEqual(amounts_desc, sorted(amounts_desc, reverse=True))


class TestQuickSort(unittest.TestCase):
    def _assert_matches_sorted(self, original: list[tuple[int, float]]) -> None:
        expected_amounts = [x[1] for x in sorted(original, key=lambda item: item[1])]

        rec_data = list(original)
        rec_metrics = quicksort_recursive(rec_data)
        self.assertEqual([x[1] for x in rec_data], expected_amounts)
        self.assertGreaterEqual(rec_metrics["comparisons"], 0)
        self.assertGreaterEqual(rec_metrics["max_depth"], 0)
        if len(original) > 1:
            self.assertGreater(rec_metrics["comparisons"], 0)
            self.assertGreater(rec_metrics["max_depth"], 0)

        iter_data = list(original)
        iter_metrics = quicksort_iterative(iter_data)
        self.assertEqual([x[1] for x in iter_data], expected_amounts)
        self.assertGreaterEqual(iter_metrics["comparisons"], 0)

    def test_edge_cases(self) -> None:
        self._assert_matches_sorted([])
        self._assert_matches_sorted([(0, 42.5)])
        self._assert_matches_sorted([(0, 0.0), (1, 0.0), (2, 10.0), (3, 0.0), (4, 5.5)])
        self._assert_matches_sorted([(0, -10.0), (1, 5.0), (2, 0.0), (3, -10.0)])

    def test_scenarios(self) -> None:
        rng = random.Random(99)
        data = [(idx, round(rng.uniform(0.0, 5000.0), 2)) for idx in range(300)]
        scenarios = generate_scenarios(data, n=150, seed=42)
        for items in scenarios.values():
            self._assert_matches_sorted(items)

    def test_iterative_large_sorted_no_recursion_error(self) -> None:
        large_sorted = [(i, float(i)) for i in range(2000)]
        metrics = quicksort_iterative(large_sorted)
        self.assertEqual([x[1] for x in large_sorted], [float(i) for i in range(2000)])
        self.assertGreater(metrics["max_stack_size"], 0)


if __name__ == "__main__":
    unittest.main()
