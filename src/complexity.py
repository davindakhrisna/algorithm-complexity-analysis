from __future__ import annotations

from typing import Any

from src.data_loader import SCENARIO_NAMES

THEORY_ROWS: tuple[dict[str, str], ...] = (
    {
        "case": "Best case",
        "condition": "Pivot membagi data menjadi dua bagian yang hampir sama besar.",
        "time": "Θ(n log n)",
        "recursive_space": "O(log n)",
        "iterative_space": "O(log n)",
    },
    {
        "case": "Average case",
        "condition": "Urutan masukan acak; pivot umumnya membagi data cukup seimbang.",
        "time": "O(n log n)",
        "recursive_space": "O(log n)",
        "iterative_space": "O(log n)",
    },
    {
        "case": "Worst case",
        "condition": "Pivot selalu menjadi nilai terkecil atau terbesar sehingga partisi sangat miring.",
        "time": "Θ(n²)",
        "recursive_space": "O(n)",
        "iterative_space": "O(n)",
    },
)

ALGORITHM_THEORY: tuple[dict[str, str], ...] = (
    {
        "algorithm": "iterative",
        "label": "Iteratif",
        "space_complexity": "O(log n) rata-rata, O(n) terburuk (stack eksplisit)",
    },
    {
        "algorithm": "recursive",
        "label": "Rekursif",
        "space_complexity": "O(log n) rata-rata, O(n) terburuk (call stack)",
    },
)

SCENARIO_THEORY: dict[str, dict[str, str]] = {
    "random": {
        "label": "Acak (random)",
        "case": "Average case",
        "time_complexity": "O(n log n)",
        "tone": "average",
        "summary": (
            "Posisi pivot pada data acak cenderung tersebar sehingga partisi umumnya "
            "cukup seimbang. Kedua versi diperkirakan tumbuh mengikuti O(n log n)."
        ),
        "formula": (
            "T(n) = T(k) + T(n - 1 - k) + (n - 1) → O(n log n) pada kasus rata-rata"
        ),
    },
    "sorted_asc": {
        "label": "Terurut menaik (sorted_asc)",
        "case": "Worst case",
        "time_complexity": "O(n²)",
        "tone": "worst",
        "summary": (
            "Pivot elemen terakhir selalu menjadi nilai terbesar. Partisi hanya "
            "memisahkan satu elemen dan menyisakan n - 1 elemen di kiri, sehingga "
            "waktu tempuh memburuk secara kuadratik."
        ),
        "formula": "T(n) = n(n - 1) / 2 = Θ(n²)",
    },
    "sorted_desc": {
        "label": "Terurut menurun (sorted_desc)",
        "case": "Worst case",
        "time_complexity": "O(n²)",
        "tone": "worst",
        "summary": (
            "Pivot elemen terakhir cenderung menjadi nilai terkecil sehingga partisi "
            "juga sangat tidak seimbang. Nilai Amount yang kembar dapat sedikit "
            "mengubah pola, tetapi batas terburuknya tetap O(n²)."
        ),
        "formula": "T(n) = n(n - 1) / 2 pada data unik = Θ(n²)",
    },
    "nearly_sorted": {
        "label": "Hampir terurut (nearly_sorted)",
        "case": "Risiko degradasi",
        "time_complexity": "Hingga O(n²)",
        "tone": "risk",
        "summary": (
            "Penukaran acak 5% membuat pivot tidak selalu ekstrem sehingga kinerjanya "
            "dapat berada di antara kasus rata-rata dan terburuk. Secara teori, batas "
            "atasnya tetap O(n²)."
        ),
        "formula": "Batas atas: T(n) = n(n - 1) / 2 = O(n²)",
    },
}

CONCLUSION = (
    "Quick Sort iteratif dan rekursif memiliki kompleksitas waktu yang sama karena "
    "memakai partisi Lomuto yang identik. Iteratif tidak otomatis O(n log n): pada "
    "masukan terurut menaik keduanya tetap O(n²). Perbedaan praktisnya ada pada ruang "
    "bantu; versi rekursif memakai call stack Python yang dapat memicu RecursionError, "
    "sedangkan versi iteratif menyimpan rentang indeks pada stack eksplisit."
)


def get_theory(scenario: str = "random") -> dict[str, Any]:
    if scenario not in SCENARIO_NAMES:
        raise ValueError(
            f"Skenario tidak dikenal: {scenario!r}; pilih random, sorted_asc, "
            "sorted_desc, atau nearly_sorted."
        )
    scenario_data = SCENARIO_THEORY[scenario]
    algorithms = [
        {
            "algorithm": item["algorithm"],
            "label": item["label"],
            "time_complexity": scenario_data["time_complexity"],
            "space_complexity": item["space_complexity"],
        }
        for item in ALGORITHM_THEORY
    ]
    return {
        "scenario": scenario,
        **scenario_data,
        "algorithms": algorithms,
        "rows": [dict(row) for row in THEORY_ROWS],
        "conclusion": CONCLUSION,
    }
