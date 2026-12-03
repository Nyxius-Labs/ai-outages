# Pre-analysis plan: confirmation sample (frozen cohorts, Oct 2025 – Aug 2026)

Written and committed **2026-12-03, before any outcome data from the confirmation window was analyzed**
(the data download was still running). The commit timestamp on GitHub is the record.

## Why a confirmation sample
In the original sample (Jun–Sep 2025; extended Feb–Sep 2025) incidents clearly reduce Claude-tagged commits, but the
effect on developers' *total* output is only suggestive: heavy Claude users' pushes fall about 8.5% relative to
non-AI developers (permutation p ≈ 0.10–0.12). Heavy users were the group chosen to test before estimation, but
three groups were examined. This plan fixes one primary test on new, untouched data.

## Data
- GH Archive hourly PushEvents. GitHub removed commit messages from push payloads at 2025-10-08 17:00 UTC (the
  last hour with commit messages in GH Archive is 2025-10-08 16:00). Pushes remain observable.
- GH Archive coverage: an archive outage from 2025-10-08 17:00 to about 2025-10-14, and a collapse in coverage
  from early August 2026. Both are handled by the existing data-quality rule: drop hours with fewer pushes than
  half the trailing-week (168-hour, centered) median.
- Incidents: status.claude.com (fetched 2026-12-03). Same parsing rules as the main paper (≤48 h; code scope =
  components include "Claude API" or "Claude Code").

## Cohorts (frozen, classified before the outcome window)
Classification window: the 28 days ending at the last hour with commit messages
(2025-09-10 17:00 – 2025-10-08 16:59 UTC). Accounts ending in `[bot]` are excluded.
- **Heavy Claude users:** ≥ 40 Claude-tagged commits in the window (an average of ≥ 10 a week, the same
  intensity as the original heavy definition).
- **Light Claude users:** 1–39 Claude-tagged commits.
- **Other-AI users:** ≥ 1 other-AI-marked commit (Copilot, Codex, Cursor, Gemini, Devin, Aider) and no Claude tag.
- **Controls:** ≥ 1 push in the window and no AI marker.
Membership never changes afterwards. Members who stop pushing stay in the denominator (zeros count).

## Outcome window
2025-10-15 00:00 UTC to 2026-08-15 23:00 UTC, minus hours dropped by the data-quality rule.

## Primary test (one test)
- Outcome: `gap_heavy_h = log(pushes per member, heavy) − log(pushes per member, controls)`, hour h.
- Treatment: share of hour h covered by a major or critical Claude incident whose components include the API or
  Claude Code (pooled, max over overlapping incidents).
- Regression: outcome on treatment at lags 0 and 1, with date fixed effects and hour-of-week fixed effects.
  Effect = sum of the lag-0 and lag-1 coefficients.
- Inference: permutation. Re-date every treated incident to the same weekday and hour in a randomly chosen other
  week of the outcome window (drop re-dated incidents falling outside it); 1,000 draws; two-sided p = share of
  |placebo| ≥ |actual|.
- Hypothesis: effect < 0. Confirmation = two-sided permutation p < 0.05 with a negative estimate.

## Secondary and placebo (reported, Holm-adjusted across the three group tests)
1. All Claude users (heavy + light): same specification.
2. Light Claude users.
3. Placebo group: other-AI users (expected ≈ 0).
Also reported, without adjustment: lags 0–3 summed (catch-up); critical-only and major-only; claude.ai-only
incidents as placebo treatment (expected ≈ 0); GitHub Copilot incidents as cross-placebo; WLS weighting by
group size is unnecessary because group sizes are fixed.

## What would change the plan
Nothing about the primary test. If an incident is caused by a third-party outage that hits many services (as on
12 June 2025), it is excluded only if the provider's own incident text names the third party; any such exclusion
is listed in the results.
