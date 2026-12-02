# AI-outage pilot: results

Data: GH Archive PushEvents (bots excluded). Claude users are classified on the week −7 hours only; outcomes compare the outage day (week 0) with the same hours a week later (week +7).

## 1. First stage: Claude-trailer commits pushed per hour

| Event | Phase | Outage day | Avg of week −7/+7 | Ratio | Other-AI commits ratio (placebo) |
|---|---|---|---|---|---|
| e2 (2025-07-01) | pre | 1159 | 1375.0 | 0.84 | 0.95 |
| e2 (2025-07-01) | outage | 1921 | 2019.5 | 0.95 | 0.99 |
| e2 (2025-07-01) | post | 1361 | 1313.0 | 1.04 | 1.56 |
| e3 (2025-08-21) | pre | 1839 | 1911.5 | 0.96 | 1.20 |
| e3 (2025-08-21) | outage | 3494 | 3909.5 | 0.89 | 0.99 |
| e3 (2025-08-21) | post | 2119 | 2440.5 | 0.87 | 0.84 |

## 2. Developer-level DiD: pushes per developer-hour

| Event | Group | N devs | Phase | DiD vs controls (95% CI) | Users' week +7 level | DiD as % of level |
|---|---|---|---|---|---|---|
| e2 | Claude users | 1028 | outage | -0.011 [-0.045, +0.027] | 0.142 | -7% |
| e2 | Claude users | 1028 | post | +0.049 [+0.015, +0.086] | 0.128 | +38% |
| e2 | Other-AI users (placebo) | 450 | outage | -0.053 [-0.152, +0.031] | 0.494 | -11% |
| e2 | Other-AI users (placebo) | 450 | post | -0.060 [-0.146, +0.004] | 0.447 | -13% |
| e3 | Claude users | 2047 | outage | +0.015 [-0.005, +0.038] | 0.084 | +18% |
| e3 | Claude users | 2047 | post | +0.025 [-0.000, +0.050] | 0.102 | +25% |
| e3 | Other-AI users (placebo) | 927 | outage | +0.011 [-0.023, +0.047] | 0.409 | +3% |
| e3 | Other-AI users (placebo) | 927 | post | +0.047 [-0.003, +0.109] | 0.457 | +10% |

Controls: developers who pushed in the week −7 window with no AI trailer. Bootstrap 500 reps over developers.
