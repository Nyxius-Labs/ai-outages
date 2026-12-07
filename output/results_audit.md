# Rigor-audit checks of the confirmation result (added 2026-12-07; not part of the plan)

Heavy users' gap, 7288 hours, 88 incidents. Effects in log points x100. Permutation: registered re-dating scheme, 1000 draws, seed 20261207.

## 1. Registered effect (lags 0+1) with confidence intervals

| Method | Effect | SE | 95% CI |
|---|---|---|---|
| Permutation (this seed) | -11.3 | p = 0.002 | inverted test: [-18.5, -4.2] |
| Newey-West, 24 lags | -11.3 | 4.0 | [-19.1, -3.5] |
| Newey-West, 168 lags | -11.3 | 3.5 | [-18.1, -4.5] |
| Clustered by ISO week (Mon-Sun) | -11.3 | 3.3 | [-17.9, -4.7] |
| Clustered by 7-day blocks from the window start (Wed-Tue) | -11.3 | 5.5 | [-22.1, -0.5] |

Week-clustered SEs depend on where the weeks start (44 clusters); the Newey-West and permutation intervals do not.
In percent: exp(-0.113) - 1 = -10.7%. The inverted permutation interval assumes a constant additive effect placed in the incident hour.

## 2. Before, during and after the posted start

| Model | Sum | Effect | Perm. p | 95% CI (NW 24) | 95% CI (week clusters) |
|---|---|---|---|---|---|
| Hours -3..+4 | hours -3..-1 | -11.3 | 0.015 | [-20.2, -2.5] | [-20.6, -2.1] |
| Hours -3..+4 | hours 0..+1 | -8.0 | 0.041 | [-14.1, -2.0] | [-13.5, -2.5] |
| Hours -3..+4 | hours +2..+4 | +1.5 | 0.724 | [-5.4, +8.5] | [-4.8, +7.9] |
| Hours -3..+4 | hours -3..+4 | -17.8 | 0.016 | [-33.4, -2.2] | [-28.6, -7.0] |
| Hours -3..+24 | hours 0..+1 | -6.8 | 0.090 | [-12.5, -1.0] | [-11.8, -1.8] |
| Hours -3..+24 | hours +2..+24 | +25.1 | 0.151 | [-0.3, +50.6] | [-8.6, +58.9] |
| Hours -3..+24 | hours 0..+24 | +18.4 | 0.281 | [-7.7, +44.4] | [-15.2, +51.9] |

### Exposure model, hours -3..+4, every incident capped at 1 hour

| Sum | Effect | Perm. p | 95% CI (NW 24) |
|---|---|---|---|
| hours -3..-1 | -13.1 | 0.134 | [-27.7, +1.5] |
| hours 0..+1 | -20.7 | 0.001 | [-31.4, -10.0] |

### Event-time dummies (hour of the posted start), hours -6..+24

Regressor k = 1 if a treated incident was posted in hour h-k; long incidents count once, at their start.

| Sum | Effect | Perm. p | 95% CI (NW 24) | 95% CI (week clusters) |
|---|---|---|---|---|
| hours -6..-1 | +5.6 | 0.681 | [-17.2, +28.3] | [-19.9, +31.0] |
| hours -3..-1 | -3.2 | 0.694 | [-15.5, +9.1] | [-17.3, +10.9] |
| hours 0..+1 | -13.2 | 0.036 | [-23.1, -3.3] | [-23.4, -3.0] |
| hours +2..+4 | -0.1 | 0.986 | [-16.3, +16.0] | [-20.8, +20.6] |
| hours +2..+24 | +17.4 | 0.722 | [-46.8, +81.6] | [-72.5, +107.2] |

## 3. Sensitivity of the registered statistic (lags 0+1)

| Variant | Incidents | Effect | Perm. p | 95% CI (NW 24) |
|---|---|---|---|---|
| Window ends 31 Jul 2026 | 86 | -10.9 | 0.010 | [-18.8, -3.1] |
| Window ends 30 Jun 2026 | 75 | -12.8 | 0.011 | [-21.5, -4.1] |
| Outcome: share of members who push (each account counts once) | 88 | -3.9 | 0.065 | [-6.3, -1.5] |
| Drop incidents longer than 6 hours | 84 | -9.0 | 0.026 | [-15.5, -2.5] |
| Incident length capped at 3 hours | 88 | -12.1 | 0.001 | [-19.3, -5.0] |
| Hour-of-week x month fixed effects | 88 | -8.0 | 0.047 | [-14.7, -1.3] |
| Oct 2025 - Feb 2026 | 24 | -13.9 | 0.088 | [-25.2, -2.5] |
| Mar - May 2026 | 45 | -12.7 | 0.028 | [-24.8, -0.6] |
| Jun - Aug 2026 | 19 | +1.1 | 0.867 | [-4.6, +6.9] |

Joint re-dating (all incidents moved by the same week offset, 43 offsets keeping at least half of them in the window): largest |placebo| = 8.0; p = (1 + #|placebo| >= |actual|)/(1 + 43) = 0.023.

## 4. 2025 Claude-tagged commits (Jun-Sep 2025), hours -3..+4 in the model

| Sum | Effect | Perm. p | 95% CI (NW 24) |
|---|---|---|---|
| hours -3..-1 | +2.8 | 0.660 | [-2.5, +8.1] |
| hours 0..+1 | -12.2 | 0.037 | [-18.8, -5.5] |
| hours +2..+4 | +2.4 | 0.714 | [-4.0, +8.9] |
