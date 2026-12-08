# Dependence ratio (2026-12-08; added for the reframed paper; not part of the registered plan)

Seed 20261209, 1000 re-datings for the 2025 terms; the 2025-26 term uses the saved registered draws.

- pi (2025 heavy users' tagged commits per member, hours 0+1): -12.43 log points; this run's permutation p = 0.087; placebo SD 7.36
- rho 2025 (heavy users' push gap, hours 0+1): -8.50; p = 0.126; placebo SD 5.67; corr(rho*, pi*) = 0.50
- b 2025-26 (registered estimate): -11.29; placebo SD 3.81
- tau by count 0.2356; mean of hourly shares 0.3397

| Version | Benchmark tau*pi | Ratio R | Delta-method 95% | Fieller 95% | Permutation inversion 95% | p(R=1) |
|---|---|---|---|---|---|---|
| Main: 2025-26 loss, tau by count | -2.93 | 3.86 | [-1.3, 9.0] | two rays (unbounded) | [-20.0, -17.6] U [1.0, 60.0] (reaches the top of the grid, 60: unbounded above) (reaches the bottom of the grid, -20) | 0.052 |
| Main: 2025-26 loss, tau mean of hourly shares | -4.22 | 2.67 | [-0.9, 6.2] | two rays (unbounded) | [-20.0, -12.2] U [0.7, 60.0] (reaches the top of the grid, 60: unbounded above) (reaches the bottom of the grid, -20) | 0.116 |
| 2025 only: 2025 loss, tau by count | -2.93 | 2.90 | [-0.7, 6.5] | two rays (unbounded) | [-20.0, 60.0] (reaches the top of the grid, 60: unbounded above) (reaches the bottom of the grid, -20) | 0.255 |
| 2025 only: 2025 loss, tau mean of hourly shares | -4.22 | 2.01 | [-0.5, 4.5] | two rays (unbounded) | [-20.0, 60.0] (reaches the top of the grid, 60: unbounded above) (reaches the bottom of the grid, -20) | 0.363 |

Draw sensitivity, main version by count, p(R=1) with 2025 re-datings from other seeds: seed 11: 0.053, seed 22: 0.047, seed 33: 0.043

R = 1 is the replacement benchmark (only the AI's share is lost). p(R=1) tests b - tau*pi = 0 against the placebo draws of the same combination. Inversion grid: R0 from -20 to 60 in steps of 0.01.

