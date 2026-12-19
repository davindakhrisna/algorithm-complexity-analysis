from __future__ import annotations

import unittest

from src.complexity import get_theory
from src.data_loader import SCENARIO_NAMES


class ComplexityTestCase(unittest.TestCase):
    def test_all_scenarios_share_time_complexity_for_both_algorithms(self) -> None:
        for scenario in SCENARIO_NAMES:
            with self.subTest(scenario=scenario):
                theory = get_theory(scenario)
                self.assertEqual(theory["scenario"], scenario)
                self.assertEqual(len(theory["rows"]), 3)
                algorithms = {
                    item["algorithm"]: item["time_complexity"]
                    for item in theory["algorithms"]
                }
                self.assertEqual(set(algorithms), {"iterative", "recursive"})
                self.assertEqual(len(set(algorithms.values())), 1)
                self.assertTrue(theory["conclusion"])
                self.assertTrue(theory["summary"])

    def test_random_scenario_uses_average_case(self) -> None:
        theory = get_theory("random")

        self.assertEqual(theory["case"], "Average case")
        self.assertEqual(theory["time_complexity"], "O(n log n)")
        self.assertEqual(theory["tone"], "average")

    def test_sorted_scenarios_use_worst_case(self) -> None:
        for scenario in ("sorted_asc", "sorted_desc"):
            with self.subTest(scenario=scenario):
                theory = get_theory(scenario)
                self.assertEqual(theory["case"], "Worst case")
                self.assertEqual(theory["time_complexity"], "O(n²)")
                self.assertEqual(theory["tone"], "worst")
                self.assertIn("n(n - 1) / 2", theory["formula"])

    def test_nearly_sorted_scenario_reports_degradation_risk(self) -> None:
        theory = get_theory("nearly_sorted")

        self.assertEqual(theory["tone"], "risk")
        self.assertIn("O(n²)", theory["time_complexity"])

    def test_rejects_unknown_scenario(self) -> None:
        with self.assertRaises(ValueError):
            get_theory("unknown")


if __name__ == "__main__":
    unittest.main()
