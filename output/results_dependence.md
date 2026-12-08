# Dependence ratio (2026-12-08; added for the reframed paper; not part of the registered plan)

Seed 20261209, 1000 re-datings for each 2025 term; the 2025-26 term uses the saved registered draws.

## Inputs (log points x100; p from this run's re-datings)

- b, registered 2025-26 push drop: -11.29; placebo SD 3.81; hour-shift SD 4.4
- pi Jun-Sep 2025: -12.43; p = 0.087; SD 7.36
- pi Jun-Sep differenced against unmarked developers' commits: -10.04; p = 0.454; SD 16.00
- pi Feb-Sep 2025: -30.19; p = 0.020; SD 12.34
- pi Feb-Sep 2025, weighted by group size: -14.77; p = 0.018; SD 6.13
- rho Jun-Sep 2025 (push gap): -8.50; p = 0.126; SD 5.67; corr with pi* 0.50
- tau Jun-Sep: by count 0.2356, mean of hourly shares 0.3397; Feb-Sep: 0.2300, 0.3308
- tau registered cohort (10 Sep - 8 Oct 2025): by count 0.1801; mean of per-user shares 0.5916 (the per-user mean does not match the outcome, log mean pushes per member, which weights developers by pushes); per-user shares weighted by pushes 0.4513

## Ratios

| Version | Benchmark tau*pi | R | Delta 95% | Fieller 95% | Permutation-inversion 95% set | p(R=1) |
|---|---|---|---|---|---|---|
| Registered drop; pi Jun-Sep; tau Jun-Sep by count (main) | -2.93 | 3.86 | [-1.3, 9.0] | (-inf, -23.30] U [1.04, inf) | [-inf, -19.25] U [1.01, inf] | 0.049 |
| Registered drop; pi Jun-Sep; tau Jun-Sep mean of hourly shares | -4.22 | 2.67 | [-0.9, 6.2] | (-inf, -16.16] U [0.72, inf) | [-inf, -13.50] U [0.70, inf] | 0.115 |
| Registered drop; pi Jun-Sep; tau registered cohort by count | -2.24 | 5.04 | [-1.7, 11.8] | (-inf, -30.48] U [1.35, inf) | [1.32, inf] | 0.032 |
| Registered drop; pi Jun-Sep; tau registered cohort, mean of per-user shares (mismatched) | -7.36 | 1.54 | [-0.5, 3.6] | (-inf, -9.28] U [0.41, inf) | [-inf, -7.75] U [0.41, inf] | 0.475 |
| Registered drop; pi Jun-Sep; tau registered cohort, per-user shares weighted by pushes | -5.61 | 2.01 | [-0.7, 4.7] | (-inf, -12.17] U [0.54, inf) | [-inf, -10.25] U [0.53, inf] | 0.246 |
| Registered drop; pi Jun-Sep differenced; tau Jun-Sep by count | -2.37 | 4.77 | [-10.5, 20.0] | (-inf, -1.87] U [0.78, inf) | [-inf, -1.92] U [0.76, inf] | 0.089 |
| Registered drop; pi Feb-Sep; tau Feb-Sep by count | -6.94 | 1.63 | [-0.1, 3.3] | [0.48, 8.59] | [0.47, 10.14] | 0.346 |
| Registered drop; pi Feb-Sep; tau Feb-Sep mean of hourly shares | -9.99 | 1.13 | [-0.0, 2.3] | [0.34, 5.97] | [0.33, 7.05] | 0.809 |
| Registered drop; pi Feb-Sep weighted; tau Feb-Sep by count | -3.40 | 3.32 | [-0.2, 6.8] | [0.98, 18.68] | [0.96, 19.00] | 0.055 |
| Jun-Sep 2025 push drop; pi Jun-Sep; tau Jun-Sep by count | -2.93 | 2.90 | [-0.7, 6.5] | (-inf, -15.66] U [-1.10, inf) | [-inf, inf] | 0.255 |
| Jun-Sep 2025 push drop; pi Jun-Sep; tau Jun-Sep mean of hourly shares | -4.22 | 2.01 | [-0.5, 4.5] | (-inf, -10.86] U [-0.76, inf) | [-inf, inf] | 0.363 |

Permutation sets list every kept segment of the grid (-20 to 60; step 0.01 between -3 and 15, 0.25 outside); 'inf' means the set reaches the top of the grid. As for any ratio whose denominator could be zero, unbounded sets wrap around through large negative values. p(R=1) tests b - tau*pi = 0 against the placebo draws of the same combination (all pairs when the two terms come from different periods).

## Variance check (Fieller, normal approximation)

- Main: numerator SD = hour-shift SD 4.4: (-inf, -23.04] U [0.78, inf); numerator SD = week-clustered SE 5.51: (-inf, -22.43] U [0.16, inf)
- MainM: numerator SD = hour-shift SD 4.4: (-inf, -15.98] U [0.54, inf); numerator SD = week-clustered SE 5.51: (-inf, -15.56] U [0.11, inf)

## Burst-free numerators (point ratios only)

- Cap (-5.2): R = 1.78 by count, 1.23 by hourly share
- Act (-3.9): R = 1.33 by count, 0.92 by hourly share

Draw sensitivity, main version, p(R=1) with Jun-Sep re-datings from other seeds (all pairs): seed 11: 0.049, seed 22: 0.049, seed 33: 0.050

