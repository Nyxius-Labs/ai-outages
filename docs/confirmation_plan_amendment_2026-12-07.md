# Amendment to the confirmation plan (2026-12-07)

The original plan, `docs/confirmation_plan.md` (commit 17e3ff7, pushed 02:41 UTC on 3 December 2026), is unchanged and stays the record. This note corrects two factual statements in it and records how the registered test was actually run. It does **not** change the primary test, its sample, or its decision rule, and the registered result (heavy users' gap −11.3 log points, permutation p = 0.009, CONFIRMED by the plan's rule) stands as computed.

**Data seen when this note was written:** everything. That includes the registered result, all secondary and post-hoc results in `output/results_confirmation.md`, and the rigor-audit checks in `output/results_audit.md` and `output/results_onset.md`. Nothing in this note can be read as a pre-specified choice.

## 1. The coverage collapse is inside the window, and the data-quality rule does not catch it
The plan says GH Archive's coverage collapses "from early August 2026" and that this is "handled by the existing data-quality rule" (drop hours with fewer pushes than half the centred 168-hour median). That is wrong in two ways.
- Cohort pushes per member start falling in mid-July 2026. From June 2026 to 1–15 August 2026 they fall by 53% for heavy users and 70% for controls (`output/results_onset.md`).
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
