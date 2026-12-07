# Outside-review checks (2026-12-07; section 1 is the registered plan, everything else is post hoc)

Effects: sums of coefficients, log points x100. Permutation: registered re-dating, 1000 draws, seeds 20261209+k. Intervals: inverted permutation test (constant additive effect in the first summed hour).

## 1. Every registered test (docs/confirmation_plan.md)

Registered p and effect: output/results_confirmation.md (confirm.py, registered draws). This run: own seeds.
WLS by group size: the plan says it is unnecessary because group sizes are fixed; not run.

| Test | Incidents | Effect | Registered p | Holm p | p (this run) | Inverted 95% CI |
|---|---|---|---|---|---|---|
| Primary: heavy Claude users | 88 | -11.3 | 0.009 |  | 0.008 | [-18.7, -3.7] |
| All Claude users (Holm family) | 88 | -3.7 | 0.047 | 0.141 | 0.036 | [-7.2, -0.2] |
| Light Claude users (Holm family) | 88 | -1.5 | 0.399 | 0.399 | 0.393 | [-5.1, +2.2] |
| Other-AI users, placebo group (Holm family) | 88 | +3.1 | 0.120 | 0.240 | 0.144 | [-1.3, +7.4] |
| Catch-up: hours 0..+3 summed | 88 | -8.7 | 0.069 |  | 0.068 | [-17.8, +0.6] |
| Critical incidents only | 13 | -4.8 | 0.608 |  | 0.586 | [-26.9, +16.9] |
| Major incidents only | 75 | -12.1 | 0.007 |  | 0.007 | [-19.9, -4.2] |
| Placebo treatment: claude.ai-only incidents | 35 | +3.1 | 0.581 |  | 0.585 | [-9.0, +15.3] |
| Cross-placebo: GitHub Copilot incidents | 87 | -1.8 | 0.668 |  | 0.643 | [-11.2, +7.6] |

## 2. Hours before the posted start (exposure model, hours -3..+4)

Re-timing: 24 of 88 incidents start earlier when moved to the earliest linked incident (any impact or component, open at or ended at most 1 h before, begun at most 6 h before the posted start) or to the onset stated in the text (10 incidents); median move 1.2 h. Overlap-only rule: 10.
Releases: 16 treated incidents overlap the 48 h on either side of a model launch day; 16 with the Fable 5 suspension and restoration days added (data/releases/anthropic_releases.csv).
AWS us-east-1, 20 Oct 2025 06:48-21:20 UTC: 0 treated incidents overlap it; the date is dropped below.
claude.ai-only placebo: 35 incidents, of which 6 list no component and name errors across models: 2026-05-29, 2026-06-05, 2026-06-11, 2026-07-16, 2026-07-29, 2026-08-04.

| Incident set | Incidents | Hours -3..-1 | p | 95% CI | Hours 0..+1 | p | 95% CI | Registered model 0..+1 | p | 95% CI |
|---|---|---|---|---|---|---|---|---|---|---|
| Posted start (as registered) | 88 | -11.3 | 0.029 | [-21.1, -1.9] | -8.0 | 0.056 | [-16.0, +0.1] | -11.3 | 0.005 | [-18.6, -4.0] |
| Re-timed to earliest linked incident or stated onset | 88 | -8.8 | 0.036 | [-16.9, -0.8] | -7.7 | 0.036 | [-14.7, -0.7] | -9.9 | 0.010 | [-16.6, -3.3] |
| Re-timed, overlapping incidents only | 88 | -10.6 | 0.016 | [-19.0, -2.4] | -7.9 | 0.025 | [-14.9, -0.9] | -10.4 | 0.005 | [-16.9, -3.7] |
| Drop incidents within 48 h of a model launch | 72 | -11.7 | 0.016 | [-20.7, -2.5] | -7.7 | 0.072 | [-16.4, +0.7] | -11.4 | 0.003 | [-19.1, -3.5] |
| ... or of the Fable 5 suspension/restoration | 72 | -11.7 | 0.021 | [-21.3, -1.9] | -7.7 | 0.072 | [-16.1, +0.4] | -11.4 | 0.009 | [-19.3, -3.5] |
| Drop 20 Oct 2025 (AWS us-east-1 outage) | 88 | -11.3 | 0.018 | [-20.7, -2.2] | -8.0 | 0.035 | [-15.4, -0.6] | -11.3 | 0.010 | [-19.0, -3.7] |
| Placebo: claude.ai-only incidents | 35 | +0.1 | 0.981 | [-13.2, +13.4] | +2.8 | 0.642 | [-9.7, +16.0] | +3.1 | 0.553 | [-8.7, +14.7] |
| Placebo: claude.ai-only, without the six model-wide incidents | 29 | -0.2 | 0.968 | [-14.7, +14.1] | +4.0 | 0.585 | [-10.4, +18.6] | +3.4 | 0.559 | [-9.7, +16.7] |
| Placebo: GitHub Copilot incidents | 87 | -3.2 | 0.480 | [-12.8, +6.1] | -0.5 | 0.914 | [-8.5, +7.7] | -1.8 | 0.672 | [-10.9, +7.1] |

## 3. Registered model with hours -24..+24 (main figure; output/review_event_wide.csv)

| Sum | Effect | p | 95% CI |
|---|---|---|---|
| hours -24..-1 | +7.6 | 0.650 | [-47.9, +50.7] |
| hours -3..-1 | -4.9 | 0.325 | [-14.8, +4.9] |
| hours 0..+1 | -7.3 | 0.078 | [-15.3, +0.7] |
| hours +2..+24 | +19.9 | 0.291 | [-20.4, +68.1] |

Coefficients outside their own placebo 2.5-97.5 range: 1 of 49 (expected about 2.5); hours [-5]. Hour 0: -6.1, hour +1: -1.2.
Largest |coefficient| before the start: 9.1. If each of hours 0 and +1 could be biased by as much as that (a crude relative-magnitudes bound with M = 1, in the spirit of Rambachan and Roth 2023), the 0..+1 sum could be biased by up to 18.2.

## 4. Post-hoc rows with inverted permutation intervals

| Row | Effect | p | 95% CI |
|---|---|---|---|
| Pushes capped at 10 per developer-hour | -5.2 | 0.028 | [-9.6, -0.7] |
| Share of heavy users who push at all | -3.9 | 0.061 | [-7.9, +0.2] |
| Hours -24..+24, one marker per incident: 0..+1 | -8.1 | 0.256 | [-22.5, +6.1] |
| Window ends 30 June 2026 | -12.8 | 0.015 | [-21.1, -4.8] |
| June to August 2026 only | +1.1 | 0.856 | [-12.5, +14.2] |
| Hours +2..+24 (exposure model, hours -3..+24) | +25.1 | 0.148 | [-11.8, +71.1] |
| 2025: heavy users' untagged commits, 0..+1 | -13.7 | 0.659 | [-80.6, +50.1] |
| 2025: heavy users' tagged commits, 0..+1 | -10.0 | 0.470 | [-41.4, +20.5] |

## 5. Who drops (registered specification, hours 0..+1; accounts from data/derived/actor_*.csv)

Account-level panel reproduces the heavy cohort's pushes per member (max abs. difference 0.00e+00).
Intensity tiers of heavy users by tagged commits in the classification window: <= 54, 55-86, > 86.
Flagged as possibly automated (190 of 2699): pushed in >= 30% of the 672 classification hours, or >= 10% of pushes in the account's quietest six consecutive UTC hours, or >= 50 pushes in one hour.
Own working hours: UTC hours of day holding >= 1/24 of the account's classification pushes (mean 9.6 hours a day; 56% of outcome-window pushes fall in them).

| Outcome | Accounts | Hours dropped (no pushes) | Effect | p | 95% CI |
|---|---|---|---|---|---|
| Heavy minus light users (direct test) |  | 0 | -9.8 | 0.013 | [-16.9, -2.5] |
| Light users (1-39 tagged commits) | 33,173 | 0 | -1.5 | 0.376 | [-5.2, +2.1] |
| Heavy, lowest third (40-54 tagged) | 904 | 2 | -10.8 | 0.052 | [-21.8, -0.1] |
| Heavy, middle third (55-86 tagged) | 900 | 0 | -8.4 | 0.125 | [-19.0, +2.7] |
| Heavy, top third (> 86 tagged) | 895 | 0 | -6.7 | 0.125 | [-15.4, +1.8] |
| Top third minus lowest third |  | 2 | +4.0 | 0.536 | [-8.6, +16.9] |
| Heavy, pushes in own working hours | 2699 | 0 | -12.2 | 0.018 | [-22.1, -2.6] |
| Heavy, pushes outside own working hours | 2699 | 0 | -5.7 | 0.290 | [-16.2, +5.0] |
| Own hours minus other hours |  | 0 | -6.6 | 0.379 | [-23.8, +10.9] |
| Heavy, without flagged accounts | 2509 | 0 | -14.9 | 0.002 | [-22.9, -6.8] |
| Flagged accounts only | 190 | 1 | +2.2 | 0.690 | [-8.6, +12.8] |

Cohort drift: share of each cohort with at least one push in the month

        heavy light
month              
2025-10   77%   54%
2025-11   75%   58%
2025-12   68%   54%
2026-01   65%   53%
2026-02   64%   52%
2026-03   63%   53%
2026-04   58%   50%
2026-05   56%   47%
2026-06   54%   45%
2026-07   50%   40%
2026-08   38%   26%

## 6. Bookkeeping

Registered model: hour 0 -11.49, hour +1 +0.19, sum -11.29 log points. exp(sum)-1 = -10.7% (one hour's pushes lost in total); spread evenly over two hours exp(sum/2)-1 = -5.5% per hour; hour 0 alone -10.9%.
The two +3.1 estimates are different numbers: other-AI users +3.129, claude.ai-only incidents +3.098; their placebo ranges and p-values also differ (results_confirmation.md).
The 330 hour shifts in audit_round3.py are every shift k with 4 <= |k| <= 168 hours: 165 earlier + 165 later.

