# Robustness: log Claude-trailer commits

Sample 2025-02-24 to 2025-09-30; 63 pooled incidents; 500 permutation draws per row. Unless noted: effect = lag 0 + lag 1, treatment = major/critical incidents touching the API or Claude Code.

| Specification | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| Main (lags 0+1) | -12.8% | [-17.5, +15.6] | 0.118 |
| Lag 0 only | -13.2% | [-12.9, +14.7] | 0.056 |
| Lags 0-3 summed (incl. catch-up) | -13.0% | [-20.5, +20.9] | 0.226 |
| Leads -2,-1 summed, lags in model | -7.5% | [-18.7, +19.4] | 0.424 |
| Lags 0+1, with leads -2..-1 and lags 2..3 in model | -10.7% | [-18.3, +16.7] | 0.226 |
| Drop 25 Jul 2025 cluster (4 incidents) | -14.2% | [-15.6, +17.7] | 0.096 |
| Weekdays only | -13.8% | [-17.6, +17.0] | 0.112 |
| US working hours (13-23 UTC, Mon-Fri) | -23.2% | [-28.9, +26.9] | 0.084 |
| Other hours | -1.1% | [-23.0, +21.1] | 0.904 |
| Critical only | -27.9% | [-32.0, +35.3] | 0.096 |
| Major only | -5.7% | [-19.1, +21.9] | 0.538 |
| Minor (API/Claude Code) | -0.5% | [-12.4, +12.8] | 0.934 |
| Placebo: major/critical claude.ai-only incidents | -4.7% | [-31.1, +29.2] | 0.680 |
| Cross-placebo: GitHub Copilot incidents | -7.9% | [-21.9, +22.7] | 0.466 |
| Drop 46 hours with GitHub incidents (Git ops/API/webhooks) | -12.4% | [-16.1, +17.0] | 0.128 |

## Joint test of leads

| Test | Statistic (Σb², ×10⁴) | Placebo 95th pct | Permutation p |
|---|---|---|---|
| Leads -2 and -1 jointly zero | stat 39.8 | 95th pct 443.0 | 0.704 |

## Leave one incident out (lags 0+1, no permutation)

Range of estimates: -15.0 to -7.1.
Most negative when dropping: Elevated errors on Claude 3.7 Sonnet (2025-04-29); least negative when dropping: Elevated errors on on requests (2025-03-04).
