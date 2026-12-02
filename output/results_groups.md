# Developer-group design: results

Hours: 2758. Mean classified members per hour: Claude users 10,428, other-AI users 6,504, controls 1,436,485.
Outcome: log pushes per member (group) minus log pushes per member (controls), same hour. Coefficient × 100 ≈ % change in the gap for an hour fully covered. Date + hour-of-week FE, HAC(24).

## Claude users vs controls

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 | Sum L0..L3 (SE) |
|---|---|---|---|---|---|---|---|
| critical_code (5 h) | +4.1 (1743.3) | -4.7 (797.1) | -4.5 (948.8) | +4.6 (nan) | +5.4 (nan) | +10.7 (319.9) | +16.3 (nan) |
| major_code (58 h) | -2.7 (359.0) | +0.7 (637.6) | -7.2 (535.7) | +1.4 (459.4) | +2.7 (271.5) | -3.0 (357.0) | -6.1 (590.3) |
| minor_code (207 h) | -1.2 (330.8) | -0.4 (553.6) | +0.7 (1499.1) | +0.9 (755.7) | +0.3 (240.5) | -1.1 (588.5) | +0.9 (3029.8) |
| critical_app (27 h) | -11.4 (1180.2) | +6.8 (339.8) | +11.6 (443.1) | +0.2 (884.4) | +1.8 (574.6) | -1.7 (1467.2) | +11.8 (1260.3) |
| major_app (13 h) | -3.1 (742.1) | +2.0 (1033.8) | -1.5 (1146.9) | +11.7 (1194.7) | -11.7 (nan) | +1.7 (2557.7) | +0.2 (nan) |
| minor_app (61 h) | -0.2 (195.8) | -4.8 (735.5) | +2.0 (715.6) | -1.2 (485.0) | -6.1 (762.5) | +2.6 (858.0) | -2.7 (1172.7) |
| copilot (21 h) | -1.4 (1470.3) | -4.3 (180.0) | -8.2 (1308.0) | -3.9 (1623.7) | -0.6 (1444.4) | -9.4 (595.4) | -22.1 (475.9) |

## Other-AI users vs controls (placebo group)

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 | Sum L0..L3 (SE) |
|---|---|---|---|---|---|---|---|
| critical_code (5 h) | +5.0 (nan) | -10.7 (nan) | -1.5 (nan) | -11.8 (nan) | -9.0 (1484.7) | -12.8 (629.1) | -35.1 (nan) |
| major_code (58 h) | -0.8 (68.4) | +4.1 (nan) | +2.9 (87.3) | -0.6 (nan) | -2.6 (497.0) | +7.5 (nan) | +7.1 (nan) |
| minor_code (207 h) | -1.4 (59.5) | +0.1 (785.7) | -1.6 (nan) | +1.6 (nan) | -0.2 (nan) | -1.7 (nan) | -1.9 (nan) |
| critical_app (27 h) | -13.0 (nan) | +13.0 (nan) | -4.3 (645.8) | +11.3 (nan) | -2.1 (nan) | +1.9 (1405.3) | +6.8 (610.8) |
| major_app (13 h) | +1.2 (3912.2) | -6.6 (nan) | +12.6 (nan) | -4.8 (1603.5) | -2.8 (244.8) | -3.8 (nan) | +1.3 (nan) |
| minor_app (61 h) | +1.3 (nan) | -0.5 (141.6) | -2.9 (1209.3) | +3.6 (356.1) | -3.3 (1590.9) | +2.8 (1004.5) | +0.2 (875.5) |
| copilot (21 h) | +1.1 (nan) | +1.0 (nan) | -1.5 (1018.7) | +9.6 (nan) | +8.0 (1263.9) | +7.8 (nan) | +23.9 (1049.2) |
