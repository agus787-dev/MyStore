# Evaluation v2

Same four non-overlapping 2025 episodes; fixed seed from config.py. Values are means across episodes; action counts cover all episodes.

Reward points are summed across all evaluation days. V1 uses profit points alone. V2 deducts 0.01 points per lost order.

| Rule | Mean episode profit KRW | Waste kg | Lost orders | Final reputation | Daily potential | Daily served | Total profit points | Total lost-order penalty points | Total reward points | Actions (kg: count) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| do_nothing | 0 | 0.00 | 6387.8 | 0.0 | 70.97 | 0.00 | 0.0000 | 0.0000 | 0.0000 | {0: 360} |
| maximum | 32,224,320 | 436.74 | 0.0 | 100.0 | 82.99 | 82.99 | 1,288.9728 | 0.0000 | 1,288.9728 | {15: 360} |
| random | 25,363,520 | 55.92 | 1150.8 | 2.0 | 72.67 | 59.88 | 1,014.5408 | 0.0000 | 1,014.5408 | {0: 80, 5: 92, 10: 88, 15: 100} |
| stock_aware | 33,731,280 | 0.00 | 63.2 | 66.5 | 78.79 | 78.09 | 1,349.2512 | 0.0000 | 1,349.2512 | {5: 76, 10: 253, 15: 31} |
| ppo_v1 | 35,701,920 | 3.19 | 21.2 | 100.0 | 82.99 | 82.76 | 1,428.0768 | 0.0000 | 1,428.0768 | {5: 61, 10: 238, 15: 61} |
| ppo_v2 | 35,791,360 | 5.66 | 2.2 | 98.0 | 82.99 | 82.97 | 1,431.6544 | -0.0900 | 1,431.5644 | {5: 52, 10: 254, 15: 54} |


REJECTED: PPO v2 crossed the confirmed secondary limit for waste_kg 5.66 (at most 5). PPO v1 remains accepted.

PASS: maximum preparation every day is not best.

Historical weather is reanalysis used as a perfect forecast. University vacations and all business behavior are simulation assumptions. Personas cover workers only; normalized traits describe demand composition and do not change total demand. Different reputation paths can change potential demand under the same external conditions.
