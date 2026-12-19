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
        self.assertIn("Multi Input", body)
        self.assertIn("Skenario Data", body)
        self.assertIn("Grafik Running Time", body)
        self.assertIn("Kompleksitas Teoretis", body)
        self.assertIn("Prediksi skenario", body)
        self.assertIn("Simpulan", body)
        self.assertIn("O(n log n)", body)
        self.assertNotIn("Grafik Running Time Hasil Pengujian", body)
        self.assertNotIn("Data transaksi diambil dari berkas", body)
        self.assertIn("/static/app.js?v=", body)
        self.assertIn("/static/style.css?v=", body)
        self.assertNotIn("cdn", body.lower())
        response.close()
        for asset in ("/static/app.js", "/static/style.css"):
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
        self.assertEqual(payload["theory"]["scenario"], "random")
        self.assertEqual(payload["theory"]["time_complexity"], "O(n log n)")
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

    def test_benchmark_endpoint_supports_multiple_sizes(self) -> None:
        response = self.client.post(
            "/api/benchmark",
            json={"sizes": [100, 50, 100], "algorithms": ["iterative", "recursive"]},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["sizes"], [50, 100])
        self.assertEqual(len(payload["results"]), 4)
        self.assertEqual(
            [item["n"] for item in payload["results"]],
            [50, 50, 100, 100],
        )
        self.assertEqual(payload["preview"]["sample_size"], 100)
        for series in payload["series"]:
            self.assertEqual([point["n"] for point in series["points"]], [50, 100])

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
        self.assertEqual(payload["theory"]["scenario"], "sorted_asc")
        self.assertEqual(payload["theory"]["time_complexity"], "O(n²)")

    def test_theory_endpoint_returns_scenario_analysis(self) -> None:
        response = self.client.get("/api/theory")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["scenario"], "random")
        self.assertEqual(payload["time_complexity"], "O(n log n)")
        self.assertEqual(
            {item["algorithm"] for item in payload["algorithms"]},
            {"iterative", "recursive"},
        )

        worst = self.client.get("/api/theory?scenario=sorted_asc")
        self.assertEqual(worst.status_code, 200)
        worst_payload = worst.get_json()
        self.assertEqual(worst_payload["time_complexity"], "O(n²)")
        self.assertIn("n(n - 1) / 2", worst_payload["formula"])

    def test_theory_endpoint_rejects_unknown_scenario(self) -> None:
        response = self.client.get("/api/theory?scenario=unknown")

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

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
            {"sizes": []},
            {"sizes": "100"},
            {"sizes": [0]},
            {"sizes": [2000]},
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
