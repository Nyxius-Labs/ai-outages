# Confirmation sample: pre-specified test (docs/confirmation_plan.md)

Outcome window 2025-10-15 to 2026-08-15: 7288 hours used (32 under-recorded hours dropped). Frozen cohorts: claude_heavy 2,699, claude_light 33,173, other_ai 21,730, control 3,520,222.
Treatment: 88 major/critical incidents touching the API or Claude Code (261 exposed hours). No third-party exclusions.
Effect = lag 0 + lag 1, log points ×100; date + hour-of-week FE; 1,000 permutation re-datings.

## Primary test

| Outcome | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| Heavy Claude users' pushes vs controls | -11.3% | [-6.9, +8.3] | 0.009 |

**Verdict: CONFIRMED** (rule: negative estimate and two-sided p < 0.05).

## Secondary and placebo group (Holm-adjusted across these three)

| Outcome | Effect | Placebo 95% range | Permutation p | Holm p |
|---|---|---|---|---|
| All Claude users' pushes vs controls | -3.7% | [-3.5, +3.7] | 0.047 | 0.141 |
| Light Claude users' pushes vs controls | -1.5% | [-3.2, +3.6] | 0.399 | 0.399 |
| Other-AI users' pushes vs controls (placebo) | +3.1% | [-4.0, +4.3] | 0.120 | 0.240 |

## Additional (heavy users' gap; not adjusted)

| Specification | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| Lags 0-3 summed (catch-up) | -8.7% | [-8.8, +9.7] | 0.069 |
| Lag 0 only | -11.4% | [-6.9, +6.9] | 0.005 |
| Critical only | -4.8% | [-24.8, +22.1] | 0.608 |
| Major only | -12.1% | [-7.7, +8.1] | 0.007 |
| Placebo treatment: major/critical claude.ai-only incidents | +3.1% | [-11.4, +10.8] | 0.581 |
| Cross-placebo: GitHub Copilot incidents | -1.8% | [-8.1, +11.1] | 0.668 |
| Drop 114 hours with GitHub incidents (added after plan) | -11.1% | [-7.6, +8.4] | 0.005 |
| Leads -2,-1 jointly zero (Σb² ×10⁴) | stat 59.5 | 95th pct 71.4 | 0.086 |

## Post-hoc (added after seeing the primary result; not part of the plan)

The event-time profile shows negative (individually insignificant) coefficients in the 1-3 hours before the posted incident start, consistent with status pages posting incidents after errors begin.

| Specification | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| Lags 0+1, with leads -3..-1 and lags 2..4 in the model | -8.0% | [-7.2, +8.4] | 0.042 |
| Total, hours -3..+4 summed | -17.8% | [-12.8, +14.7] | 0.015 |
| Hours +2..+4 summed (catch-up) | +1.5% | [-8.9, +9.3] | 0.726 |
