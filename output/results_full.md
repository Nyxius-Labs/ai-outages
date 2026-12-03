# Full-panel outage design: results

Hours: 2916 (2025-06-01 to 2025-09-30). Incidents used: 135 ({'minor': 92, 'major': 28, 'none': 10, 'critical': 5}; touching API/Claude Code: 113).
Outcome: log(1 + Claude-trailer commits pushed per hour). Date FE + hour-of-week FE + log listed commits. Coefficient × 100 ≈ % change for an hour fully covered by an incident. Newey-West SE (24 lags).
L0 = same hour; L1..L3 = 1-3 hours after; Lm1, Lm2 = 1-2 hours before (leads; should be ~0).

## Claude-trailer commits

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 |
|---|---|---|---|---|---|---|
| critical_code (5 h exposed) | +7.7 (5.9) | **-18.7 (4.9)** | **-29.8 (11.3)** | **-11.2 (5.1)** | -10.7 (8.2) | -9.4 (8.9) |
| major_code (61 h exposed) | +6.0 (3.6) | -1.1 (3.6) | **-11.8 (4.6)** | +0.8 (4.3) | -0.3 (2.7) | +1.2 (2.6) |
| minor_code (207 h exposed) | -2.0 (2.0) | -2.6 (1.5) | -0.3 (1.5) | -1.0 (1.6) | +2.1 (1.8) | -2.2 (1.7) |
| critical_app (27 h exposed) | **-8.6 (2.8)** | +4.9 (7.3) | +2.9 (5.7) | +4.5 (6.2) | +6.0 (9.0) | -3.4 (5.7) |
| major_app (13 h exposed) | **+10.7 (2.9)** | **-11.1 (4.2)** | -4.9 (4.0) | +8.3 (5.1) | +1.3 (4.2) | +2.8 (3.0) |
| minor_app (62 h exposed) | -1.1 (4.0) | +0.8 (3.9) | +5.3 (3.1) | -2.8 (2.9) | -2.8 (2.6) | -1.3 (3.4) |
| copilot (27 h exposed) | -2.1 (3.7) | **-9.0 (3.2)** | +7.0 (3.6) | **+8.9 (4.0)** | -0.2 (4.8) | +10.6 (7.1) |

## Other-AI commits (placebo outcome)

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 |
|---|---|---|---|---|---|---|
| critical_code (5 h exposed) | **-33.4 (15.9)** | +10.4 (13.6) | **-41.2 (7.0)** | **+21.4 (7.7)** | +2.1 (9.2) | +0.9 (8.0) |
| major_code (61 h exposed) | -1.2 (3.5) | -0.8 (3.9) | -1.0 (4.0) | -2.6 (7.1) | +0.3 (4.3) | +0.7 (3.8) |
| minor_code (207 h exposed) | -2.3 (2.3) | +2.4 (2.8) | -4.1 (3.2) | **+7.3 (3.1)** | +0.1 (2.9) | -2.1 (2.3) |
| critical_app (27 h exposed) | +12.7 (7.0) | -1.5 (8.0) | -8.0 (6.5) | -14.0 (12.1) | **+32.6 (9.9)** | **-19.7 (9.2)** |
| major_app (13 h exposed) | +11.4 (5.9) | -12.9 (8.8) | +16.7 (8.8) | -5.5 (6.0) | **+12.2 (5.7)** | -4.6 (6.2) |
| minor_app (62 h exposed) | +0.8 (4.0) | -2.5 (5.9) | -8.7 (6.3) | -0.1 (4.1) | -3.9 (7.1) | +12.6 (6.9) |
| copilot (27 h exposed) | +4.3 (5.1) | -0.5 (7.0) | -10.0 (8.8) | -5.5 (6.2) | -9.9 (6.2) | **+11.2 (3.4)** |
