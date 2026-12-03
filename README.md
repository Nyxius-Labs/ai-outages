# When the Model Goes Down: AI outages and software output

Research repo (Nyx(ius) Labs). It asks how much public software output depends on AI coding agents being available, using Claude service incidents as short, exogenous removals of the tool, measured on GitHub.

**Status (2026-12-02):** analysis code and results. The working paper lives on the `paper-draft` branch (`paper/`).
- **Robust:** major/critical incidents cut Claude-tagged commits by about 13% (p = 0.02 main sample; p = 0.005 weighted, Feb–Sep), with no catch-up. Leads are jointly zero, leave-one-out estimates range −14 to −11, and the claude.ai-only and Copilot placebos are null.
- **Suggestive:** heavy users' total pushes fall about 8.5% vs non-AI developers (p ≈ 0.10–0.12). All users and light users show no significant effect.
- **Next:** follow pre-Oct-2025 classified developers' pushes into 2026 (most promising); Codex incidents as a second first stage.

## Design in one paragraph
Claude Code appends a `Co-Authored-By: Claude` trailer to commits by default. Using GH Archive's complete hourly GitHub event stream (main sample Jun–Sep 2025; extended sample from Claude Code's launch, 24 Feb 2025), we count Claude-tagged commits and classify developers as Claude users from the *previous* 7 days only. We relate both to every incident on status.claude.com (start/end time, severity, affected components) with date and hour-of-week fixed effects. Inference uses permutation: each incident is re-dated to the same weekday and hour in a random other week. Placebos: incidents that touch only claude.ai, GitHub Copilot incidents, other-AI commits, and other-AI users.

## Layout
```
code/
  process_hour.py     stream one GH Archive hour -> per-actor counts (pushes, commits, Claude/other-AI trailers)
  fetch_full.sh       download + process Jun–Sep 2025 (deletes raw files after processing)
  build_groups.py     rolling 7-day classification -> data/derived/group_hour_panel.csv
  analyze_full.py     aggregate hourly design by incident severity x scope (Table: severity)
  analyze_groups.py   within-hour Claude-users-vs-controls design
  fig_pooled.py       headline event study with permutation bands
  permutation.py      pooled pre-specified test, developer groups (π, ρ), WLS, permutation p-values
  export_numbers.py   writes output/tex/{numbers,tab_*}.tex: every number/table the paper quotes
  robustness.py       windows, leads (joint test), sample splits, severity, placebos, leave-one-out
  groups_io.py        loads the group panel (all/heavy/light Claude users, other-AI, controls)
  analyze.py          original 3-event pilot (superseded; kept for the record)
data/
  status/             status-page incident JSON (Claude, Copilot), as fetched 2026-12-02
  derived/            hourly_series.csv, group_hour_panel.csv (small; committed)
  hourly_full/        per-actor hourly summaries (~0.5 GB; gitignored; `make data` rebuilds)
output/  figures/  docs/pilot_notes.md
```

## Branches
- `main`: data pipeline, analysis code, results, figures.
- `paper-draft`: only what Overleaf needs (main.tex, refs.bib, generated tables/numbers, figure). Never merge between the branches. To refresh the paper's numbers: `make results` here, then copy `output/tex/*` and `figures/fig_headline_pooled.png` into `paper-draft`.

## Reproduce
```bash
pip install -r requirements.txt
make results     # main sample: estimates and figures from the committed derived panels
make results-ext # extended sample (outputs *_ext.md)
# full rebuild from raw GH Archive (about 3 hours, about 270 GB streamed):
make data data-ext panels results results-ext
```

## Data notes
- GitHub removed commit messages from public PushEvents around Oct 2025, so trailer-based measurement ends then.
- Hours with under half the trailing-week median pushes are dropped (e.g. 8 Sep 2025 18–23 UTC, GitHub's Events API brownout). Leads and lags are matched on clock time.
- GH Archive is missing 3 hours in the window, including 17–18 UTC on 12 Jun 2025 (the Google Cloud outage). That date is excluded from the main specification as a common shock.
- Status-page incident data © the respective providers; GH Archive data is public GitHub event data.
