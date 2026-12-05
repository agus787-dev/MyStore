# PPO v2 diagnosis - lost-order candidate

The full v2 evaluation used the lost-order penalty: daily profit points minus 0.01 points for each order the store could not fill. It used the same 1,861,632-step budget, seed 42, PPO settings and four fixed 90-day evaluation episodes as v1.

| Question | Answer for v2 | Evidence |
| --- | --- | --- |
| 1. Did the learning curve rise, then flatten? | Yes | Mean episode profit rose from 34.19M KRW in the first tenth of training to a 35.42M-35.57M KRW range across the remaining tenths. Mean reward similarly moved from 340.91 points to a 354.14-355.66 range. |
| 2. Was profit higher than the test rules and v1? | Yes | V2 earned 35,791,360 KRW per episode. V1 earned 35,701,920 KRW, so v2 gained 89,440 KRW per episode. The stock-aware, maximum, random and do-nothing rules earned 33,731,280 KRW, 32,224,320 KRW, 25,363,520 KRW and 0 KRW. |
| 3. Did any secondary metric cross its Section 1 limit? | Yes | Mean waste was 5.66 kg against the 5 kg limit. The other four secondary metrics passed. V1 passed all five limits. |
| 4. Was behavior one-sided? | Yes | V2 chose 10 kg on 254 of 360 days (70.6%), versus 238 of 360 days (66.1%) for v1. V2 action counts for 0, 5, 10 and 15 kg were 0, 52, 254 and 54. |
| 5. Did behavior vary with weather, day of week and accumulating values? | Yes | V2 averaged 10.14 kg on dry days and 9.77 kg on rainy days; 9.90 kg on Monday and 11.25 kg on Sunday; and 15.00 kg with no opening stock versus 8.81 kg with more than 5 kg. These are observed associations, not proof that one condition caused an action. |

## Secondary limits

| Metric | Section 1 limit | V1 | V2 | V2 result |
| --- | ---: | ---: | ---: | --- |
| Waste (kg per episode) | at most 5 | 3.19 | 5.66 | Fail |
| Lost orders per episode | at most 64 | 21.25 | 2.25 | Pass |
| Final reputation | at least 66.5 | 100.0 | 98.0 | Pass |
| Daily potential customers | at least 78 | 82.99 | 82.99 | Pass |
| Daily served customers | at least 78 | 82.76 | 82.97 | Pass |

## Reward terms and behavior

The reward totals cover all 360 evaluation days.

| Reward term | V1 points | V2 points | V2 minus v1 |
| --- | ---: | ---: | ---: |
| Profit | 1,428.0768 | 1,431.6544 | 3.5776 |
| Lost-order penalty | 0.0000 | -0.0900 | -0.0900 |
| Total reward | 1,428.0768 | 1,431.5644 | 3.4876 |

Across all four episodes, v2 prepared 10 kg more chicken, sold 76 more orders and had 76 fewer lost orders than v1. The extra orders contributed 437,760 KRW after non-chicken ingredient costs, while the extra preparation cost 80,000 KRW, leaving a total profit gain of 357,760 KRW, or 89,440 KRW per episode. Total waste increased by 9.88 kg, or 2.47 kg per episode.

## Preparation by condition

Each value is mean kilograms newly prepared, with the number of observed days in parentheses. Groups can combine different calendar, weather, stock and reputation conditions.

| Condition | V1 | V2 |
| --- | --- | --- |
| Weather | Dry 10.24 (253), rain 9.44 (107) | Dry 10.14 (253), rain 9.77 (107) |
| Day of week | Monday 7.30 (50), Sunday 12.12 (52) | Monday 9.90 (50), Sunday 11.25 (52) |
| Opening stock | 0 kg 12.78 (9), more than 5 kg 8.80 (146) | 0 kg 15.00 (5), more than 5 kg 8.81 (214) |
| Opening reputation | at most 70: 12.22 (9), 71-99: 9.66 (207), 100: 10.35 (144) | at most 70: 15.00 (4), 71-99: 9.73 (132), 100: 10.11 (224) |

**Keep v1.** V2 earned more profit and reduced lost orders, but it crossed the confirmed waste limit. V1 remains the highest-profit evaluated policy that passes all five secondary limits.

[V2 summary](summary_v2.md) - [V2 learning curve CSV](learning_curve_v2.csv) - [V1 diagnosis](diagnosis_v1.md) - [Section 1](../project_spec.md#1-store-definition) - [Comparison figure](diagnosis_v2.png)
