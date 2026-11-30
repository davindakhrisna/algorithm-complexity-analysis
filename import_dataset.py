"""Download the Kaggle credit-card fraud dataset via Croissant."""

import mlcroissant as mlc
import pandas as pd
import requests

CROISSANT_URL = (
    "https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud/croissant/download"
)
OUTPUT = "creditcard.csv"
BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

_get = requests.get


def _browser_get(url: str, **kwargs: object) -> requests.Response:
    # Kaggle returns 404 to the default python-requests user agent.
    headers = {"User-Agent": BROWSER_UA, **kwargs.pop("headers", {})}
    return _get(url, headers=headers, **kwargs)


def load() -> pd.DataFrame:
    requests.get = _browser_get  # mlcroissant downloads the archive with requests.get
    dataset = mlc.Dataset(_browser_get(CROISSANT_URL).json())
    record_set = dataset.metadata.record_sets[0]
    return pd.DataFrame(dataset.records(record_set=record_set.uuid))


if __name__ == "__main__":
    df = load()
    df.to_csv(OUTPUT, index=False)
    print(df.head())
    print(f"{len(df)} rows -> {OUTPUT}")
