from __future__ import annotations

import unittest

from app import create_app


class AppTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = [(index, float((index * 17) % 101)) for index in range(1500)]
        cls.app = create_app(cls.data)
        cls.client = cls.app.test_client()

    def test_index_page_serves_local_assets(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("Perbandingan Running Time Quick Sort", body)
        self.assertIn("Total transaksi dimuat", body)
        self.assertIn("1500 baris", body)
        self.assertNotIn("Contoh data:", body)
        self.assertIn("Data dari Dataset", body)
        self.assertIn("Sebelum Diurutkan", body)
        self.assertIn("Hasil Setelah Diurutkan", body)
        self.assertIn("Grafik Running Time Hasil Pengujian", body)
        self.assertIn("/results/benchmark_chart.svg", body)
        self.assertIn("/static/app.js", body)
        self.assertIn("/static/style.css", body)
        self.assertNotIn("cdn", body.lower())
        response.close()
        for asset in (
            "/static/app.js",
            "/static/style.css",
            "/results/benchmark_chart.svg",
        ):
            with self.subTest(asset=asset):
                asset_response = self.client.get(asset)
                self.assertEqual(asset_response.status_code, 200)
                asset_response.close()

    def test_benchmark_endpoint_compares_both_algorithms(self) -> None:
        response = self.client.post("/api/benchmark", json={"n": 100})

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["n"], 100)
        self.assertEqual(payload["runs"], 3)
        algorithms = {item["algorithm"] for item in payload["results"]}
        self.assertEqual(algorithms, {"iterative", "recursive"})
        for item in payload["results"]:
            self.assertEqual(item["status"], "OK")
            self.assertGreaterEqual(item["time_ms"], 0.0)
            self.assertEqual(item["n"], 100)
        self.assertEqual(len(payload["series"]), 2)
        preview = payload["preview"]
        self.assertEqual(preview["source"], "creditcard.csv")
        self.assertEqual(preview["dataset_size"], 1500)
        self.assertEqual(preview["scenario"], "random")
        self.assertEqual(preview["sample_size"], 100)
        self.assertEqual(len(preview["before"]), 5)
        self.assertEqual(len(preview["after"]), 5)
        after_amounts = [item["amount"] for item in preview["after"]]
        self.assertEqual(after_amounts, sorted(after_amounts))
        for item in preview["before"]:
            self.assertEqual(set(item), {"row_id", "amount"})

    def test_benchmark_endpoint_supports_single_algorithm(self) -> None:
        response = self.client.post(
            "/api/benchmark",
            json={"n": 50, "algorithms": ["iterative"]},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(len(payload["results"]), 1)
        self.assertEqual(payload["results"][0]["algorithm"], "iterative")

    def test_benchmark_endpoint_reports_recursion_error(self) -> None:
        response = self.client.post(
            "/api/benchmark",
            json={
                "n": 1200,
                "algorithms": ["recursive"],
                "scenario": "sorted_asc",
            },
        )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["results"][0]["status"], "gagal (RecursionError)")
        self.assertEqual(payload["series"][0]["points"], [])

    def test_benchmark_endpoint_rejects_invalid_inputs(self) -> None:
        invalid_payloads = [
            {},
            {"n": ""},
            {"n": 0},
            {"n": -10},
            {"n": 2000},
            {"n": "abc"},
            {"n": 2.5},
            {"n": 10, "algorithms": []},
            {"n": 10, "algorithms": ["merge"]},
            {"n": 10, "scenario": "unknown"},
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                response = self.client.post("/api/benchmark", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_benchmark_endpoint_rejects_non_json_body(self) -> None:
        response = self.client.post("/api/benchmark", data="not-json")

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
