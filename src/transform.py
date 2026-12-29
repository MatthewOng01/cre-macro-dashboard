"""Turn raw FRED data into the numbers that get charted."""

import pandas as pd

from config import CPI_WEIGHTS

# ---- Metro: wide table, one row per metro and month ----


def add_multifamily(df: pd.DataFrame) -> pd.DataFrame:
    """Return permits by metro and month, with multifamily and its 12-month sum."""
    permits = (
        df[df["indicator"].isin(["permits_total", "permits_1unit"])]
        .pivot(index=["metro", "date"], columns="indicator", values="value")
        .reset_index()
        .sort_values(["metro", "date"])
    )
    permits.columns.name = None

    permits["permits_multifamily"] = permits["permits_total"] - permits["permits_1unit"]
    permits["mf_12m"] = (
        permits.groupby("metro")["permits_multifamily"]
        .transform(lambda x: x.rolling(12).sum())
    )
    return permits


def join_indicator(metro: pd.DataFrame, df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Add one indicator from the long table as a column, matched on metro and date."""
    new = df[df["indicator"] == indicator]
    new = new[["metro", "date", "value"]].rename(columns={"value": indicator})
    return metro.merge(new, on=["metro", "date"], how="left")


def build_metro(df: pd.DataFrame) -> pd.DataFrame:
    """Combine permits, jobs, and unemployment into one metro table."""
    metro = add_multifamily(df)
    metro = join_indicator(metro, df, "jobs")
    metro = join_indicator(metro, df, "unemployment")

    # Jobs are in thousands, so this is already units per 1,000 jobs
    metro["mf_per_1000_jobs"] = metro["mf_12m"] / metro["jobs"]
    metro["job_growth"] = (
        metro.groupby("metro")["jobs"]
        .transform(lambda x: x.pct_change(12, fill_method=None) * 100)
    )
    metro["unemployment_change"] = (
        metro.groupby("metro")["unemployment"]
        .transform(lambda x: x.diff(12))
    )
    return metro


# ---- National: stays long, because the series have different frequencies ----


def transform_series(one: pd.DataFrame) -> pd.DataFrame:
    """Add plot_value to a single series, using its transform from config.py."""
    one = one.sort_values("date")
    kind = one["transform"].iloc[0]

    if kind == "level":
        plot_value = one["value"]
    elif kind == "yoy":
        # Look up last year's value by date, not by counting back 12 rows,
        # so a month that was never published can't shift the comparison
        by_date = one.set_index("date")["value"]
        year_ago = by_date.reindex(one["date"] - pd.DateOffset(years=1)).to_numpy()
        plot_value = (one["value"] / year_ago - 1) * 100
    elif kind == "avg12":
        plot_value = one["value"].rolling(12).mean()
    else:
        raise ValueError(f"Unknown transform: {kind}")

    return one.assign(plot_value=plot_value)


def build_national(df: pd.DataFrame) -> pd.DataFrame:
    """Apply each series' transform and stack the results back together."""
    pieces = [transform_series(one) for _, one in df.groupby("series_id", sort=False)]
    return pd.concat(pieces, ignore_index=True)


# ---- CPI contributions: how much each component added to monthly inflation ----


def build_cpi_contributions(df: pd.DataFrame) -> pd.DataFrame:
    """Return date, component, and contribution (percentage points), plus the total.

    contribution = last month's weight x this month's percent change

    BLS publishes weights once a year, for December. Between Decembers, a weight
    drifts as the component's price rises faster or slower than the overall CPI.
    """
    cpi = df[(df["section"] == "cpi") | (df["series_id"] == "CPIAUCSL")]
    cpi = cpi.pivot(index="date", columns="indicator", values="value")
    cpi = cpi.asfreq("MS")  # one row per month, so an unpublished month stays a gap

    pieces = []
    for year in range(min(CPI_WEIGHTS) + 1, cpi.index.max().year + 1):
        base_year = max(y for y in CPI_WEIGHTS if y < year)
        if base_year != year - 1:
            print(f"Note: no December {year - 1} CPI weights in config.py; using {base_year}.")
        weights = pd.Series(CPI_WEIGHTS[base_year])

        relative = cpi / cpi.loc[f"{base_year}-12-01"]  # price relative to that December
        last_month = relative.shift(1)
        change = relative - last_month
        contribution = (change[weights.index] * weights).div(last_month["CPI"], axis=0)
        pieces.append(contribution.loc[str(year)])

    wide = pd.concat(pieces)
    wide["Other services"] = wide["Core services"] - wide["Shelter"]
    wide["Total"] = cpi["CPI"].pct_change(fill_method=None) * 100
    wide = wide.drop(columns="Core services").reset_index()
    return wide.melt(id_vars="date", var_name="component", value_name="contribution")
