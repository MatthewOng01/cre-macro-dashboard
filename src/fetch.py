"""Download series from the FRED API."""

import pandas as pd
import requests

BASE_URL = "https://api.stlouisfed.org/fred/series/observations"


def fetch_series(series_id: str, api_key: str) -> pd.DataFrame:
    """Return one row per date with columns: series_id, date, value."""
    params = {"series_id": series_id, "api_key": api_key, "file_type": "json"}
    response = requests.get(BASE_URL, params=params, timeout=30)

    # Custom error, because raise_for_status() would print the URL and your key
    if not response.ok:
        raise RuntimeError(f"{series_id}: HTTP {response.status_code} {response.text}")

    observations = response.json()["observations"]  # a list of dictionaries

    df = pd.DataFrame(observations)
    df = df.assign(
        series_id=series_id,
        date=pd.to_datetime(df["date"]),
        value=pd.to_numeric(df["value"], errors="coerce"),
    )
    return df[["series_id", "date", "value"]]


def fetch_all(series: dict, api_key: str) -> pd.DataFrame:
    """Stack every series into one long table, adding its labels from config.py."""
    frames = []
    for series_id, info in series.items():
        df = fetch_series(series_id, api_key).assign(**info)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)
