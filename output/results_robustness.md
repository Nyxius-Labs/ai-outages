# Robustness: log Claude-trailer commits

Sample 2025-06-01 to 2025-09-30; 27 pooled incidents; 500 permutation draws per row. Unless noted: effect = lag 0 + lag 1, treatment = major/critical incidents touching the API or Claude Code.

| Specification | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| Main (lags 0+1) | -12.7% | [-9.6, +10.4] | 0.016 |
| Lag 0 only | -13.2% | [-7.7, +10.0] | 0.012 |
| Lags 0-3 summed (incl. catch-up) | -11.7% | [-17.2, +14.7] | 0.122 |
| Leads -2,-1 summed, lags in model | +3.2% | [-11.7, +11.1] | 0.576 |
| Lags 0+1, with leads -2..-1 and lags 2..3 in model | -12.4% | [-9.8, +12.7] | 0.038 |
| Drop 25 Jul 2025 cluster (4 incidents) | -14.8% | [-11.7, +13.7] | 0.024 |
| Weekdays only | -12.6% | [-9.2, +10.0] | 0.020 |
| US working hours (13-23 UTC, Mon-Fri) | -7.7% | [-17.5, +17.4] | 0.326 |
| Other hours | -25.6% | [-13.3, +21.6] | 0.016 |
| Critical only | -41.5% | [-69.8, +62.4] | 0.106 |
| Major only | -10.4% | [-10.1, +11.3] | 0.052 |
| Minor (API/Claude Code) | -2.6% | [-5.3, +5.4] | 0.376 |
| Placebo: major/critical claude.ai-only incidents | +5.2% | [-32.7, +27.2] | 0.548 |
| Cross-placebo: GitHub Copilot incidents | +3.4% | [-24.4, +21.8] | 0.726 |

## Joint test of leads

| Test | Statistic (Σb², ×10⁴) | Placebo 95th pct | Permutation p |
|---|---|---|---|
| Leads -2 and -1 jointly zero | stat 56.5 | 95th pct 152.5 | 0.306 |

## Leave one incident out (lags 0+1, no permutation)

Range of estimates: -14.1 to -11.0.
Most negative when dropping: Elevated errors on Claude Sonnet 4 (2025-08-21); least negative when dropping: API requests stopping prematurely (2025-07-17).
