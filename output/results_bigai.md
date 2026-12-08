# BIG.AI referee checks (2026-12-08; all post hoc, not part of the registered plan)

Registered model and re-dating unless stated; 1000 draws per row, seeds 20261212+k; intervals invert the same test. Effects are sums of coefficients, log points x100.

## 1. Common shocks: drop treated incidents overlapping GitHub or cloud incidents

GitHub status incidents in the window: 234 (of which 40 touch Git operations, API or webhooks, incl. a day either side). Cloud/CDN list: AWS us-east-1 (DynamoDB DNS) 2025-10-20 06:48-21:20 UTC; Azure Front Door (tracking ID YKYN-BWZ) 2025-10-29 15:45-00:05 UTC; Cloudflare network (bot-management feature file) 2025-11-18 11:20-17:06 UTC; Cloudflare network (request body parsing change) 2025-12-05 08:47-09:12 UTC.
Overlap: treated incident from 3 h before its start to 2 h after its end intersects the shock.

| Drop treated incidents overlapping | Kept | Hours -3..-1 | p | 95% CI | Hours 0..+1 (-3..+4 model) | p | 95% CI | Registered 0..+1 | p | 95% CI |
|---|---|---|---|---|---|---|---|---|---|---|
| any GitHub status incident | 58 (drop 30) | -6.0 | 0.296 | [-17.3, +5.5] | -6.9 | 0.142 | [-16.2, +2.5] | -7.4 | 0.111 | [-17.1, +1.7] |
| GitHub incident not about Copilot or AI models | 67 (drop 21) | -13.1 | 0.017 | [-23.0, -3.4] | -6.9 | 0.105 | [-15.4, +1.8] | -9.9 | 0.029 | [-18.5, -1.3] |
| GitHub incident touching Git operations, API or webhooks | 83 (drop 5) | -10.0 | 0.030 | [-18.7, -1.3] | -8.9 | 0.032 | [-16.8, -1.2] | -12.0 | 0.005 | [-19.8, -3.9] |
| one of four large cloud/CDN outages | 88 (drop 0) | -11.3 | 0.029 | [-20.8, -2.0] | -8.0 | 0.056 | [-15.9, +0.1] | -11.3 | 0.005 | [-18.6, -4.1] |
| non-AI GitHub or cloud incident | 67 (drop 21) | -13.1 | 0.019 | [-23.1, -3.4] | -6.9 | 0.122 | [-15.8, +1.8] | -9.9 | 0.016 | [-17.4, -2.3] |

Random-drop benchmark (registered model, point estimates):
- any GitHub status incident: dropping 30 random treated incidents instead gives mean -11.1 (sd 2.5); 8% of random drops give an estimate at least as close to zero as -7.4.
- GitHub incident not about Copilot or AI models: dropping 21 random treated incidents instead gives mean -11.4 (sd 2.1); 27% of random drops give an estimate at least as close to zero as -9.9.
- GitHub incident touching Git operations, API or webhooks: dropping 5 random treated incidents instead gives mean -11.3 (sd 0.9); 83% of random drops give an estimate at least as close to zero as -12.0.
- one of four large cloud/CDN outages: dropping 0 random treated incidents instead gives mean -11.3 (sd 0.0); 100% of random drops give an estimate at least as close to zero as -11.3.
- non-AI GitHub or cloud incident: dropping 21 random treated incidents instead gives mean -11.2 (sd 2.0); 26% of random drops give an estimate at least as close to zero as -9.9.

## 2. Each group's own series (log pushes per member, same regressors; not differenced)

| Series | Model | Hours -3..-1 | p | 95% CI | Hours 0..+1 | p | 95% CI |
|---|---|---|---|---|---|---|---|
| Unmarked developers | exposure -3..+4 | -3.1 | 0.386 | [-11.2, +5.0] | +1.6 | 0.549 | [-4.0, +7.2] |
| Unmarked developers | hours -24..+24 | -1.7 | 0.567 | [-7.6, +4.4] | +1.4 | 0.586 | [-4.1, +7.0] |
| Heavy users | exposure -3..+4 | -14.4 | 0.018 | [-25.8, -3.0] | -6.4 | 0.163 | [-15.7, +2.9] |
| Heavy users | hours -24..+24 | -6.7 | 0.241 | [-18.3, +4.8] | -5.9 | 0.198 | [-14.8, +3.1] |

Unmarked developers, hours -24..+24: 1 of 49 coefficients outside their placebo 2.5-97.5 range (output/bigai_control_wide.csv).

## 3. Re-dating within calendar quarter (each incident moved by whole weeks, start kept in its quarter)

| Row | Incidents | Effect | p | 95% CI |
|---|---|---|---|---|
| Registered test (heavy, 0..+1) | 88 | -11.3 | 0.001 | [-18.4, -4.6] |
| Hours -3..-1 (exposure -3..+4) | 88 | -11.3 | 0.000 | [-17.8, -4.8] |
| Hours 0..+1, 49-hour model (clean baseline) | 88 | -7.3 | 0.038 | [-14.6, -0.3] |
| Hours 0..+1 minus rest of window | 88 | -8.5 | 0.010 | [-15.9, -1.7] |

## 4. Pooled estimate vs tercile estimates (point estimates on the same hours)

Hours with pushes in every tercile: 7286 of 7288. Push shares over the window: lowest 17%, middle 38%, top 45%. Top tercile's mean hourly push share: 45% over all hours, 41% in exposed hours.

| Outcome (hours 0..+1, registered model) | Effect |
|---|---|
| Pooled heavy group (registered outcome) | -11.3 |
| Lowest / middle / top tercile | -10.8 / -8.5 / -6.7 |
| Share-weighted average of tercile gaps, window-average shares | -8.1 |
| Share-weighted average of tercile gaps, each hour's own shares | -13.4 |

The log of a group mean is not the average of subgroup logs: log(sum_i n_i y_i) moves with each hour's push shares, which swing with bursty accounts. The difference between the pooled estimate and the share-weighted averages is the Jensen / composition term; a developer-level panel is deferred.

## 5. Cumulative effect from hour -6 (49-hour model; output/bigai_cum.csv)

| Through hour | Cumulative effect | p | 95% CI |
|---|---|---|---|
| -1 | -9.3 | 0.161 | [-23.6, +5.7] |
| +0 | -15.4 | 0.062 | [-32.4, +1.0] |
| +1 | -16.6 | 0.064 | [-34.5, +1.3] |
| +3 | -11.0 | 0.238 | [-33.5, +10.2] |
| +6 | -15.2 | 0.187 | [-42.9, +12.9] |
| +12 | +0.3 | 0.985 | [-39.1, +39.3] |
| +24 | +3.3 | 0.885 | [-47.7, +55.2] |

## 6. Heavy users by the UTC block with most classification-window pushes (time-zone proxy)

| Block | Accounts | Effect | p | 95% CI |
|---|---|---|---|---|
| 00-08 UTC | 881 | -12.3 | 0.030 | [-23.0, -1.4] |
| 08-16 UTC | 751 | -0.5 | 0.922 | [-14.2, +13.4] |
| 16-24 UTC | 1067 | -6.3 | 0.244 | [-17.4, +4.9] |

Treated incidents starting in each block: 20% / 39% / 41%.

## 7. Holm adjustment over the two Claude-user groups only (placebo group left out)

Registered p: all users 0.047, light users 0.399; Holm over two: 0.094, 0.399.

