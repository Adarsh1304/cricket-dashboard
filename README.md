# Cricket dashboard

Ball-by-ball IPL 2026 data, cleaned, measured and shown in an interactive dashboard.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

| Command | What it does |
|---|---|
| `python -m scripts.build_data` | Cleans the CSV and lists every correction |
| `python -m scripts.phase_report` | Top 10 batters per phase in the terminal |
| `python -m pytest` | Checks the rules, the published totals and every dashboard view |

## Structure

```
data/raw/          deliveries.csv, never edited by hand or by code
data/processed/    generated: cleaned data and cleaning_report.csv
cricket/           processing, no display code
  config.py          paths, phases, thresholds, name fixes
  clean.py           raw rows -> trusted rows
  data.py            reading and writing files
  metrics.py         every formula, once
dashboard/         display, no calculations
  theme.py           colours and CSS
  charts.py          Plotly figures
app.py             page layout and filters
scripts/           command-line tools
tests/
```

The dependency runs one way: `cricket` -> `dashboard` -> `app.py`.

**New data:** replace `data/raw/deliveries.csv`. It is cleaned again on the next page load.
The tests with published IPL 2026 totals only apply to this season.
**New metric:** add it to `metrics.py`, then to the tiles or tables in `app.py`.

## Definitions

| Metric | Calculation |
|---|---|
| Batting average | runs / dismissals, including run outs at the non-striker's end |
| Batting strike rate | runs / balls faced x 100 (no-balls count as faced, wides do not) |
| Boundary % | fours and sixes / balls faced x 100 |
| Dot-ball % (batting) | balls faced with no run off the bat / balls faced x 100 |
| Economy | runs conceded / legal balls x 6 (byes and leg byes excluded) |
| Bowling average | runs conceded / wickets |
| Bowling strike rate | legal balls / wickets |
| Dot-ball % (bowling) | legal balls with nothing conceded / legal balls x 100 |

Retired hurt is not a dismissal. Run outs and obstructing the field are not credited to the
bowler. Super overs are excluded.

## Known limits of the data

- **Some extras are missing.** Match 60 gives GT 212; the published score is 218. Batting
  figures are unaffected, but economy and bowling average can be slightly too low.
- **Match 13 was 11 overs a side**, but uses the normal phase boundaries.
- A batter who was at the crease but never faced a ball is not in the file, so innings can be
  undercounted.
- Match 10, innings 2 has two legal balls numbered 18.2. Both are kept.
