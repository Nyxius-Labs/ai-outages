# Robustness: log Claude-trailer commits

Sample 2025-06-01 to 2025-09-30; 27 pooled incidents; 500 permutation draws per row. Unless noted: effect = lag 0 + lag 1, treatment = major/critical incidents touching the API or Claude Code.

| Specification | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| Main (lags 0+1) | -12.7% | [-9.5, +10.5] | 0.014 |
| Lag 0 only | -13.2% | [-7.7, +10.0] | 0.012 |
| Lags 0-3 summed (incl. catch-up) | -11.7% | [-13.7, +14.3] | 0.100 |
| Leads -2,-1 summed, lags in model | +3.2% | [-11.4, +11.0] | 0.550 |
| Lags 0+1, with leads -2..-1 and lags 2..3 in model | -12.3% | [-10.0, +12.0] | 0.030 |
| Drop 25 Jul 2025 cluster (4 incidents) | -14.7% | [-10.9, +14.0] | 0.026 |
| Weekdays only | -12.5% | [-9.4, +10.4] | 0.022 |
| US working hours (13-23 UTC, Mon-Fri) | -8.2% | [-17.0, +20.2] | 0.306 |
| Other hours | -25.6% | [-13.3, +21.6] | 0.016 |
| Critical only | -40.1% | [-81.8, +63.6] | 0.116 |
| Major only | -10.5% | [-10.2, +11.4] | 0.054 |
| Minor (API/Claude Code) | -2.2% | [-5.1, +5.3] | 0.458 |
| Placebo: major/critical claude.ai-only incidents | +4.9% | [-26.4, +27.0] | 0.552 |
| Cross-placebo: GitHub Copilot incidents | +3.4% | [-24.3, +19.6] | 0.712 |
| Drop 31 hours with GitHub incidents (Git ops/API/webhooks) | -10.9% | [-9.5, +10.1] | 0.036 |

## Joint test of leads

| Test | Statistic (Σb², ×10⁴) | Placebo 95th pct | Permutation p |
|---|---|---|---|
| Leads -2 and -1 jointly zero | stat 56.4 | 95th pct 175.3 | 0.260 |

## Leave one incident out (lags 0+1, no permutation)

Range of estimates: -14.0 to -10.9.
Most negative when dropping: Elevated errors on Claude Sonnet 4 (2025-08-20); least negative when dropping: API requests stopping prematurely (2025-07-17).
