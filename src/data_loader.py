"""Dataset loader and benchmark scenario generator for transaction amounts."""

from __future__ import annotations

import csv
import random
from pathlib import Path

import pandas as pd

Transaction = tuple[int, float]
DEFAULT_CSV_PATH = "creditcard.csv"
AMOUNT_COLUMN = "Amount"


def load_transactions(
    csv_path: str | Path = DEFAULT_CSV_PATH,
    limit: int | None = None,
) -> list[Transaction]:
    """Read a transaction CSV into (row_id, amount) pairs.

    row_id is the zero-based data row index so a transaction keeps its identity
    after sorting by amount.
    """
    if limit is not None and limit < 0:
        raise ValueError("limit must be non-negative")

    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} not found; run `python import_dataset.py` to download the dataset"
        )

    with path.open(newline="", encoding="utf-8") as handle:
        header = next(csv.reader(handle), [])
    if AMOUNT_COLUMN not in header:
        raise ValueError(
            f"{path} has no {AMOUNT_COLUMN!r} column; found columns: {header}"
        )

    frame = pd.read_csv(path, usecols=[AMOUNT_COLUMN], nrows=limit)
    amounts = frame[AMOUNT_COLUMN].tolist()
    return [(row_id, float(amount)) for row_id, amount in enumerate(amounts)]


def generate_scenarios(
    data: list[Transaction],
    n: int,
    seed: int = 42,
) -> dict[str, list[Transaction]]:
    """Build the random, sorted, and nearly sorted scenarios of size n."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n > len(data):
        raise ValueError(f"n={n} exceeds the {len(data)} available transactions")

    rng = random.Random(seed)
    random_sample = rng.sample(data, n)
    sorted_asc = sorted(random_sample, key=lambda pair: pair[1])
    sorted_desc = sorted(sorted_asc, key=lambda pair: pair[1], reverse=True)

    nearly_sorted = list(sorted_asc)
    for _ in range(int(0.05 * n)):
        left = rng.randrange(n)
        right = rng.randrange(n)
        nearly_sorted[left], nearly_sorted[right] = (
            nearly_sorted[right],
            nearly_sorted[left],
        )

    return {
        "random": random_sample,
        "sorted_asc": sorted_asc,
        "sorted_desc": sorted_desc,
        "nearly_sorted": nearly_sorted,
    }
