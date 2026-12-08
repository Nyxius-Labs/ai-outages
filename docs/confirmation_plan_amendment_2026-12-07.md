# Amendment to the confirmation plan (2026-12-07)

The original plan, `docs/confirmation_plan.md` (commit 17e3ff7, pushed 02:41 UTC on 3 December 2026), is unchanged and stays the record. This note corrects two factual statements in it and records how the registered test was actually run. It does **not** change the primary test, its sample, or its decision rule, and the registered result (heavy users' gap −11.3 log points, permutation p = 0.009, CONFIRMED by the plan's rule) stands as computed.

**Data seen when this note was written:** everything. That includes the registered result, all secondary and post-hoc results in `output/results_confirmation.md`, and the rigor-audit checks in `output/results_audit.md` and `output/results_onset.md`. Nothing in this note can be read as a pre-specified choice.

## 1. The coverage collapse is inside the window, and the data-quality rule does not catch it
The plan says GH Archive's coverage collapses "from early August 2026" and that this is "handled by the existing data-quality rule" (drop hours with fewer pushes than half the centred 168-hour median). That is wrong in two ways.
- Cohort pushes per member start falling in early July 2026. From June 2026 to 1–15 August 2026 they fall by 53% for heavy users and 70% for controls (`output/results_onset.md`).
- The rule looks at total pushes, which rise over the same period (+19%), so it drops only 32 hours in the whole window.

The registered test was run exactly as written, on the full window to 15 August 2026. Ending the window on 31 July 2026, a check made after the result was known, gives a similar estimate (`output/results_audit.md`).

## 2. The third-party exclusion was implemented by incident name, not incident text
- **What the plan says:** an incident is excluded as a third-party outage only if the provider's own incident text names the third party.
- **What the code does:** `code/confirm.py` searches incident names only.
- **Effect:** none. A search of the update texts of all 88 treated incidents finds no third-party cause. The one hit, "GitHub", refers to Anthropic's own IP-address change. Both rules exclude nothing.

## 3. Status of the analyses beyond the primary test
Several analyses are not part of the plan. All were run after the primary result was known, and the paper labels them that way:
- the GitHub-incident robustness row;
- the post-hoc block in `confirm.py`;
- everything in `code/audit_checks.py` and `code/audit_onset.py`: confidence intervals, the hours before the posted start, catch-up up to 24 hours, the window ending 31 July 2026, hour-of-week × month fixed effects, sub-periods, the common-shift permutation, and posting delays.

## 4. Treatment timing
The plan does not say what an incident's start time means. In the status-page data, the start time of every treated incident equals its posting time. That is the time used, both in the registered test and everywhere else.

## 5. What was on disk when the plan was pushed
The plan says it was written "before any outcome data from the confirmation window was analyzed (the data download was still running)". That is accurate as far as the record shows: the first results commit came 84 minutes after the plan push, and the download finished at 03:23 UTC. But the per-actor hourly files are stamped with when they were written, and those stamps show that files from 1 October to about 5 November 2025 were already on disk before the push at 02:41 UTC. That is roughly the first three weeks of the outcome window. Nothing in the repository computes an outcome from them before the plan, but their existence should be stated.

## 6. Robustness reported after the result (summary, not part of the plan)
The paper reports the registered result with checks made afterwards (`output/results_audit.md`, `output/results_shifts.md`, `output/results_capped.md`). In brief:
- the drop holds for the window ending 30 June 2026;
- moving incidents by hours instead of weeks: 4 of 330 shifts (4 to 168 hours) give an estimate as large as the registered one, but 9.7% fall outside the registered placebo range, so the registered p-value is somewhat too small (`code/audit_round3.py`);
- with hours from 24 before to 24 after the start in the model, the incident-hour estimate is -7.3 (p 0.089) or -8.1 (p 0.266), not significant;
- the hours before the posted start show a dip in some models;
- about half of the drop comes from hours with many pushes per developer.

## Addendum, 7 December 2026 (evening): outside-review checks

**Data seen when this addendum was written:** everything, including every result above. Nothing here is pre-specified, and the original plan is unchanged.

An outside review asked for further checks of the registered result. They are in `code/audit_review.py` (run by `make audit`; account-level inputs from `code/build_actor_panel.py`) and `output/results_review.md`. In brief:
- **Every registered test in one table**, including the all-Claude-users test in the Holm family, the catch-up row, the critical-only and major-only rows and both placebo treatments, each with an interval from inverting the permutation test. The plan's weighting by group size was declared unnecessary in the plan and was not run.
- **The hours before the posted start.** Re-timing 24 incidents to the earliest linked status-page incident or stated onset shrinks the dip; dropping incidents within 48 h of a model launch (dates from Anthropic's release notes, `data/releases/anthropic_releases.csv`) or the day of the AWS us-east-1 outage (20 Oct 2025) does not change the result; placebo incidents show no earlier dip.
- **The registered model with hours −24..+24** is the paper's main figure: the incident hour and the next sum to −7.3 (p 0.078).
- **Who drops:** heavy minus light tested directly (−9.8, p 0.013); own working hours vs other hours (difference not significant); no dose-response by tagged-commit intensity (top third −6.7 vs bottom third −10.8); excluding 190 accounts flagged as possibly automated gives −14.9.
- The rules for linked incidents, working hours and automated accounts were chosen after the result was known.

## Addendum, 8 December 2026: rigor round on the outside-review checks

**Data seen when this addendum was written:** everything. Nothing here is pre-specified; the original plan is unchanged.

Auditors asked for further checks (`code/audit_review.py` section 8 and the contrasts in section 3):
- **Random re-timing benchmark.** Moving 24 randomly chosen treated incidents earlier by the same amounts as the linked-incident rule shrinks the pre-start dip to −7.2 on average (sd 1.2), more than the rule does (−8.8). The rule therefore gives no evidence of late posting; the dip is unexplained. The statement above that re-timing "shrinks the dip" stands, but it is not evidence about posting.
- **Contrasts in the −24..+24 model.** Hours 0,+1 minus twice the mean of hours with |k| ≥ 4: −8.5 (p 0.032); minus twice the mean of hours −24..−1: −7.9 (p 0.060).
- **Dose response.** Thirds of heavy users by tagged share: −7.1 (lowest) and −4.3 (top), difference +2.8, interval [−12.4, +18.0]. Light users with 1–9 and 10–39 tagged commits: −1.9 and −1.0. The data cannot rule out a large gradient; "no dose response" above should be read as "no detectable gradient".
- **Automated-account rules.** Each criterion alone, and a looser rule (20% of hours, 5% in quietest six hours, or 30 pushes in an hour), give −12.4 to −13.9, all p ≤ 0.004.
- **Intervals** now spread the null effect evenly over the summed hours, with zero always on the grid; bounds move by at most about 0.1 for two-hour sums.
