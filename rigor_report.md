# Rigor report: "When the Model Goes Down: AI Outages and Software Output"

Date: 2026-12-07; round 5 (outside review) 2026-12-08. Branch `rigor-audit` (local, not pushed).

**Starting state.** The branch starts from `harden` 545709f (code and outputs). The paper line was added under `paper/`: `paper-harden` 14e173a merged with `submission` 0715c99 (merge commits dc378f0 and 48f3583).

**Audit process.** Five independent auditors worked on separate copies of the repository: Reproducer, Methods Validator, Skeptic A, Skeptic B, and a Claims and Citations auditor. After the first round, the work was redone. Three further re-audit rounds followed, two with a fresh Skeptic A and a final targeted re-check. The round-by-round record is in `rigor_log.md`.

## Verdict

**PASS (with disclosed limits), and WRONG_BEFORE = yes.** The registered test is reproduced exactly and followed the plan. Every MAJOR finding in four rounds is fixed in the paper, code, README, plan amendment and submission package on `rigor-audit`. The paper no longer claims "no catch-up", "ships less code", "rules out replacement", or that placebos "show nothing". It now leads with the qualifications: the p-value is somewhat too small, the result is not significant with ±24 h modelled, about half the drop is burst pushing, timing is unsettled, and a general activity dip cannot be excluded. The published blog was corrected in round 5 by the coordinator's authorization (nyxius-labs commits c70038e, merged in PR #13, and f8da402 on the local branch `blog-ai-outages-final`, not pushed by this session); the section below records what changed.

## Round 5 (2026-12-08): outside review of 7 December

An outside review (`~/active-papers/.coord/reviews_2026-12-07.md`, "When the Model Goes Down") was checked point by point (table in `~/active-papers/when-the-model-goes-down/CHECK.md`). Most points held. The reviewer was wrong on three: the 3–4% benchmark already compares two two-hour sums (−12.4 tagged-commit drop × τ); the two +3.1 values are a rounding coincidence (+3.129, +3.098); and the shift p of "0.012" is 4/330, which we report with the +1 convention as 0.015. New code: `code/build_actor_panel.py` and `code/audit_review.py` (sections 1–8, in `make audit`). Three fresh auditors (Reproducer, Skeptic A, Claims and Citations) then checked the round, and one re-check round followed.

**What changed in the results.**
- **Registered test unchanged:** −11.3 log points, p 0.009. Nearly all of it falls in the incident hour (−11.5 vs +0.2). The inverted interval is [−18.7, −3.8], with the null now spread evenly over the summed hours.
- **Every registered test is now reported:**
  - Holm family: all Claude users −3.7, Holm p 0.141; light −1.5, 0.399; other-AI +3.1, 0.240.
  - Catch-up (hours 0..3): −8.7, p 0.069.
  - Critical −4.8 (p 0.608); major −12.1 (p 0.007).
  - claude.ai placebo +3.1 (p 0.581); Copilot placebo −1.8 (p 0.668).
- **Hours −24..+24 in the model:**
  - Hours 0,+1 = −7.3 (p 0.078), measured against hours more than a day away.
  - Against the rest of the window: −8.5 (p 0.032). Against the day before: −7.9 (p 0.060).
  - 1 of 49 coefficients lies outside its band.
  - The crude bound of 9.1 was dropped as non-diagnostic.
- **Dip before the posted start:** −11.3 (p 0.029) in the −3..+4 model. It is unexplained.
  - Re-timing to the earliest linked incident: −8.8. Random re-timing of as many incidents: −7.2 on average, a larger reduction in 92% of draws. So the rule gives no evidence of late posting, though it cannot rule late posting out.
  - Launch exclusion: registered statistic −11.4.
  - Placebo pre-periods +0.1 and −3.2, with wide intervals.
  - The AWS and Fable 5 checks could not fail and are demoted.
- **Who drops:**
  - Heavy minus light: −9.8 (p 0.013).
  - Own working hours −12.2 vs other hours −5.7. The difference is not significant (p 0.38).
  - Thirds by tagged commits: −10.8, −8.4, −6.7. Thirds by tagged share: −7.1 and −4.3 (difference +2.8, [−12.4, +18.0]). No detectable gradient, and a large one cannot be ruled out.
  - Without possibly automated accounts: −14.9; −12.4 to −13.9 across the other rules.
- **Group drift:** the share of heavy users pushing in a month falls from 77% to 54% by June 2026.

**What changed in the text.**
- Catch-up is reported as registered.
- The origin of the hypothesis is stated: the 2025 estimate of 8.5, p 0.12, one of three groups.
- The headline is a two-hour sum, almost all in the incident hour.
- The comparison group is "no AI marker in their commits".
- The 2,727 / 0.17% cost figure is dropped.
- The firm framing is cut to one sentence, and the design is stated as the contribution.
- The main figure is now hours −24..+24 with 1,000 draws, at full width.
- Citations were added and verified: Hua 2026, Kreitmeir and Raschky, Robbes et al. 2026, Rambachan and Roth 2023, AWS 2025.

**Re-check round.** A fresh Skeptic A and a fresh Claims auditor found no FATAL issues. They found 7 MAJOR wording issues and fewer than 20 MINOR ones; all are fixed. Two remain open: the middle tagged-share third is not reported, and section 4 and section 7 of `results_review.md` give two different-draw intervals for the same catch-up row.

**New headline.** Heavy users push less in the hour of a Claude incident (registered test passed). In a model with a day on either side, the incident hours are lower than the rest of that window (p 0.03), though not significantly so against the day before alone (p 0.06). But pushes are about as low before incidents are posted, a dip we cannot explain. Within heavy users, the data cannot say whether the drop grows with use. Whether the lost work is made up later is also open.

## Headline after the audit

**The registered test stands.** It follows `docs/confirmation_plan.md` and reproduces exactly from the committed panels: heavy Claude Code users' pushes fall by −11.3 log points (≈ −10.7%) relative to developers with no AI marker in their commits in the incident hour and the next. The permutation p is 0.009 and the test's verdict is CONFIRMED. The 95% interval is:
- [−18.7, −3.8] from inverting the permutation test, assuming a constant total effect spread over the two hours (round 5; earlier [−18.5, −4.2]);
- [−19.1, −3.5] with Newey–West standard errors (24 lags).

**Checks made after the test** (`make audit`) change what the result can carry:
- **The registered p-value is somewhat too small.** Moving all incidents by 4–168 hours (330 shifts): 9.7% fall outside the registered placebo band (nominal 5%), but only 4/330 are as large as −11.3 (rank p 0.015; 0/330 with real exposure controlled). Swings of +12 occur 21–23 h before incidents.
- **The estimate depends on a short event window.** With hours −24..+24 in the model, the incident hour and next give −7.3 (p 0.078, interval [−15.3, +0.8]; `results_review.md`) with exposure terms, measured against hours more than a day away, and −8.1 (p 0.256) with onset markers. Against the rest of that window they are 8.5 lower (p 0.032), and 7.9 lower than the day before alone (p 0.060).
- **Tool loss vs a general activity dip cannot be separated.** In 2025, heavy users' untagged commits move −13.7 (p 0.65) vs tagged −10.0 (p 0.46), both imprecise.
- **Benchmark.** τ = 0.34 is a mean of hourly shares; by count it is 0.24, giving a no-replacement benchmark of 2.9% (p 0.036) instead of 4.2% (p 0.065); 0.702 with the extended-sample benchmark.
- **Timing before the posted start is unsettled.** The sum of hours −3..−1 is −11.3 in the exposure model (p 0.015) and −13.1 when incidents are capped at 1 hour. In an onset-dummy event study it is −3.2 (interval [−15.5, +9.1]). The incident texts state onset delays of a median 9 minutes; in round 5, re-timing to linked incidents shrinks the dip no more than random re-timing does, so the dip is unexplained.
- **About half of the drop is burst pushing.** With pushes capped at 10 per developer-hour, the drop is −5.2 (p 0.028, interval [−9.6, −0.7]; `results_review.md`). The share of heavy users who push falls −3.9 (p 0.061).
- **Catch-up within a day cannot be ruled out.** Hours +2..+24 sum to +25.1 [−0.3, +50.6] in the exposure model and +17.4 [−46.8, +81.6] in the onset model.
- **Some checks support the drop:**
  - window ending 30 Jun 2026: −12.8 (p 0.015);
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

## Published blog (nyxius.io/blog/ai-outages/): sentences now wrong, with replacement text (round 5)

The blog is in `~/ext/nyxius-labs/blog/ai-outages/index.html`. Status: these 13 replacements were applied in c70038e (merged to origin/main, PR #13); a final check then led to f8da402 (branch `blog-ai-outages-final`, local): re-timing "gives no evidence of late posting, though it cannot rule it out"; the day-before contrast (−7.9, p 0.060) added; 8.5 log points (about 8%), 2.9–4.2 log points (about 3–4%), hours +2..+4 windows with the inverted interval [−7.5, +10.3] for +1.5; "no detectable gradient"; softened intro; Kreitmeir follow-up called a separate study; GitHub change dated 7 October 2025. Each item below gives the old text, then the replacement as first applied.

1. **Lede.** Old: "developers who use it heavily made about 11% fewer pushes in incident hours than developers who use no AI tools, though checks after the test show this estimate is fragile and that the lost work may be made up later." New: "developers who use it heavily made fewer pushes than developers with no AI marker in their commits: 11.3 log points summed over the incident hour and the next, nearly all of it in the incident hour. Checks after the test show that pushes are about as low before incidents are posted, for reasons we cannot identify, and that the lost work may be made up later."
2. **Duration.** Old: "lose some or all access to Claude Code for about an hour without warning". New: "lose some or all access to Claude Code without warning, often for about an hour (median 1.4 hours, some much longer)".
3. **The plan.** Old: "we committed a written plan with a single test." New: "we committed a written plan with one primary test, a family of three group tests adjusted for multiple comparisons, and five further tests."
4. **Result.** Old: "The test confirmed the 2025 result. During incidents heavy users pushed 11.3 log points less than developers who use no AI tools". New: "The primary test passed. Summed over the incident hour and the next, heavy users pushed 11.3 log points less than developers with no AI marker in their commits". Also add: "The registered catch-up test, which adds the two following hours, gives −8.7 (p = 0.069)."
5. **Interval.** Old: "The 95% interval is about −18.5 to −4.2. Checks we ran afterwards weaken it: with a day on either side of each incident in the model the drop is −7 to −8 and not significant". New: "The 95% interval is about −18.7 to −3.8. Checks we ran afterwards qualify it: with a day on either side of each incident in the model the drop is −7.3 against hours more than a day away (p = 0.078), but the incident hours are 8.5 lower than the rest of that day (p = 0.03)".
6. **Pre-dip.** Old: "Where incident texts say when errors began, they were posted a median of 9 minutes later, so posting delays do not explain this dip; whether heavy users' activity is already lower before incidents for other reasons is unsettled." New: "Summed, those three hours are about as low as the incident hours (−11.3). Where incident texts say when errors began, they were posted a median of 9 minutes later. Moving incidents to the earliest related incident on the status page shrinks the dip, but no more than moving random incidents by the same amounts, so this check gives no evidence of late posting, though it cannot rule it out. Placebo incidents show no such dip but cannot rule one out. We cannot explain it."
7. **Placebos.** Old: "neither incidents limited to claude.ai nor outages of GitHub Copilot moved heavy users' pushes". New: "neither incidents limited to claude.ai nor outages of GitHub Copilot moved heavy users' pushes significantly, though both estimates are imprecise".
8. **Cost.** Delete: "In total the cost is small. An hour fully covered by an incident costs about 67 public Claude-tagged commits, and the incidents we studied cost about 2,727 over four months, or 0.17% of all tagged commits in the sample. The cost falls on the developers who rely on the tool most." We no longer put a total cost on outages: the count assumed no catch-up, which is not supported.
9. **Comparison group.** Replace "developers who use no AI tools" (several places) with "developers with no AI marker in their commits". Change the Figure 2 legend "Heavy users vs non-AI" to "Heavy users vs unmarked developers". Change "counted as non-AI developers" to "counted as developers with no AI marker".
10. **Benchmark.** Old: "their pushes would fall by about 3–4%". New: "their pushes would fall by about 3–4% over the same two hours".
11. **Limits.** Change "Claude Code retries failed requests" to "Claude Code may retry failed requests", and "most professional software is written in private repositories" to "much professional software is written in private repositories". Add: "Within heavy users, the drop does not grow with how much they use Claude Code, but the estimates are too imprecise to rule out that it does."
12. **Implications.** Old: "and the reliability of model providers has become part of the cost of producing software." New: "and a firm that sees its own repositories and tool logs could run the same design to learn whether that work comes back and whether the loss grows with use of the tool."
13. **Figure 2.** It shows hours −3..+4 from the earlier model. Suggest replacing it with the −24..+24 figure (`figures/fig_wide_paper.pdf`, data `output/review_event_wide.csv`) and the caption from the paper.

## Not audited / open
- Blog: applied as recorded above; pushing `blog-ai-outages-final` is left to the coordinator.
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
