"""Fetch, transform, save, and build the page. Run from the project folder:

    python src/main.py
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from charts import build_tabs
from config import METRO_SERIES, NATIONAL_SERIES, START_DATE
from fetch import fetch_all
from page import write_page
from transform import build_cpi_contributions, build_metro, build_national

ROOT = Path(__file__).resolve().parents[1]  # the project folder

# Which national sections from config.py belong in each tab's data table
TAB_SECTIONS = {
    "Macro Variables": ["rates", "macro", "cpi"],
    "Commercial Real Estate": ["credit", "standards", "supply"],
    "Commodities": ["costs"],
}


def latest_values(df: pd.DataFrame) -> pd.DataFrame:
    """Most recent non-missing published value of each series."""
    latest = df.dropna(subset=["value"]).sort_values("date").groupby("series_id").tail(1)
    return latest.sort_index()


def build_tables(national: pd.DataFrame, metro: pd.DataFrame) -> dict:
    """One table of latest values per tab, to check that nothing is stale."""
    national, metro = latest_values(national), latest_values(metro)
    prefix = {"cpi": "CPI: ", "standards": "Lending standards: ", "costs": "PPI: ", "supply": "Multifamily: "}
    national["label"] = national["section"].map(prefix).fillna("") + national["indicator"]
    metro["label"] = metro["metro"] + ": " + metro["indicator"].str.replace("_", " ")

    columns = ["label", "date", "value", "series_id"]
    tables = {
        tab: national.loc[national["section"].isin(sections), columns]
        for tab, sections in TAB_SECTIONS.items()
    }
    tables["Metro"] = metro[columns]
    return tables


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    api_key = os.environ["FRED_API_KEY"]

    # 1. Fetch
    national_raw = fetch_all(NATIONAL_SERIES, api_key)
    metro_raw = fetch_all(METRO_SERIES, api_key)

    # 2. Transform on the full history, then keep the chart window
    national = build_national(national_raw)
    contributions = build_cpi_contributions(national_raw)
    metro = build_metro(metro_raw)
    national = national[national["date"] >= START_DATE]
    metro = metro[metro["date"] >= START_DATE]

    # 3. Save
    (ROOT / "data").mkdir(exist_ok=True)
    national.to_csv(ROOT / "data" / "national.csv", index=False)
    contributions.to_csv(ROOT / "data" / "cpi_contributions.csv", index=False)
    metro.to_csv(ROOT / "data" / "metro.csv", index=False)

    # 4. Build the page
    tables = build_tables(national_raw, metro_raw)
    path = write_page(build_tabs(national, contributions, metro), tables, ROOT)

    print(pd.concat(tables.values()).to_string(index=False))
    print(f"\nPage saved to {path}")
