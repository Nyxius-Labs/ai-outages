# Pooled test with permutation inference

Treatment: Claude incidents (major or critical) touching the API or Claude Code; 66 exposed hours. Effect = coefficients at lag 0 + lag 1 (≈ % change, summed over the incident hour and the next). Permutation: incidents re-dated to the same weekday/hour in a random other week; 1000 draws.

| Outcome | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| log Claude-trailer commits (aggregate) | -12.7% | [-9.6, +11.2] | 0.020 |
| Claude share of listed commits (pp ×100) | -0.1% | [-0.1, +0.1] | 0.019 |
| log other-AI commits (placebo outcome) | -5.1% | [-13.7, +14.9] | 0.463 |
| Claude users: tagged commits per member (first stage, π) | -13.1% | [-11.3, +11.4] | 0.029 |
| Claude users' pushes vs non-AI devs (within-hour gap, ρ) | -5.8% | [-10.8, +10.1] | 0.239 |
| Heavy Claude users: tagged commits per member (first stage, π) | -12.4% | [-15.1, +15.0] | 0.097 |
| Heavy Claude users' pushes vs non-AI devs (within-hour gap, ρ) | -8.5% | [-10.7, +12.6] | 0.118 |
| Light Claude users: tagged commits per member (first stage, π) | -16.1% | [-13.2, +15.4] | 0.029 |
| Light Claude users' pushes vs non-AI devs (within-hour gap, ρ) | -3.6% | [-14.5, +14.0] | 0.590 |
| Other-AI users' pushes vs non-AI devs (placebo group) | +2.8% | [-10.0, +11.2] | 0.539 |
| WLS: log Claude-trailer commits (aggregate) | -12.7% | [-9.5, +10.5] | 0.020 |
| WLS: Claude users: tagged commits per member (π) | -12.8% | [-11.1, +13.1] | 0.053 |
| WLS: Claude users' pushes vs non-AI devs (ρ) | -5.6% | [-11.9, +9.6] | 0.213 |
| WLS: Heavy Claude users: tagged commits per member (π) | -12.4% | [-14.7, +14.0] | 0.075 |
| WLS: Heavy Claude users' pushes vs non-AI devs (ρ) | -6.9% | [-9.8, +12.6] | 0.169 |
| Robustness: log Claude-trailer commits, incl. 12 Jun 2025 GCP outage | -19.8% | [-9.2, +11.0] | 0.001 |
| Robustness: Claude users' gap, incl. 12 Jun 2025 GCP outage | -11.9% | [-9.7, +9.7] | 0.019 |

Elasticity of pushes to tagged commits (ρ/π). With no substitution it equals τ, the tagged share of the group's commits; (ρ/π)/τ is the share of lost AI-assisted work not replaced by other work in the same hours (point estimates):

- Claude users: ρ = -5.8, π = -13.1, elasticity ρ/π = 0.44; tagged share of their commits τ = 0.16; unreplaced share (ρ/π)/τ = 2.84
- Heavy Claude users: ρ = -8.5, π = -12.4, elasticity ρ/π = 0.68; tagged share of their commits τ = 0.34; unreplaced share (ρ/π)/τ = 2.01
- Light Claude users: ρ = -3.6, π = -16.1, elasticity ρ/π = 0.22; tagged share of their commits τ = 0.09; unreplaced share (ρ/π)/τ = 2.54