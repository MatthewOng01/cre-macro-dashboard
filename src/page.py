"""Turn the tabs of charts into one web page: output/index.html."""

import shutil
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import plotly.graph_objects as go
from plotly.offline import get_plotlyjs_version

TITLE = "Commercial Real Estate & Macro Dashboard"
PORTFOLIO_URL = "https://matthewong01.github.io/"
FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700"
    "&family=DM+Sans:wght@300;400;500;600&display=swap"
)


def latest_date(fig: go.Figure) -> str:
    """Date of the newest observation in a chart, as text."""
    dates = pd.concat([pd.Series(pd.to_datetime(t.x))[pd.notna(t.y)] for t in fig.data])
    is_daily = dates.drop_duplicates().sort_values().diff().median() < pd.Timedelta(days=7)
    last = dates.max()
    return f"{last:%B} {last.day}, {last.year}" if is_daily else f"{last:%B %Y}"


def chart_card(fig: go.Figure) -> str:
    """One chart in a card. The title and units become text, so they wrap on phones."""
    title, unit = fig.layout.title.text, fig.layout.yaxis.title.text
    note, wide = fig.layout.meta["note"], fig.layout.meta["wide"]

    # Remove them from the chart itself and close up the space they used
    fig.update_layout(
        title=None, yaxis_title=None, height=fig.layout.height - 55,
        margin={"l": 45, "r": 15, "t": fig.layout.margin.t - 55, "b": fig.layout.margin.b},
    )
    chart = fig.to_html(
        full_html=False, include_plotlyjs=False, default_width="100%",
        config={"responsive": True, "displayModeBar": False, "showTips": False},
    )
    return f"""
<article class="chart-card{' chart-card--wide' if wide else ''}">
  <h3>{escape(title)}</h3>
  <p class="chart-unit">{escape(unit)}</p>
  {chart}
  <p class="chart-note">Latest: {latest_date(fig)}. Source: {escape(note)}</p>
</article>"""


def data_table(table: pd.DataFrame) -> str:
    """Collapsible table of the latest published values, linked to FRED."""
    rows = "".join(
        f'<tr><td>{escape(row.label)}</td><td>{row.date:%b} {row.date.day}, {row.date.year}</td>'
        f'<td class="number">{row.value:,.2f}</td>'
        f'<td><a href="https://fred.stlouisfed.org/series/{row.series_id}">{row.series_id}</a></td></tr>'
        for row in table.itertuples(index=False)
    )
    return f"""
<details class="data-details">
  <summary>Latest values as published</summary>
  <div class="table-scroll"><table>
    <thead><tr><th>Series</th><th>Period</th><th class="number">Value</th><th>FRED ID</th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
</details>"""


def write_page(tabs: dict, tables: dict, root: Path) -> Path:
    """Write output/index.html and copy the CSS and JavaScript next to it."""
    buttons, panels = [], []
    for i, (name, figures) in enumerate(tabs.items()):
        slug = name.lower().replace(" ", "-")
        selected = i == 0
        buttons.append(
            f'<button role="tab" id="tab-{slug}" aria-controls="{slug}" '
            f'aria-selected="{str(selected).lower()}" tabindex="{0 if selected else -1}">{name}</button>'
        )
        cards = "".join(chart_card(fig) for fig in figures)
        panels.append(
            f'<section role="tabpanel" id="{slug}" aria-labelledby="tab-{slug}"'
            f'{"" if selected else " hidden"}>\n'
            f'<div class="chart-grid">{cards}</div>{data_table(tables[name])}\n</section>'
        )

    now = datetime.now(ZoneInfo("America/Chicago"))
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(TITLE)} · Matthew Ong</title>
  <link href="{FONTS_URL}" rel="stylesheet">
  <link rel="stylesheet" href="dashboard.css">
  <script src="https://cdn.plot.ly/plotly-{get_plotlyjs_version()}.min.js"></script>
  <script src="dashboard.js" defer></script>
</head>
<body>
<nav class="back-nav"><div class="container"><a class="back-link" href="{PORTFOLIO_URL}">← Back to portfolio</a></div></nav>
<header>
  <div class="container">
    <p class="eyebrow">Dashboard</p>
    <h1>{escape(TITLE)}</h1>
    <p class="meta">Last updated {now:%B} {now.day}, {now.year}</p>
  </div>
</header>
<div class="tab-bar"><div class="container tabs" role="tablist" aria-label="Dashboard sections">
{"".join(buttons)}
</div></div>
<main class="container">
<p class="hint">Click a name in a chart's legend to hide or show it. Double-click to show only that line.</p>
{"".join(panels)}
</main>
<dialog class="tip" id="tip" aria-labelledby="tip-title">
  <button type="button" class="tip-x" aria-label="Close">×</button>
  <h2 id="tip-title">These charts are interactive</h2>
  <ul>
    <li><strong><span class="mouse">Click</span><span class="touch">Tap</span> a name below a chart</strong> to hide or show that line.</li>
    <li><strong>Double-<span class="mouse">click</span><span class="touch">tap</span> a name</strong> to show only that line. Do it again to bring the others back.</li>
    <li><strong>Use the buttons above a chart</strong>, such as 3Y or 1Y, to change the time period.</li>
    <li><strong><span class="mouse">Hover over</span><span class="touch">Tap</span> a chart</strong> to see exact values.</li>
  </ul>
  <button type="button" class="tip-ok" autofocus>Got it</button>
</dialog>
<footer><div class="container">
  <p>This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.
  By using this page, you agree to be bound by the
  <a href="https://fred.stlouisfed.org/docs/api/terms_of_use.html">FRED® API Terms of Use</a>.</p>
  <p>Matthew Ong · Real Estate &amp; Economic Analysis</p>
</div></footer>
</body>
</html>"""

    output = root / "output"
    output.mkdir(exist_ok=True)
    for name in ("dashboard.css", "dashboard.js"):
        shutil.copy(root / "assets" / name, output / name)
    path = output / "index.html"
    path.write_text(html, encoding="utf-8")
    return path
