# Meridian Executive Intelligence

A standalone, stakeholder-oriented HTML analytics dashboard for a fictional AI software business. All data is synthetic and illustrative.

## Visual editions

- **Classic:** [`index.html`](index.html) — light executive design.
- **Meridian Next:** [`next.html`](next.html) — dark, high-contrast design with electric lime, violet and cyan accents, refreshed typography and chart styling for a younger audience.

Both editions contain the same embedded synthetic data and the same nine reporting pages and interactions. The original files in `data/` are shared by both editions for inspection.

## Run locally

1. Download or clone the repository.
2. Open `index.html` (Classic) or `next.html` (Next) in a modern browser (Chrome or Edge recommended).
3. Use **Present** for fullscreen, or navigate the nine reporting pages.

No installation, dependencies, server, Tableau license, or network connection is required. The app embeds the data in its HTML, so the separate data files are provided for inspection and further analysis, not loaded at runtime.

## Features

- Executive overview, long-range plan, annual outlook, quarter review and Q4 forecast.
- Markets, accounts, product usage and strategic deals.
- Charts, underlying tables and series selectors.
- Scenario lab with presets, sliders, goal seeking and guided rule-based insights.

## Data files

| File | Description |
| --- | --- |
| `data/quarterly.csv` | Quarterly product, region and segment metrics, 2023–2030 |
| `data/annual.csv` | Annual ARR, revenue, capacity and pipeline summary |
| `data/deals.csv` | Synthetic strategic opportunities and stage probabilities |
| `data/panel-data.json` | Report-level visualisation data |

Financial measures and forecasts are fictional; guidance is illustrative. No personal or production data is included.

## Validation

Both editions' reporting, chart/table controls, scenario presets, goal seek and guided insights were checked programmatically during development. A visual browser check could not be completed in the development environment; review the layout locally before presenting.
