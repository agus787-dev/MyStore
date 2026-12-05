# PPO v1 diagnosis

Evaluation used the same four 90-day episodes for every policy. Profit, waste and lost orders are mean episode totals. Final reputation is the mean of the episode-ending values. Potential and served customers are daily averages.

| Question | Answer | Numbers behind the answer |
| --- | --- | --- |
| 1. Did the learning curve rise, then flatten? | Yes | Across ten consecutive blocks of completed training episodes, mean profit rose from ₩34.13m to ₩35.42m (reward 341.28 to 354.23). From the second block onward, mean profit stayed between ₩35.13m and ₩35.53m, a spread of 0.40m KRW. The last block averaged ₩35.32m. |
| 2. Was profit higher than every test rule, including your rule? | Yes | PPO v1 ₩35,701,920, stock-aware ₩33,731,280, maximum ₩32,224,320, random ₩25,363,520, do nothing ₩0. PPO gained ₩1,970,640 (+5.84%) per episode over stock-aware. |
| 3. Did any secondary metric cross its Section 1 limit? | No | Waste 3.19 kg (max 5), lost orders 21.2 (max 64), final reputation 100.0 (min 66.5), daily potential 82.99 (min 78), daily served 82.76 (min 78). |
| 4. Was behavior one-sided? | Yes | I treated one-sided as a single action accounting for a majority of days. PPO chose 10 kg on 238/360 days (66.1%). Counts for 0, 5, 10, 15 kg were 0 / 61 / 238 / 61. |
| 5. Did behavior vary with weather, day of week and accumulating values? | Yes | Mean preparation was 10.24 kg on dry days and 9.44 kg on rainy days. It ranged from 7.30 kg on Monday to 12.12 kg on Sunday. It fell from 12.78 kg with no opening stock to 8.93 kg with more than 5 kg. Opening reputation groups averaged 12.22 / 9.66 / 10.35 kg, from low to high. |

The curve groups 20,684 completed training episodes into ten nearly equal blocks to show the trend. Total episode reward was recorded. It has the same shape as episode profit because one reward point is worth 100,000 KRW.

### Mean PPO preparation by recorded condition

Each value is mean kilograms newly prepared, with the number of days in parentheses. The groups describe patterns in the logs. Weather, the calendar, stock and reputation can vary together.

| Condition | Mean preparation in kg (days) |
| --- | --- |
| Weather | Dry 10.24 (253), Rain 9.44 (107) |
| Day of week | Mon 7.30 (50), Tue 9.20 (50), Wed 10.58 (52), Thu 10.29 (52), Fri 10.19 (52), Sat 10.19 (52), Sun 12.12 (52) |
| Opening stock | 0 12.78 (9), 0 < kg ≤ 5 10.56 (215), >5 kg 8.93 (136) |
| Opening reputation | ≤70 12.22 (9), 71–99 9.66 (207), 100 10.35 (144) |

### Three lowest-profit scenes

Scenes are ranked by daily profit, the daily contribution to the episode success metric. The state shows values available before preparation. Days remaining includes the current day.

| Date | Target | Opening state | Action | Daily profit |
| --- | --- | --- | --- | ---: |
| 2025-01-01 | `whole_store` | 0.00 kg stock, reputation 70, Wednesday, dry, vacation yes, holiday yes, 90 days remaining | Prepare 10 kg (action 2) | ₩161,920 |
| 2025-07-18 | `whole_store` | 0.56 kg stock, reputation 78, Friday, rain, vacation yes, holiday no, 73 days remaining | Prepare 10 kg (action 2) | ₩196,480 |
| 2025-01-27 | `whole_store` | 3.92 kg stock, reputation 96, Monday, rain, vacation yes, holiday yes, 64 days remaining | Prepare 5 kg (action 1) | ₩213,440 |

Source files include the [v1 summary](summary_v1.md), [learning curve numbers](learning_curve_v1.csv), [v1 evaluation logs](logs/), [state definitions](../env.py), [reward scale](../reward.py), and [Section 1 limits](../project_spec.md#1-store-definition).

[One-page diagnosis chart](diagnosis_v1.png)
