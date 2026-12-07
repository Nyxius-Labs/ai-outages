# Rigor audit, round 3 checks (2026-12-07; not part of the plan)

## 1. Registered statistic with all treated incidents moved by k hours, |k| = 4..168

Registered estimate -11.29 (exact FE projection here, by SVD: -11.29); registered placebo band [-6.9, 8.3]. 330 shifts.

| Version | SD | Share outside band | Share with abs. >= registered | Rank p | Largest abs. |
|---|---|---|---|---|---|
| Plain | 4.4 | 9.7% | 4/330 | 0.015 | 12.9 |
| Real incidents' exposure -3..+4 controlled | 4.2 | 6.7% | 0/330 | 0.003 | 11.2 |

Shifts with |plain| >= registered: -23 h: 12.1 (controlled 10.6), -22 h: 12.9 (controlled 11.2), -21 h: 11.8 (controlled 9.9), -5 h: -11.8 (controlled -9.3)

## 2. Wide event windows (hours -24..+24 in the model), registered re-dating

1000 draws, seed 20261208. Hours 0..+1 summed.

| Model | Effect | Perm. p | Placebo 95% range | 95% CI (NW 24) |
|---|---|---|---|---|
| Exposure, hours -24..+24 | -7.3 | 0.089 | [-8.3, 8.9] | [-13.3, -1.2] |
| Onset dummies, hours -24..+24 | -8.1 | 0.266 | [-13.6, 15.7] | [-18.2, 2.1] |

## 3. Tagged share of heavy users' commits, Jun-Sep 2025

Mean of hourly shares: 0.340; count-weighted (all tagged / all commits): 0.236.
Benchmark tau x |pi| with |pi| = 12.4: 4.2 (hourly mean, as in the paper) and 2.9 (weighted).
Test of the 2026 estimate (-11.3) against minus the benchmark, registered draws: p = 0.065 and p = 0.036.

## 4. 2025 heavy users: commits per member against non-AI developers' commits per member (lags 0+1)

2916 hours, 27 incidents, 1000 draws.

| Outcome | Effect | Perm. p | Placebo 95% range | 95% CI (NW 24) |
|---|---|---|---|---|
| Tagged commits (log, +1/members) | -10.0 | 0.460 | [-30.7, 26.0] | [-32.7, 12.6] |
| Untagged commits | -13.7 | 0.649 | [-60.1, 64.7] | [-51.6, 24.2] |
| All commits | -14.5 | 0.568 | [-52.0, 50.6] | [-47.8, 18.8] |
