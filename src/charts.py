"""Build the Plotly charts and sort them into tabs."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
CPI_COLORS = {  # also the stacking order, starting from zero
    "Shelter": "#257de0",
    "Other services": "#f2a600",
    "Core goods": "#008a17",
    "Food": "#ee7fac",
    "Energy": "#6a4ce2",
}
WINDOWS = {  # button label: length of the window
    "3Y": pd.DateOffset(years=3),
    "1Y": pd.DateOffset(years=1),
    "6M": pd.DateOffset(months=6),
    "1M": pd.DateOffset(months=1),
    "1W": pd.DateOffset(weeks=1),
}
METRO_COLORS = {"Dallas": COLORS[0], "Houston": COLORS[1], "Kansas City": COLORS[2]}


def visible_range(fig: go.Figure, start: pd.Timestamp) -> list:
    """Return the [low, high] y-axis range that fits the data from start onward."""
    values, bars = [], []
    for trace in fig.data:
        y = pd.Series(trace.y, index=pd.to_datetime(trace.x), dtype=float)
        y = y[y.index >= start].dropna()
        (bars if trace.type == "bar" else values).append(y)

    if bars:  # stacked: add up the positives and the negatives on each date
        stacked = pd.concat(bars)
        for part in (stacked.clip(lower=0), stacked.clip(upper=0)):
            values.append(part.groupby(level=0).sum())

    values = pd.concat(values)
    low, high = values.min(), values.max()
    padding = (high - low) * 0.08 or 0.05  # 0.05 if the line is perfectly flat
    return [low - padding, high + padding]


def add_time_controls(fig: go.Figure, plot_height: int) -> None:
    """Add Max / 3Y / 1Y / 6M / 1M / 1W buttons and set the hover date format.

    A window is only offered if it holds at least three observations, so monthly
    charts stop at 6M and quarterly charts stop at 1Y.
    """
    dates = [pd.to_datetime(t.x)[pd.notna(t.y)] for t in fig.data]
    dates = pd.Series(dates[0].append(dates[1:]).unique()).sort_values()
    last = dates.iloc[-1]
    spacing = dates.diff().median()  # 1 day, about 30 days, or about 91 days
    has_bars = any(t.type == "bar" for t in fig.data)

    # Daily series show the full date on hover; the rest show month and year
    is_daily = spacing < pd.Timedelta(days=7)
    fig.update_xaxes(hoverformat="%a, %b %-d, %Y" if is_daily else "%b %Y")

    margin = spacing / 2 if has_bars else pd.Timedelta(0)  # don't cut bars in half

    buttons = [{
        "label": "Max", "method": "relayout",
        "args": [{"xaxis.autorange": True, "yaxis.autorange": True}],
    }]
    for label, length in WINDOWS.items():
        start = last - length
        if (last - start) / spacing < 3:
            continue
        buttons.append({
            "label": label, "method": "relayout",
            "args": [{
                "xaxis.range": [str(start - margin), str(last + margin)],
                "yaxis.range": visible_range(fig, start - margin),
            }],
        })
    fig.update_layout(updatemenus=[{
        "type": "buttons", "direction": "right", "buttons": buttons, "active": 0,
        "x": 0, "xanchor": "left", "y": 1 + 10 / plot_height, "yanchor": "bottom",
        "pad": {"l": 0, "r": 0, "t": 0, "b": 0}, "showactive": True,
        "bgcolor": "white", "bordercolor": "#c4d0db", "font": {"size": 12, "color": "#1a3a5c"},
    }])


def style(fig: go.Figure, zero_line: bool = False, height: int = 460) -> go.Figure:
    """Apply the shared look, like a custom ggplot theme."""
    margin = {"l": 60, "r": 20, "t": 100, "b": 80}
    plot_height = height - margin["t"] - margin["b"]

    fig.update_traces(hovertemplate="%{y:,.2f}")
    fig.update_traces(line_width=2, selector={"type": "scatter"})
    fig.update_traces(line_width=2, selector={"type": "scattergl"})  # long daily series
    fig.update_layout(
        template="plotly_white",
        font={"family": "'DM Sans', system-ui, sans-serif", "color": "#6b6b6b", "size": 13},
        hoverlabel={"bgcolor": "white", "bordercolor": "#e0ddd8"},
        title={"font": {"size": 18, "color": "#191919"}, "x": 0, "xref": "paper",
               "y": 1 - 30 / height},
        legend={"orientation": "h", "y": -35 / plot_height, "yanchor": "top", "x": 0, "title": ""},
        hovermode="x unified",
        height=height,
        margin=margin,
    )
    fig.update_xaxes(showgrid=False, title="")
    fig.update_yaxes(gridcolor="#e7e7e7", zeroline=False)
    if zero_line:
        fig.add_hline(y=0, line_dash="dot", line_color="#666666", line_width=1)
    add_time_controls(fig, plot_height)
    return fig


def national_chart(
    national: pd.DataFrame, indicators: list, section: str,
    title: str, unit: str, note: str, zero_line: bool = False, wide: bool = False,
) -> go.Figure:
    """Line chart of one or more national indicators from the same section."""
    data = national[
        (national["section"] == section) & (national["indicator"].isin(indicators))
    ]
    if section == "rates":
        data = data.dropna(subset=["plot_value"])  # market holidays, not real gaps

    fig = px.line(
        data, x="date", y="plot_value", color="indicator", title=title,
        labels={"plot_value": unit},
        category_orders={"indicator": indicators},
        color_discrete_sequence=COLORS,
        render_mode="svg",
    )
    # meta carries extra details for page.py: the text under the chart, and
    # whether the chart takes the full row
    fig.update_layout(showlegend=len(indicators) > 1, meta={"note": note, "wide": wide})
    return style(fig, zero_line)


def metro_chart(
    metro: pd.DataFrame, y: str, title: str, unit: str, note: str, zero_line: bool = False,
) -> go.Figure:
    """Line chart of one metro column, one line per metro."""
    fig = px.line(
        metro, x="date", y=y, color="metro", title=title,
        labels={y: unit}, color_discrete_map=METRO_COLORS,
    )
    fig.update_layout(meta={"note": note, "wide": False})
    return style(fig, zero_line)


def cpi_contribution_chart(contributions: pd.DataFrame) -> go.Figure:
    """Stacked bars for each component, with a line for total monthly inflation."""
    bars = contributions[contributions["component"] != "Total"]
    total = contributions[contributions["component"] == "Total"]

    fig = px.bar(
        bars, x="date", y="contribution", color="component",
        title="What Is Driving Monthly Inflation?",
        labels={"contribution": "Percentage points"},
        category_orders={"component": list(CPI_COLORS)},
        color_discrete_map=CPI_COLORS,
    )
    # "relative" stacks positives up from zero and negatives down from zero
    fig.update_layout(barmode="relative", bargap=0.2)
    fig.update_traces(marker_line_color="white", marker_line_width=0.5)  # thin gaps
    fig.add_scatter(
        x=total["date"], y=total["contribution"], name="Total CPI (% change)",
        mode="lines+markers", line_color="#191919", marker_size=5,
    )
    fig.update_layout(meta={
        "note": "BLS. Contributions are estimated from annual CPI weights and may not sum "
                "exactly to the total. October 2025 prices were not collected.",
        "wide": False,
    })
    style(fig)
    fig.add_hline(y=0, line_color="#191919", line_width=1)
    return fig


def build_tabs(
    national: pd.DataFrame, contributions: pd.DataFrame, metro: pd.DataFrame,
) -> dict:
    """Return the page's tabs, each with its list of charts, in display order."""
    yoy = "% change from a year ago"

    inflation = national_chart(
        national, ["CPI", "Core CPI", "PCE", "Core PCE"], "macro",
        "Inflation Over the Past Year", yoy,
        "BLS and BEA. The Fed's 2% goal is for PCE. Core excludes food and energy.",
    )
    inflation.add_hline(
        y=2, line_dash="dot", line_color="#6b6b6b", line_width=1,
        annotation_text="Fed 2% goal", annotation_position="bottom right",
    )

    macro = [
        cpi_contribution_chart(contributions),
        inflation,
        national_chart(
            national, ["2Y Treasury", "10Y Treasury", "10Y real yield"], "rates",
            "Treasury Yields", "Percent",
            "Federal Reserve. The real yield is the 10-year inflation-protected Treasury.",
            zero_line=True,
        ),
        national_chart(
            national, ["Fed funds", "SOFR"], "rates",
            "Short-Term Rates", "Percent",
            "Federal Reserve and New York Fed. SOFR begins in 2018.",
        ),
        national_chart(
            national, ["Payrolls"], "macro", "Job Growth", yoy, "BLS.", zero_line=True,
        ),
        national_chart(
            national, ["Unemployment"], "macro", "Unemployment Rate", "Percent", "BLS.",
        ),
    ]

    cre = [
        national_chart(
            national, ["Multifamily", "Nonresidential", "Construction"], "standards",
            "Bank Lending Standards for CRE Loans", "Net % of banks tightening",
            "Federal Reserve Senior Loan Officer Survey. Above zero, more banks are "
            "tightening than easing.", zero_line=True, wide=True,
        ),
        national_chart(
            national, ["Bank CRE loans"], "credit", "Growth in CRE Loans Held by Banks", yoy,
            "Federal Reserve. Excludes other lenders, such as life companies and CMBS.",
            zero_line=True,
        ),
        national_chart(
            national, ["CRE delinquency"], "credit", "CRE Loan Delinquency Rate",
            "Percent of bank CRE loans", "Federal Reserve. Bank-held loans only.",
        ),
        national_chart(
            national, ["Starts", "Completions"], "supply", "Multifamily Starts and Completions",
            "Thousands of units, annual rate, 12-month average",
            "Census Bureau. Buildings with 5+ units.",
        ),
        national_chart(
            national, ["Under construction"], "supply", "Multifamily Units Under Construction",
            "Thousands of units", "Census Bureau. Buildings with 5+ units.",
        ),
    ]

    commodities = [
        national_chart(
            national, ["Lumber", "Steel", "Concrete", "Gypsum"], "costs",
            "Construction Material Prices", yoy,
            "BLS producer price indexes. Recent months are preliminary.", zero_line=True,
        ),
        national_chart(
            national, ["Multifamily inputs"], "costs",
            "Cost of Inputs to Multifamily Construction", yoy,
            "BLS producer price index. Excludes labor, capital investment, and imports.",
            zero_line=True,
        ),
    ]

    metros = [
        metro_chart(
            metro, "mf_per_1000_jobs", "Multifamily Permits Relative to Jobs",
            "Units per 1,000 jobs, trailing 12 months",
            "Census Bureau and BLS. Buildings with 2+ units.",
        ),
        metro_chart(
            metro, "mf_12m", "Multifamily Units Permitted", "Units, trailing 12 months",
            "Census Bureau. Buildings with 2+ units.",
        ),
        metro_chart(metro, "job_growth", "Job Growth", yoy, "BLS.", zero_line=True),
        metro_chart(
            metro, "unemployment_change", "Change in Unemployment Rate",
            "Percentage points from a year ago", "BLS.", zero_line=True,
        ),
    ]

    return {
        "Macro Variables": macro,
        "Commercial Real Estate": cre,
        "Commodities": commodities,
        "Metro": metros,
    }
