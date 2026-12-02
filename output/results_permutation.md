# Pooled test with permutation inference

Treatment: Claude incidents (major or critical) touching the API or Claude Code; 66 exposed hours. Effect = coefficients at lag 0 + lag 1 (≈ % change, summed over the incident hour and the next). Permutation: incidents re-dated to the same weekday/hour in a random other week; 1000 draws.

| Outcome | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| log Claude-trailer commits (aggregate) | -12.7% | [-9.6, +10.9] | 0.019 |
| Claude share of listed commits (pp ×100) | -0.1% | [-0.1, +0.1] | 0.026 |
| log other-AI commits (placebo outcome) | -5.4% | [-13.2, +15.1] | 0.437 |
| Claude users' pushes vs non-AI devs (within-hour gap) | -5.3% | [-9.9, +9.2] | 0.262 |
| Other-AI users' pushes vs non-AI devs (placebo group) | +2.7% | [-10.1, +11.3] | 0.591 |
| Robustness: log Claude-trailer commits, incl. 12 Jun 2025 GCP outage | -19.9% | [-9.1, +11.0] | 0.000 |
| Robustness: Claude users' gap, incl. 12 Jun 2025 GCP outage | -11.5% | [-9.2, +9.3] | 0.021 |