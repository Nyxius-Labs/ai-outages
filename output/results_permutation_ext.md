# Pooled test with permutation inference

Treatment: Claude incidents (major or critical) touching the API or Claude Code; 151 exposed hours. Effect = coefficients at lag 0 + lag 1 (≈ % change, summed over the incident hour and the next). Permutation: incidents re-dated to the same weekday/hour in a random other week; 1000 draws.

| Outcome | Effect | Placebo 95% range | Permutation p |
|---|---|---|---|
| log Claude-trailer commits (aggregate) | -12.8% | [-17.1, +16.0] | 0.118 |
| Claude share of listed commits (pp ×100) | -0.0% | [-0.0, +0.0] | 0.225 |
| log other-AI commits (placebo outcome) | -6.8% | [-12.4, +12.7] | 0.256 |
| Claude users: tagged commits per member (first stage, π) | -11.0% | [-18.8, +19.9] | 0.228 |
| Claude users' pushes vs non-AI devs (within-hour gap, ρ) | -2.2% | [-15.1, +13.4] | 0.753 |
| Heavy Claude users: tagged commits per member (first stage, π) | -30.2% | [-25.5, +27.8] | 0.022 |
| Heavy Claude users' pushes vs non-AI devs (within-hour gap, ρ) | -18.3% | [-21.0, +21.4] | 0.088 |
| Light Claude users: tagged commits per member (first stage, π) | +17.1% | [-20.7, +21.6] | 0.108 |
| Light Claude users' pushes vs non-AI devs (within-hour gap, ρ) | +1.9% | [-19.3, +19.3] | 0.822 |
| Other-AI users' pushes vs non-AI devs (placebo group) | -2.9% | [-11.0, +16.2] | 0.569 |
| WLS: log Claude-trailer commits (aggregate) | -12.7% | [-8.0, +8.7] | 0.005 |
| WLS: Claude users: tagged commits per member (π) | -12.9% | [-9.4, +9.7] | 0.017 |
| WLS: Claude users' pushes vs non-AI devs (ρ) | -4.9% | [-8.2, +7.0] | 0.214 |
| WLS: Heavy Claude users: tagged commits per member (π) | -14.8% | [-11.6, +12.1] | 0.018 |
| WLS: Heavy Claude users' pushes vs non-AI devs (ρ) | -8.5% | [-9.5, +10.7] | 0.097 |
| Robustness: log Claude-trailer commits, incl. 12 Jun 2025 GCP outage | -16.1% | [-15.4, +17.8] | 0.061 |
| Robustness: Claude users' gap, incl. 12 Jun 2025 GCP outage | -4.9% | [-14.9, +17.2] | 0.493 |

Elasticity of pushes to tagged commits (ρ/π). With no substitution it equals τ, the tagged share of the group's commits; (ρ/π)/τ is the share of lost AI-assisted work not replaced by other work in the same hours (point estimates):

- Claude users: ρ = -2.2, π = -11.0, elasticity ρ/π = 0.20; tagged share of their commits τ = 0.13; unreplaced share (ρ/π)/τ = 1.60
- Heavy Claude users: ρ = -18.3, π = -30.2, elasticity ρ/π = 0.61; tagged share of their commits τ = 0.33; unreplaced share (ρ/π)/τ = 1.83
- Light Claude users: ρ = +1.9, π = +17.1, elasticity ρ/π = 0.11; tagged share of their commits τ = 0.07; unreplaced share (ρ/π)/τ = 1.54