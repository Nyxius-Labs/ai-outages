# Full-panel outage design: results

Hours: 2916 (2025-06-01 to 2025-09-30). Incidents used: 135 ({'minor': 92, 'major': 28, 'none': 10, 'critical': 5}; touching API/Claude Code: 113).
Outcome: log(1 + Claude-trailer commits pushed per hour). Date FE + hour-of-week FE + log listed commits. Coefficient × 100 ≈ % change for an hour fully covered by an incident. Newey-West SE (24 lags).
L0 = same hour; L1..L3 = 1-3 hours after; Lm1, Lm2 = 1-2 hours before (leads; should be ~0).

## Claude-trailer commits

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 |
|---|---|---|---|---|---|---|
| critical_code (5 h exposed) | +7.7 (nan) | **-18.7 (5.5)** | -29.8 (nan) | -11.2 (nan) | -10.7 (nan) | -9.4 (nan) |
| major_code (61 h exposed) | +6.0 (nan) | -1.1 (nan) | -11.8 (nan) | +0.8 (nan) | -0.3 (nan) | +1.2 (nan) |
| minor_code (207 h exposed) | -2.0 (nan) | -2.6 (nan) | -0.3 (nan) | -1.0 (2.5) | +2.1 (1.8) | -2.2 (1.7) |
| critical_app (27 h exposed) | -8.6 (nan) | +4.9 (nan) | +2.9 (nan) | +4.5 (nan) | +6.0 (9.0) | -3.4 (5.5) |
| major_app (13 h exposed) | +10.7 (nan) | -11.1 (nan) | -4.9 (nan) | **+8.3 (4.1)** | +1.3 (nan) | +2.8 (2.0) |
| minor_app (62 h exposed) | -1.1 (nan) | +0.8 (2.2) | +5.3 (nan) | **-2.8 (0.7)** | -2.8 (nan) | -1.3 (nan) |
| copilot (27 h exposed) | -2.1 (nan) | -9.0 (nan) | +7.0 (nan) | +8.9 (nan) | -0.2 (4.5) | +10.6 (nan) |

## Other-AI commits (placebo outcome)

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 |
|---|---|---|---|---|---|---|
| critical_code (5 h exposed) | **-33.4 (13.3)** | +10.4 (nan) | -41.2 (27.2) | +21.4 (21.1) | +2.1 (nan) | +0.9 (29.9) |
| major_code (61 h exposed) | -1.2 (nan) | -0.8 (17.0) | -1.0 (nan) | -2.6 (9.1) | +0.3 (7.8) | +0.7 (nan) |
| minor_code (207 h exposed) | -2.3 (7.1) | +2.4 (6.9) | -4.1 (2.9) | +7.3 (8.9) | +0.1 (2.9) | -2.1 (nan) |
| critical_app (27 h exposed) | +12.7 (40.4) | -1.5 (15.4) | -8.0 (nan) | -14.0 (nan) | **+32.6 (9.9)** | **-19.7 (8.7)** |
| major_app (13 h exposed) | +11.4 (56.2) | -12.9 (nan) | +16.7 (12.0) | -5.5 (7.2) | +12.2 (nan) | -4.6 (6.7) |
| minor_app (62 h exposed) | +0.8 (nan) | -2.5 (1.7) | -8.7 (5.8) | -0.1 (4.1) | -3.9 (16.6) | +12.6 (20.9) |
| copilot (27 h exposed) | +4.3 (10.4) | -0.5 (18.7) | -10.0 (11.8) | -5.5 (nan) | -9.9 (5.7) | +11.2 (38.7) |
