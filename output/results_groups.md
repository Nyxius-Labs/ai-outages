# Developer-group design: results

Hours: 2916. Mean classified members per hour: Claude users 9,959, other-AI users 6,379, controls 1,440,617.
Outcome: log pushes per member (group) minus log pushes per member (controls), same hour. Coefficient × 100 ≈ % change in the gap for an hour fully covered. Date + hour-of-week FE, HAC(24).

## Claude users vs controls

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 | Sum L0..L3 (SE) |
|---|---|---|---|---|---|---|---|
| critical_code (5 h) | +1.5 (nan) | -0.1 (7803.5) | -8.5 (nan) | +4.2 (nan) | -1.2 (12275.4) | +2.4 (nan) | -3.1 (13084.7) |
| major_code (61 h) | -3.3 (nan) | +0.9 (5868.5) | -8.1 (5062.6) | +1.9 (nan) | +2.3 (8332.4) | -2.4 (8872.5) | -6.4 (21865.6) |
| minor_code (207 h) | -0.4 (nan) | -0.1 (3082.4) | +1.2 (nan) | +1.3 (nan) | -0.0 (8508.7) | -0.9 (nan) | +1.6 (nan) |
| critical_app (27 h) | -9.8 (nan) | +5.6 (nan) | +14.3 (nan) | -2.8 (12863.4) | +2.9 (9312.7) | -2.3 (4807.7) | +12.1 (13746.4) |
| major_app (13 h) | -2.3 (nan) | +2.9 (nan) | -2.7 (41210.0) | +11.4 (nan) | -12.5 (7110.9) | +2.1 (nan) | -1.7 (nan) |
| minor_app (62 h) | +1.1 (21928.5) | -5.2 (nan) | +1.1 (nan) | -0.4 (nan) | -9.8 (15053.5) | +7.3 (17082.5) | -1.8 (nan) |
| copilot (27 h) | +0.0 (nan) | -5.4 (3146.2) | -10.6 (46169.3) | +8.4 (nan) | -3.3 (34708.7) | +1.4 (9901.0) | -4.1 (51544.7) |

## Other-AI users vs controls (placebo group)

| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 | Sum L0..L3 (SE) |
|---|---|---|---|---|---|---|---|
| critical_code (5 h) | +6.0 (nan) | -7.7 (32251.9) | +1.4 (13753.5) | -4.1 (14638.8) | -2.5 (17539.2) | -7.0 (12103.9) | -12.3 (nan) |
| major_code (61 h) | -0.8 (23243.0) | +4.2 (14707.3) | +2.9 (13719.9) | -0.7 (7070.9) | -2.3 (7432.9) | +7.4 (6776.8) | +7.3 (37415.7) |
| minor_code (207 h) | -1.3 (nan) | -0.2 (1499.3) | -1.4 (2824.5) | +1.5 (nan) | -0.1 (1823.9) | -1.2 (nan) | -1.3 (nan) |
| critical_app (27 h) | -11.8 (29664.2) | +11.1 (21043.0) | -2.1 (68137.8) | +10.4 (12152.1) | +0.3 (34277.8) | +0.1 (11259.3) | +8.8 (33344.1) |
| major_app (13 h) | +1.0 (54408.6) | -6.4 (46932.6) | +12.6 (83632.5) | -3.9 (nan) | -2.9 (15427.2) | -3.4 (6006.1) | +2.4 (nan) |
| minor_app (62 h) | -0.4 (26216.5) | +1.4 (2009.8) | -3.7 (11602.0) | +3.7 (3477.3) | -2.7 (50484.9) | +3.4 (nan) | +0.7 (31192.1) |
| copilot (27 h) | -1.5 (16018.3) | +0.3 (nan) | -5.9 (83514.4) | +4.0 (138775.8) | +2.0 (33053.4) | +5.2 (22130.8) | +5.3 (nan) |
