# When the Model Goes Down: AI outages and software output

Research repo (Nyx(ius) Labs). It asks how much public software output depends on AI coding agents being available, using Claude service incidents as short, unannounced removals of the tool, measured on GitHub.

**Status (2026-12-07, after a rigor audit; see `rigor_report.md`):** the working paper is in `paper/` on branch `rigor-audit` (and on `paper-draft`).
- **Tagged commits (2025):** major/critical incidents touching the API or Claude Code cut Claude-tagged commits by 12.5% in the incident hour (lags 0+1: −12.7 log points, p = 0.020). Hours +2..+4 show no rebound (+2.4, 95% CI [−4.0, +8.9]), which cannot rule out substantial catch-up. Placebos (claude.ai-only, Copilot) are imprecise. Robust to dropping GitHub-incident hours.
- **Total output, registered test (Oct 2025 – Aug 2026):** under the plan in `docs/confirmation_plan.md` (pushed 02:41 UTC 3 Dec 2026, before any outcome was computed), heavy Claude users' pushes fall 11.3 log points relative to developers with no AI marker in their commits, summed over the incident hour and the next; nearly all of it is in the incident hour (−11.5 vs +0.2), about 11% of that hour's pushes (permutation p = 0.009; 95% CI about [−18.7, −3.8] by test inversion, [−19.1, −3.5] Newey-West). The test passed. Every registered test (Holm family, catch-up −8.7 p 0.069, severity splits, both placebos) is in `output/results_review.md` s.1 and the paper's Table 4.
- **Checks made after the test (`make audit`; `output/results_audit.md`, `results_shifts.md`, `results_capped.md`, `results_onset.md`, `results_round3.md`):** the drop holds with the window ending 30 Jun 2026 (−12.8), with long incidents dropped or capped, and under joint re-dating. Moving all incidents by 4–168 hours gives an estimate as large in only 4 of 330 shifts (rank p 0.015), but 9.7% of shifts leave the registered placebo range, so the registered p is somewhat too small (`results_round3.md`); with hours −24..+24 in the model the estimate is −7.3 (p 0.089, exposure) or −8.1 (p 0.266, event study), not significant; in 2025, heavy users' untagged commits fall about as much as tagged ones (−13.7 vs −10.0, both imprecise), so a general activity dip at incident times cannot be excluded; pushes are lower before the posted start in some models (−3.2 to −11.3); counting at most 10 pushes per developer-hour the drop is −5.2 (p ≈ 0.04), and the share of heavy users who push falls −3.9 (p ≈ 0.06); catch-up within a day cannot be ruled out; Jun–Aug 2026 shows no effect (+1.1), during GH Archive's coverage loss. Outside-review checks (`code/audit_review.py`, `output/results_review.md`): the three hours before the posted start sum to −11.3 (p 0.029) and the dip is unexplained (re-timing to the earliest linked status-page incident shrinks it to −8.8, but moving as many random incidents by the same amounts shrinks it more, −7.2 on average; dropping incidents within 48 h of a model launch leaves −11.4; placebo incidents show no pre-start dip but cannot rule one out); heavy minus light −9.8 (p 0.013); within heavy users no gradient by tagged commits (thirds −10.8, −8.4, −6.7) or tagged share (−7.1 vs −4.3), with intervals too wide to rule out a large one; excluding possibly automated accounts −12.4 to −14.9 under several rules. The registered model over hours −24..+24 gives −7.3 (p 0.078) against hours more than a day away, and hours 0,+1 are 8.5 lower than the rest of that window (p 0.032). See `docs/confirmation_plan_amendment_2026-12-07.md` and `rigor_report.md`.

## Design in one paragraph
In 2025, Claude Code appended a `Co-Authored-By: Claude` trailer to commits by default. Using GH Archive's complete hourly GitHub event stream (main sample Jun–Sep 2025; extended sample from Claude Code's launch, 24 Feb 2025), we count Claude-tagged commits and classify developers as Claude users from the *previous* 7 days only. We relate both to every incident on status.claude.com (start/end time, severity, affected components) with date and hour-of-week fixed effects. Inference uses permutation: each incident is re-dated to the same weekday and hour in a random other week. Placebos: incidents that touch only claude.ai, GitHub Copilot incidents, other-AI commits, and other-AI users.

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
  build_cohort.py     frozen cohorts for the confirmation sample (classified 10 Sep - 8 Oct 2025)
  confirm.py          pre-registered confirmation test (+ labelled post-hoc checks, event-time figure)
  robustness.py       windows, leads (joint test), sample splits, severity, placebos, leave-one-out
  checks.py           within-sample re-dating and no-control checks of the main estimate (added later)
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
make confirm     # pre-registered confirmation test (needs the Oct 2025 - Aug 2026 panels: make data-conf panels-conf)
make audit       # rigor-audit checks of the confirmation result (not in the plan; ~40 min)
# run times on 12 cores (2026-12-03): results ~19 min (permutation 9, robustness 4, checks 5),
# results-ext ~23 min, confirm ~12 min. All random draws use fixed seeds; outputs reproduce exactly.
# The paper's numbers need all four, in the order results-ext, confirm, results, audit (export_numbers.py,
# the last step of results, reads the other outputs); then copy output/tex/* and figures/*_paper.pdf to paper/.
# full rebuild from raw GH Archive (about 3 hours, about 270 GB streamed):
make data data-ext panels results results-ext
```

## Data notes
- GitHub removed commit messages from public PushEvents at 2025-10-08 17:00 UTC, so trailer-based measurement ends then. GH Archive recorded almost nothing from then to 2025-10-14 20:00 UTC. From early July 2026 its coverage of the cohorts falls sharply (pushes per member −53% heavy, −70% controls, June vs 1–15 Aug 2026) while total pushes rise, so the data-quality rule does not catch it.
- Hours with under half the trailing-week median pushes are dropped (e.g. 8 Sep 2025 18–23 UTC, GitHub's Events API brownout). Leads and lags are matched on clock time.
- GH Archive is missing 3 hours in the window, including 17–18 UTC on 12 Jun 2025 (the Google Cloud outage). That date is excluded from the main specification as a common shock.
- Status-page incident data © the respective providers; GH Archive data is public GitHub event data.
