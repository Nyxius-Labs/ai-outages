# Rigor report: "When the Model Goes Down: AI Outages and Software Output"

Date: 2026-12-07. Branch `rigor-audit` (local, not pushed).

**Starting state.** The branch starts from `harden` 545709f (code and outputs). The paper line was added under `paper/`: `paper-harden` 14e173a merged with `submission` 0715c99 (merge commits dc378f0 and 48f3583).

**Audit process.** Five independent auditors worked on separate copies of the repository: Reproducer, Methods Validator, Skeptic A, Skeptic B, and a Claims and Citations auditor. After the first round, the work was redone. Three further re-audit rounds followed, two with a fresh Skeptic A and a final targeted re-check. The round-by-round record is in `rigor_log.md`.

## Verdict

**PASS (with disclosed limits), and WRONG_BEFORE = yes.** The registered test is reproduced exactly and followed the plan. Every MAJOR finding in four rounds is fixed in the paper, code, README, plan amendment and submission package on `rigor-audit`. The paper no longer claims "no catch-up", "ships less code", "rules out replacement", or that placebos "show nothing". It now leads with the qualifications: the p-value is somewhat too small, the result is not significant with ±24 h modelled, about half the drop is burst pushing, timing is unsettled, and a general activity dip cannot be excluded. One item is outside this branch's reach: the **published blog** still states the old claims (section below). Correcting it is an outward action for the coordinator or owner.

## Headline after the audit

**The registered test stands.** It follows `docs/confirmation_plan.md` and reproduces exactly from the committed panels: heavy Claude Code users' pushes fall by −11.3 log points (≈ −10.7%) relative to non-AI developers in the incident hour and the next. The permutation p is 0.009 and the test's verdict is CONFIRMED. The 95% interval is:
- [−18.5, −4.2] from inverting the permutation test, assuming a constant effect;
- [−19.1, −3.5] with Newey–West standard errors (24 lags).

**Checks made after the test** (`make audit`) change what the result can carry:
- **The registered p-value is somewhat too small.** Moving all incidents by 4–168 hours (330 shifts): 9.7% fall outside the registered placebo band (nominal 5%), but only 4/330 are as large as −11.3 (rank p 0.015; 0/330 with real exposure controlled). Swings of +12 occur 21–23 h before incidents.
- **The estimate depends on a short event window.** With hours −24..+24 in the model, the incident hour and next give −7.3 (p 0.089; NW [−13.3, −1.2]) with exposure terms and −8.1 (p 0.266; [−18.2, +2.1]) with onset markers.
- **Tool loss vs a general activity dip cannot be separated.** In 2025, heavy users' untagged commits move −13.7 (p 0.65) vs tagged −10.0 (p 0.46), both imprecise.
- **Benchmark.** τ = 0.34 is a mean of hourly shares; by count it is 0.24, giving a no-replacement benchmark of 2.9% (p 0.036) instead of 4.2% (p 0.065); 0.702 with the extended-sample benchmark.
- **Timing before the posted start is unsettled.** The sum of hours −3..−1 is −11.3 in the exposure model (p 0.015) and −13.1 when incidents are capped at 1 hour. In an onset-dummy event study it is −3.2 (interval [−15.5, +9.1]). The incident texts state onset delays of a median 9 minutes, so posting lag does not explain the dip.
- **About half of the drop is burst pushing.** With pushes capped at 10 per developer-hour, the drop is −5.2 (p ≈ 0.04, interval [−8.2, −2.2]). The share of heavy users who push falls −3.9 (p ≈ 0.06).
- **Catch-up within a day cannot be ruled out.** Hours +2..+24 sum to +25.1 [−0.3, +50.6] in the exposure model and +17.4 [−46.8, +81.6] in the onset model.
- **Some checks support the drop:**
  - window ending 30 Jun 2026: −12.8 (p 0.011);
  - long incidents dropped: −9.0;
  - incidents capped at 3 hours: −12.1;
  - joint week re-dating: p = 0.023, the minimum possible with 43 shifts.
- **Jun–Aug 2026 shows no effect** (+1.1). This coincides with the loss of GH Archive coverage.

**2025 tagged commits.** They fall 12.5% in the incident hour (lags 0+1: −12.7 log points, p 0.020). There is no earlier dip (+2.8 [−2.5, +8.1]). Hours +2..+4 sum to +2.4 [−4.0, +8.9], which cannot rule out substantial catch-up.

## What was wrong before (committed paper, README, submission package and published blog)

| # | Old claim | Problem | New statement |
|---|---|---|---|
| 1 | "developers do not make up the loss"; "no catch-up"; conclusion: "A test fixed in advance confirmed this" | Not tested. The plan's own catch-up row was −8.7 (p 0.069). The post-hoc +1.5 has range [−8.9, +9.3]. The 24-h sums are wide and lean positive. | Catch-up is not ruled out (intervals above). |
| 2 | "heavy users ship/push 11% less code" | The outcome is push events, not code. About half of the drop comes from bursts of pushes. | "pushes fell 11.3 log points (≈10.7%)"; capped: −5.2 |
| 3 | GH Archive coverage "collapses after mid-August 2026 … outside the window"; plan: handled by the quality rule | The collapse starts mid-July, inside the window: pushes per member −53% heavy and −70% controls (June vs 1–15 Aug). The rule drops only 32 hours. | Corrected in the paper and in the amendment; windows ending 30 Jun and 31 Jul reported. |
| 4 | Pre-start dip explained by "incidents being posted after users begin to see errors" (blog: "posted start understates how early the drop begins") | `started_at` equals the posting time. The texts that state an onset show delays of a median 9 minutes, at most 69. | Timing is described as unsettled. |
| 5 | "The placebos show nothing" / "Placebos are null" | The placebos are imprecise. The claude.ai-only range contains −11.3, and it includes six model-wide incidents with empty component lists. | "None significant; imprecise." |
| 6 | "Heavy users do not make up for the tool with other work" / "they wait for the tool" | Against the benchmark p = 0.065 (Jun–Sep benchmark) and p = 0.702 (Feb–Sep benchmark). The benchmark's first stage has p 0.097. | Stated as a weak suggestion only. |
| 7 | Eq. (1) said to give the main effect | The code uses lags 0 and 1 only. | Text matches the code. |
| 8 | "before looking at any later data" | The record supports "before any outcome was computed". Files for about 3 weeks of the window were on disk. | Corrected; amendment section 5. |
| 9 | Citations: Murphy-Hill et al. (cited as using co-author lines), Borwankar et al. (cited as Italy/developer output), Brynjolfsson et al. ("outages too rare") | Misattributed | Rewritten; others reworded (Kreitmeir, Becker, Noy, Hua, Chu, Watanabe, Hoffmann, GitHub date 7–8 Oct). |
| 11 | Hour-shift placebo summarised by 10 hand-picked shifts ("3 of 10 significant", "none as large") | Miscalibrated both ways | Full 330-shift distribution (above) |
| 12 | "So the new data rule out full replacement"; τ "about a third" | Overreach; τ unweighted | "inconsistent with full replacement of pushes"; τ 0.24 by count |
| 10 | Units: "about 13%" (lede) vs 12.5% vs −12.7 log points; 8.5 "%" | Mixed | One figure per quantity. |

## Reproduction table (Reproducer, Skeptic B and the lead; runs in this session)

| Claim | Status |
|---|---|
| C1 registered test −11.3, range [−6.9, +8.3], p 0.009 | **REPRODUCED** exactly (`confirm.py` rerun; `results_confirmation.md` byte-identical). Seeds: p 0.0025–0.0065 with 2,000 draws each. |
| C4–C9 cohorts, hours, incidents, secondaries, Holm | **REPRODUCED**: cohort sizes rebuilt from `data/hourly_full`; every confirmation macro and `tab_confirm` cell matches. |
| GH Archive processing | **REPRODUCED**: two raw hours refetched, `process_hour.py` output DataFrame-identical; `created_at` in UTC hour H. |
| Incident timestamps | **REPRODUCED**: all UTC; `started_at` = posting time. |
| B1–B14 (2025 sample) numbers in `paper/numbers.tex` | **REPRODUCED**: all 275 macros in `numbers.tex` and the 4 tables regenerated identically by the Reproducer (B1–B14 all match). `cohort_hour_panel.csv` and `hourly_series.csv` rebuilt byte-identically; `group_hour_panel.csv` 2025 rows identical. |
| Paper numbers/tables vs outputs | **REPRODUCED**: `export_numbers.py` reproduces `numbers.tex` and `tab_*.tex` exactly; `fig_paper.py` reproduces all four figure PDFs byte-identically. |
| Post-hoc checks (`make audit`) | **REPRODUCED**: `audit_checks`, `audit_onset`, `audit_shifts` and `audit_capped` reproduce exactly on rerun, and are invariant to worker count (10 vs 3). `audit_round3.py` was added in round 4 and run once by the lead; its exact FE projection reproduces −11.29. The round-1 outputs (c31d94d) were not worker-invariant and were superseded. |

## Methods table

| Method | Verdict | Conditions (stated in the paper) |
|---|---|---|
| M1 Hourly OLS, date + hour-of-week FE, lags 0+1 | VALID WITH CONDITIONS | Start = posting time. Within-day demand surges are not absorbed. Timing before the posted start is unsettled. |
| M2 Permutation by weekly re-dating | VALID WITH CONDITIONS | Robust to joint, local and valid-week schemes (p 0.001–0.031). Hour-shift placebos fire 3/10, so the p-value is optimistic. |
| M3 Heavy vs non-AI gap | VALID WITH CONDITIONS | GitHub outages excluded as a cause. About half of the drop is burst pushing. |
| M4 Group definitions | VALID for frozen cohorts; VALID WITH CONDITIONS for the 2025 rolling definition | No selection on the outcome hour. |
| M5 Newey–West (FWL) | VALID WITH CONDITIONS | Autocorrelation persists beyond 24 lags. Week-cluster SEs depend on the week start (3.3 vs 5.5). |
| M6 Holm over 3 groups | VALID | |
| M7 "No catch-up" | INVALID as a claim; withdrawn | Intervals reported instead. |
| M8 Data-quality rule | VALID WITH CONDITIONS | Misses the mid-July 2026 cohort coverage loss. Windows ending 30 Jun and 31 Jul reported. |
| M9 Incident parsing | VALID WITH CONDITIONS | Some non-outage incidents are in scope. Six model-wide incidents with no components fall outside the treatment and into the app placebo. |

**Pre-registration compliance.** The code follows the plan on every item: sample, cohorts, outcome, treatment, lags 0+1, FE, 1,000 re-datings, two-sided p, the decision rule, and Holm. There is one mechanism deviation: third parties are identified by incident name rather than incident text. A text search of all 88 incidents shows it has no effect. Two facts in the plan are wrong: the coverage claim, and the files already on disk. Both are recorded in `docs/confirmation_plan_amendment_2026-12-07.md`. The original plan is untouched.

## Published blog (nyxius.io/blog/ai-outages/): claims now wrong, with replacement text

The blog lives at `~/ext/nyxius-labs/blog/ai-outages/index.html`. It was not edited. Old text is followed by the replacement.

1. Lede: "commits written with Claude Code fall by about 13% in that hour and are not made up later, and in a test we fixed before seeing the data, developers who use it heavily pushed about 11% less code" → "commits written with Claude Code fall by about 12.5% in that hour, and in a test we committed before computing any outcome, developers who use it heavily made about 11% fewer pushes in incident hours than developers who use no AI tools, though checks after the test show this estimate is fragile and that the lost work may be made up later."
2. "none of the four following hours is above normal by more than 2.2%" (used as evidence of no delay) → "the four following hours do not rise much in the point estimates, but their sum (+2.4, 95% interval −4.0 to +8.9) cannot rule out that much of the loss is made up."
3. "the drop grows with severity, from −29.8 … to −11.8 … −0.3" → add: "though the critical estimate rests on five hours, and in the 2026 data the ordering reverses (critical −4.8, major −12.1)."
4. "The test confirmed the 2025 result. … (p = 0.009)" → add: "The 95% interval is about −18.5 to −4.2. Checks we ran afterwards weaken it: with a day on either side of each incident in the model the drop is −7 to −8 and not significant, and about half of it comes from developers pushing many times in an hour (counting at most ten pushes per developer-hour, it is −5.2)."
5. "The placebos in the plan show nothing." → "None of the placebos in the plan is significant, but they are imprecise: the claude.ai-only test cannot rule out an effect of the main size."
6. "This fits incidents being posted after users begin to see errors … the posted start time understates how early the drop begins." → "Where incident texts say when errors began, they were posted a median of 9 minutes later, so posting delays do not explain this dip; whether heavy users' activity is already lower before incidents for other reasons is unsettled."
7. "the three hours after the incident sum to about zero (+1.5, p = 0.73), so heavy users do not make up the lost pushes later either" → "the three hours after sum to +1.5 (95% interval about −5 to +8), and over the following day the estimates lean towards recovery, so we cannot tell whether heavy users make up the lost pushes later."
8. "Claude-tagged commits are about a third of their commits … about 4%. The estimated drop is about twice that, which suggests that some of their other work stops as well, as it would if they wait" → "Claude-tagged commits are about a quarter of their commits, so … their pushes would fall by about 3–4%. The estimated drop is larger, but not precisely so (p 0.04–0.07, and 0.70 against a benchmark from a longer 2025 sample), and heavy users' activity may simply dip at incident times; we cannot tell whether they wait for the tool."
9. "GH Archive's coverage collapses after mid-August 2026" → "GH Archive's coverage falls sharply from early July 2026, inside our test window; ending the window on 30 June gives a similar estimate (−12.8)."
10. "On 3 December 2026, before analyzing any later data, we committed a written plan" → "On 3 December 2026, before computing any outcome from the later data, we committed a written plan."
11. "an incident is a period of lost output rather than a pause in one tool" → "incident hours show fewer public pushes, though whether that is lost output or work done later is still open."
12. "The estimate is close to the 8.5 from 2025": the 2025 figure is −8.5 log points (p 0.118), not significant. Add "(not significant in 2025)".

## Not audited / open
- The blog corrections above are outward actions, so they were not done here.
- MINOR, not fixed:
  - shared module-level RNG in `confirm.py`/`robustness.py` (F7);
  - permutation p without the +1 correction (F8; at p 0.009 the corrected value is 0.010);
  - Table 2 degrees of freedom, mixed units in figures, hard-coded weeks in `fig_pooled` (F11);
  - the bot filter catches only "[bot]" (F12);
  - `analyze_groups.py` HAC SEs are degenerate (not used in the paper);
  - `build_groups.py` has no end date (2025 rows unaffected);
  - negative numbers from macros print with a hyphen, not a minus sign, in running text (cosmetic, throughout).
- The strict app-placebo variant (+3.6, p 0.59) exists only in Skeptic B's scratch code.
- There is no archived (Wayback) citation for the 2025 Claude Code co-author default.
- The author TODO and the "Preliminary; do not cite" line remain in `main.tex`. They are for the owner, per `paper/submission/CHECKLIST.md`.
- Not audited: private-repository behaviour (no data), and GH Archive's internal completeness beyond the coverage series.
