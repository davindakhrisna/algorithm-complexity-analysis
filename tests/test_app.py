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
        self.assertIn("Data Sampel Sebelum Diurutkan", body)
        self.assertIn("Hasil Setelah Diurutkan", body)
        self.assertIn("Rentang Ukuran Input", body)
        self.assertIn("Skenario Data", body)
        self.assertIn('value="sorted_asc"', body)
        self.assertIn('value="sorted_desc"', body)
        self.assertIn('value="nearly_sorted"', body)
        self.assertIn("Tampilkan semua data", body)
        self.assertIn("Cari Nominal", body)
        self.assertIn('data-range="1-10000"', body)
        self.assertIn('data-range="100-10000"', body)
        self.assertIn('data-range="1000-10000"', body)
        self.assertIn("Grafik Running Time", body)
        self.assertNotIn("Kompleksitas Teoretis", body)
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
            self.assertEqual(item["scenario"], "random")
            self.assertGreaterEqual(item["time_ms"], 0.0)
            self.assertEqual(item["n"], 100)
        self.assertEqual(len(payload["series"]), 2)
        preview = payload["preview"]
        self.assertEqual(preview["source"], "creditcard.csv")
        self.assertEqual(preview["dataset_size"], 1500)
        self.assertEqual(preview["scenario"], "random")
        self.assertEqual(preview["sample_size"], 100)
        self.assertEqual(len(preview["before"]), 100)
        self.assertEqual(len(preview["after"]), 100)
        after_amounts = [item["amount"] for item in preview["after"]]
        self.assertEqual(after_amounts, sorted(after_amounts))
        self.assertEqual(
            sorted(item["row_id"] for item in preview["before"]),
            sorted(item["row_id"] for item in preview["after"]),
        )
        for item in preview["before"]:
            self.assertEqual(set(item), {"row_id", "amount"})

    def test_search_endpoint_finds_amount_range(self) -> None:
        response = self.client.post("/api/search", json={"query": "10-12"})

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertGreater(payload["total"], 0)
        self.assertEqual(payload["total"], len(payload["results"]))
        for item in payload["results"]:
            self.assertGreaterEqual(item["amount"], 10)
            self.assertLessEqual(item["amount"], 12)
            self.assertEqual(set(item), {"row_id", "amount"})

    def test_search_endpoint_rejects_invalid_query(self) -> None:
        for payload in (
            {},
            {"query": ""},
            {"query": "abc"},
            {"query": "50-10"},
            {"query": "-5"},
        ):
            with self.subTest(payload=payload):
                response = self.client.post("/api/search", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_benchmark_endpoint_supports_single_algorithm(self) -> None:
        response = self.client.post(
            "/api/benchmark",
            json={"n": 50, "algorithms": ["iterative"]},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(len(payload["results"]), 1)
        self.assertEqual(payload["results"][0]["algorithm"], "iterative")

    def test_benchmark_endpoint_uses_requested_scenario(self) -> None:
        response = self.client.post(
            "/api/benchmark",
            json={
                "sizes": [20],
                "algorithms": ["iterative"],
                "scenario": "sorted_desc",
            },
        )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["results"][0]["scenario"], "sorted_desc")
        self.assertEqual(payload["preview"]["scenario"], "sorted_desc")
        before = [item["amount"] for item in payload["preview"]["before"]]
        self.assertEqual(before, sorted(before, reverse=True))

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
        self.assertEqual(len(payload["preview"]["before"]), 100)
        self.assertEqual(len(payload["preview"]["after"]), 100)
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
            {"sizes": list(range(1, 102))},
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
