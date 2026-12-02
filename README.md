# When the Model Goes Down: AI outages and software output

Research repo (Nyx(ius) Labs). It asks how much public software output depends on AI coding agents being available, using Claude service incidents as short, exogenous removals of the tool, measured on GitHub.

**Status:** working paper draft (`paper/main.tex`). The results are preliminary.

## Design in one paragraph
Claude Code appends a `Co-Authored-By: Claude` trailer to commits by default. Using GH Archive's complete hourly GitHub event stream (Jun–Sep 2025), we count Claude-tagged commits and classify developers as Claude users from the *previous* 7 days only. We relate both to every incident on status.claude.com (start/end time, severity, affected components) with date and hour-of-week fixed effects. Inference uses permutation: each incident is re-dated to the same weekday and hour in a random other week. Placebos: incidents that touch only claude.ai, GitHub Copilot incidents, other-AI commits, and other-AI users.

## Layout
```
code/
  process_hour.py     stream one GH Archive hour -> per-actor counts (pushes, commits, Claude/other-AI trailers)
  fetch_full.sh       download + process Jun–Sep 2025 (deletes raw files after processing)
  build_groups.py     rolling 7-day classification -> data/derived/group_hour_panel.csv
  analyze_full.py     aggregate hourly design by incident severity x scope (Table: severity)
  analyze_groups.py   within-hour Claude-users-vs-controls design
  fig_pooled.py       headline event study with permutation bands
  permutation.py      pooled pre-specified test + permutation p-values + robustness rows
  export_numbers.py   writes paper/numbers.tex and paper/tab_severity.tex from output/
  analyze.py          original 3-event pilot (superseded; kept for the record)
data/
  status/             status-page incident JSON (Claude, Copilot), as fetched 2026-12-02
  derived/            hourly_series.csv, group_hour_panel.csv (small; committed)
  hourly_full/        per-actor hourly summaries (~0.5 GB; gitignored; `make data` rebuilds)
output/  figures/  paper/  docs/pilot_notes.md
```

## Reproduce
```bash
pip install -r requirements.txt
make results     # estimates, figures and paper numbers from the committed derived panels
make paper       # needs tectonic or latexmk (or upload paper/ + figures/ to Overleaf)
# full rebuild from raw GH Archive (about 3 hours, about 270 GB streamed):
make data panels results
```

## Data notes
- GitHub removed commit messages from public PushEvents around Oct 2025, so trailer-based measurement ends then.
- GH Archive is missing 3 hours in the window, including 17–18 UTC on 12 Jun 2025 (the Google Cloud outage). That date is excluded from the main specification as a common shock.
- Status-page incident data © the respective providers; GH Archive data is public GitHub event data.
