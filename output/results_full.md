# Full-panel outage design: results

Hours: 2925 (2025-06-01 to 2025-09-30). Incidents used: 135 ({'minor': 92, 'major': 28, 'none': 10, 'critical': 5}; touching API/Claude Code: 113).
Outcome: log(1 + Claude-trailer commits pushed per hour). Date FE + hour-of-week FE + log listed commits. Coefficient × 100 ≈ % change for an hour fully covered by an incident. Newey-West SE (24 lags).
L0 = same hour; L1..L3 = 1-3 hours after; Lm1, Lm2 = 1-2 hours before (leads; should be ~0).

## Claude-trailer commits

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 |
|---|---|---|---|---|---|---|
| critical_code (5 h exposed) | +6.4 (6.1) | **-19.8 (5.1)** | **-30.0 (11.6)** | **-13.3 (5.2)** | -8.0 (8.4) | -11.2 (9.4) |
| major_code (61 h exposed) | +6.0 (3.6) | -1.1 (3.5) | **-11.7 (4.6)** | +0.7 (4.3) | -0.1 (2.7) | +1.0 (2.5) |
| minor_code (208 h exposed) | -1.9 (2.0) | -2.4 (1.5) | -0.8 (1.5) | -1.2 (1.6) | +2.1 (1.9) | -2.1 (1.7) |
| critical_app (27 h exposed) | **-8.7 (2.8)** | +6.4 (8.2) | +1.1 (5.8) | +4.6 (6.2) | +5.7 (9.0) | -3.2 (5.5) |
| major_app (13 h exposed) | **+10.7 (2.9)** | **-11.4 (4.5)** | -4.3 (4.5) | +7.9 (5.4) | +1.8 (4.3) | +2.7 (3.0) |
| minor_app (62 h exposed) | -0.6 (4.0) | -0.0 (3.8) | +5.5 (3.2) | -2.7 (2.8) | -3.2 (2.9) | -0.7 (3.6) |
| copilot (27 h exposed) | -1.2 (4.1) | **-9.4 (3.4)** | **+7.5 (3.7)** | **+8.8 (4.0)** | -0.4 (4.8) | +10.7 (7.2) |

## Other-AI commits (placebo outcome)

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 |
|---|---|---|---|---|---|---|
| critical_code (5 h exposed) | **-35.0 (16.1)** | +7.6 (13.3) | **-42.7 (6.8)** | **+17.3 (8.1)** | +3.9 (10.2) | -2.7 (8.2) |
| major_code (61 h exposed) | -1.1 (3.6) | -0.5 (4.0) | -0.9 (4.1) | -2.7 (7.1) | -0.2 (4.4) | +0.7 (4.0) |
| minor_code (208 h exposed) | -2.2 (2.4) | +3.1 (2.7) | -5.3 (3.1) | **+8.5 (3.0)** | -0.9 (2.9) | -1.7 (2.3) |
| critical_app (27 h exposed) | **+13.4 (6.2)** | -0.2 (8.3) | -9.5 (6.2) | -13.7 (11.9) | **+32.9 (10.1)** | **-19.8 (8.9)** |
| major_app (13 h exposed) | +11.2 (6.1) | -12.5 (8.5) | **+16.9 (8.1)** | -5.0 (6.0) | **+13.3 (5.9)** | -4.7 (6.3) |
| minor_app (62 h exposed) | +1.1 (4.0) | -3.8 (5.8) | -7.8 (6.1) | +0.0 (4.0) | -4.0 (7.0) | +13.2 (6.9) |
| copilot (27 h exposed) | +5.7 (5.8) | -0.9 (7.2) | -8.5 (8.6) | -5.6 (6.1) | -9.3 (6.3) | **+11.5 (3.4)** |
