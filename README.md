# FOURTH DOWN. — You're the Coach

**DSC 106 · Fall 2026 · UC San Diego**  
**Eugene Bertrand · Davis Do · Andrew Xia**

An interactive explorable explanation about NFL fourth-down decisions. The visitor acts as a coach: configure a fourth-down situation, choose to go for it, punt, or kick a field goal, and see how NFL teams actually behaved in comparable recorded situations.

## What works in this initial prototype

- **Interactive D3 football field** — click the turf, use arrow keys while the field is focused, or drag the field-position slider to move the ball, line of scrimmage, and line to gain.
- **Coach's challenge** — choose one of three football decisions and reveal the evidence.
- **Interactive controls** — adjust yards to go (1–15), field position from own 1 to opponent 1, and quarter (Q1–Q4).
- **Decision distribution** — a real-data D3 bar chart showing counts and percentages for attempts, punts, and field goals in comparable situations.
- **Fourth-down heatmap** — real-data D3 visualization of how frequently teams went for it by position, distance and quarter; click a cell to jump into that scenario.
- **Sample-size and matching transparency** — exact matching-play count, search-window annotations, and a warning when samples are small.
- **Required prototype reflections** — both four-plus-sentence sections are on the webpage.
- **GitHub Pages ready** — static HTML, CSS and JavaScript, no build system required.

The field and challenge use the included real fourth-down CSV, which loads automatically on GitHub Pages or a local HTTP server. If the data file is unavailable, the charts show an error rather than inventing NFL observations.

## Dataset: already included and tested

The refreshed Kaggle file contains **40,356 play-by-play rows** through **2026 regular-season Week 13**, including preseason. To keep the website fast, the repository's `2026_plays.csv` contains **2,868 real fourth-down rows** from regular-season Weeks 1–13, with the original columns and play descriptions preserved. The site automatically loads this fourth-down subset and applies its existing classification and missing-data checks. No simulated NFL observations are used.

**Updated results: 2,736 usable fourth-down decisions** from Weeks 1–13: **531 go-for-it attempts, 1,459 punts, and 746 field-goal attempts**. A further 132 fourth-down rows did not pass classification or completeness checks. The full 40,356-row file is available through the linked Kaggle dataset; the version committed here is a targeted extract.

### What counts as a fourth-down decision?

| Category | Typical play types |
|---|---|
| Go for it | pass, run, rush, QB sneak, scramble, sack, fake punt/FG |
| Punt | punt |
| Field goal | field goal, FG attempt |

The site counts fourth-down plays from **2026 regular-season Weeks 1–13**. It excludes preseason, non-plays, unknown categories, rows with missing context, and overtime. If a replacement CSV lacks the week column, the parser cannot verify the season-week scope and labels the result *available rows*.

**Field coordinate convention:** `yardline_100` counts yards **remaining to the opponent's goal**, so the app converts it to offensive progress with `100 - yardline_100`; `los` counts forward from the offense's own goal line. A bare numeric `yard_line` (e.g. `42`) is ambiguous without field-side information, so it is not guessed.

## Run locally

Because browsers may block `fetch` when a page is opened via `file://`, start a tiny local server from this folder:

```bash
python3 -m http.server 8000
```

Open **http://localhost:8000/**. An internet connection is needed for the D3 v7 CDN. The bundled CSV loads automatically; no manual upload is needed.

Optional data parser sanity check (requires Node.js):

```bash
node test-data-utils.js
```

This test uses tiny *synthetic fixtures strictly for unit testing*. The website does **not** use those fixtures and does **not** claim they are real NFL plays.

## Files

| File | What it does |
|---|---|
| `index.html` | Site content, panels, controls, reflections |
| `style.css` | Responsive design, accessibility, typography |
| `script.js` | D3 football field, bar chart, heatmap, event handlers, CSV loading |
| `data-utils.js` | CSV column mapping, fourth-down classification, filters, sample summaries |
| `test-data-utils.js` | Optional local unit tests; never runs in production |
| `.nojekyll` | Prevents GitHub Pages from invoking Jekyll |
| `2026_plays.csv` | **Included**; original-schema fourth-down extract from the user-supplied Kaggle download through Week 13 |

## Data logic and interpretation

The site compares the selected **quarter**, **field position within ±12 yards**, and **yards to go within ±2**. If fewer than eight plays match, it expands to **±20 field yards and ±4 yards to go**, still in the same quarter. Both the actual sample size and the expanded window are shown next to the chart. If no matches exist, it says so instead of displaying a fake prediction.

Each heatmap cell bins field progress into 10-yard intervals and yards to go into `1`, `2–3`, `4–5`, `6–7`, `8–10`, or `11–15`. The color is the *observed share of fourth-down plays that attempted to convert*. Cells with fewer than five observations show no percentage, because the estimate would be particularly unstable.

### Interpretation caveat

Coaches do **not** face random situations. These data are observational, not evidence of a causally optimal play. Decision differences could reflect score, clock, weather, roster, opponent, and team style; most are not yet part of the filters. The raw 2026 data and a subset of its rows have been checked, but any specific published takeaway should still be verified against the source records.

## Acknowledgments

- Data: [Kaggle NFL Game Scores Dataset](https://www.kaggle.com/datasets/keonim/nfl-game-scores-dataset-2017-2023/data?select=2026_plays.csv) (as provided in the project proposal).
- Visualization library: [D3.js v7](https://d3js.org/).
- Project assignment: [DSC 106 Final Project](https://dsc106.com/projects/final_project/).
