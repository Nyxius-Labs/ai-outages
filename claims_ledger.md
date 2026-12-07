# Claims ledger: "When the Model Goes Down" (rigor audit, 2026-12-07)

Audited state: branch `rigor-audit` = `harden` (545709f, code/outputs) + `paper-harden` (14e173a) + `submission` (0715c99), the paper line placed under `paper/`.
Published blog: ~/ext/nyxius-labs/blog/ai-outages/index.html (nyxius.io/blog/ai-outages/).
Pre-registration: `docs/confirmation_plan.md`, commit 17e3ff7 (pushed 02:41 UTC 3 Dec 2026).

Artifacts: `code/*.py` (Makefile targets `results`, `results-ext`, `confirm`), `data/derived/*.csv`, per-actor hourly files `data/hourly_full/*.csv.gz` (13,077 hours, Feb 2025 - 15 Aug 2026; GH Archive raw files were deleted after processing), `data/status/**` (status-page JSON). Numbers reach the paper through `code/export_numbers.py` -> `paper/numbers.tex` and `paper/tab_*.tex`.

## A. Headline / confirmation-sample claims

| ID | Claim (location) | Value | Producing artifact |
|---|---|---|---|
| C1 | Pre-registered test: heavy Claude users' pushes vs non-AI developers fall during major/critical API/Claude Code incidents (abstract, intro, Sec 5, Table 4, conclusion, blog, README) | -11.3 log points, placebo range [-6.9, +8.3], perm p = 0.009, verdict CONFIRMED | `code/confirm.py` (primary block) on `data/derived/cohort_hour_panel.csv` (`code/build_cohort.py`) |
| C2 | Confirmation analysis follows the plan exactly (sample, cohorts, outcome, treatment, spec, test, sidedness) | - | plan vs `code/build_cohort.py`, `code/confirm.py`, `code/permutation.py`, `code/analyze_full.py` |
| C3 | Plan committed before any confirmation outcome data were analysed (Sec 5, blog) | commit 17e3ff7 02:41 UTC; first results a0a411b 04:06 | git log, file mtimes of `data/hourly_full`, `output/fetch_conf.log` |
| C4 | Cohort sizes | heavy 2,699; light 33,173; other-AI 21,730; controls 3,520,222 | `data/derived/cohort_sizes.txt` |
| C5 | Outcome window hours used / dropped; incidents | 7,288 hours; 32 dropped; 88 incidents, 261 exposed hours | `output/results_confirmation.md` |
| C6 | Secondary groups, Holm (Table 4) | all users -3.7 (p .047, Holm .141); light -1.5 (.399); other-AI +3.1 (.120, Holm .240) | `code/confirm.py` |
| C7 | "Light users and users of other AI tools show no change" (intro); "the two placebos show nothing" (Sec 5, blog) | see C6, C9 | `code/confirm.py` |
| C8 | Robust to dropping GitHub-incident hours (confirmation) | -11.1, p = 0.005 (114 hours dropped) | `code/confirm.py`, `analyze_full.github_incident_hours` |
| C9 | claude.ai-only placebo +3.1 (p .581); Copilot placebo -1.8 (p .668); critical -4.8 (.608); major -12.1 (.007); lag 0 only -11.4 (.005); lags 0-3 -8.7 (.069); leads joint p .086 | | `code/confirm.py` |
| C10 | "No catch-up" for heavy users: hours +2..+4 sum +1.5 (p .726) (abstract, Sec 5, conclusion, blog "do not make up the lost pushes later either") | | `code/confirm.py` post-hoc block |
| C11 | Post-hoc: lags 0+1 with leads in model -8.0 (p .042); total -3..+4 = -17.8 (p .015) | | `code/confirm.py` |
| C12 | Heavy users lose more than their tagged work: benchmark 4.2%; new data below benchmark p = 0.065; 2025 p = 0.424 (Sec 6); abstract "Heavy users do not make up for the tool with other work while it is down"; blog "estimated drop is about twice that, which suggests some of their other work stops as well" | | `code/export_numbers.py` |
| C13 | "11.3 log points" described as "about 11 percent" / "11% less code" (abstract, blog, README) | | interpretation |

## B. 2025 sample (Jun-Sep 2025; extended Feb-Sep 2025)

| ID | Claim | Value | Artifact |
|---|---|---|---|
| B1 | Tagged commits fall in incident hour (Fig 1, intro, blog "fall by about 13%" lede / 12.5% body) | -12.5% at lag 0; placebo [-8.2, +9.5] | `code/fig_paper.py` / `fig_pooled.py` |
| B2 | Main aggregate effect lags 0+1 | -12.7 log points, p = 0.020 | `code/permutation.py` |
| B3 | Lost commits do not reappear: no following hour above +2.2% (intro, blog) | 2.2 | `fig_pooled.py` event study |
| B4 | Other-AI commits placebo outcome | -5.1, p .463 | `permutation.py` |
| B5 | Extended sample, weighted, same estimate | -12.7, p .005 (unweighted ext -12.8, p .118 not cited in text) | `permutation.py` AO_TAG=_ext |
| B6 | Severity ordering critical/major/minor (lag 0) | -29.8 / -11.8 / -0.3 | `analyze_full.py` (Table 2, HAC) |
| B7 | claude.ai-only placebo +4.9 (p .55); Copilot +3.4 (p .71) (blog, Table 3) | | `robustness.py` |
| B8 | Drop 31 GitHub-incident hours: -10.9, p .036 | | `robustness.py` |
| B9 | Leads sum +3.2 (p .55), joint p .26; drop 25 Jul -14.7; LOO range [-14.0, -10.9]; incl. 12 Jun -19.8 (p .001) | | `robustness.py`, `permutation.py` |
| B10 | Valid-weeks re-dating p < 0.001; no-control -13.3 (p .027); heavy valid-weeks p .021 | | `code/checks.py` |
| B11 | Groups (Table 3): heavy gap -8.5 (p .118); first stage -12.4 (p .097); all users -5.8 (.239); light -3.6 (.590); other-AI +2.8 (.539); WLS ext heavy -8.5 (.097) | | `permutation.py` |
| B12 | Counts: 135 incidents, 27 pooled, median 0.84 h, 2,916 hours, 9 bad hours, tagged share 0.56%, heavy top quarter making 67% of tagged commits, ~9,959 Claude users | | `export_numbers.py` |
| B13 | Size: 562 tagged/hour; 67 lost per fully covered hour; 40 exposure hours; 2,727 lost; 0.17% | | `export_numbers.py` |
| B14 | Heavy users' tagged share 0.34; only-tagged benchmark 4.2% | | `export_numbers.py` |

## C. Methods and the assumptions they need

| ID | Method | Assumptions |
|---|---|---|
| M1 | Hourly OLS with date + hour-of-week FE, effect = beta0+beta1 | treatment timing (posted start) measured correctly in UTC; GH Archive hour files = UTC hour of push; no anticipation; FE absorb confounding seasonality |
| M2 | Permutation by re-dating incidents to same weekday/hour in random other week; two-sided p | exchangeability of incident timing across weeks given FE; outcome noise stationary across weeks; dependence among incidents (clusters on same day) preserved or irrelevant; dropping out-of-sample placebo incidents |
| M3 | Within-hour gap heavy vs non-AI | common shocks (GitHub outages, holidays) hit groups equally in logs; no group-specific shock coinciding with incidents |
| M4 | Group definition (rolling 7-day for 2025; frozen 28-day cohort for confirmation) | no selection on the outcome hour; cohorts not mechanically related to incidents |
| M5 | Newey-West HAC (24 lags) after FWL for Table 2 | serial correlation fits within 24 lags; many incident hours |
| M6 | Holm across 3 group tests | valid marginal p-values |
| M7 | "No catch-up" | requires a test with power / equivalence bound, not a non-significant positive |
| M8 | Data-quality rule (drop hours < 0.5 x centred 168-h median) | rule not related to incidents |
| M9 | Incident parsing (<= 48 h; code scope components contain "Claude API"/"Claude Code"; impact = final incident impact) | |
