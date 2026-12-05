# Accepted policy rules

V1 remains accepted because it has the highest mean episode profit among evaluated policies that pass all five secondary limits. The rules below summarize its 360 fixed-date evaluation decisions. They are descriptive patterns from the assumed simulation, not causal claims or real-store operating advice.

| Observed rule | Frequency | Common-sense check |
| --- | ---: | --- |
| Use 10 kg as the default preparation amount. | 238 of 360 days (66.1%) | Flag: the policy is concentrated on one action, so unusual conditions may not be handled flexibly. |
| When Sunday opening stock was at most 5 kg, prepare 15 kg. | 22 of 28 days (78.6%) | Reasonable: Sunday carries the weekend demand multiplier and low carryover leaves less protection against demand. |
| On Saturday, prepare 10 kg. | 48 of 52 days (92.3%) | Flag: the policy rarely used 15 kg on Saturdays despite the weekend multiplier, so the carryover and other conditions still need attention. |
| When opening stock exceeded 5 kg, avoid preparing 15 kg. | 145 of 146 days (99.3%); it chose 10 kg on 109 days and 5 kg on 36 days | Reasonable: more usable carryover reduces the need for the largest new batch. |
| During university vacation, avoid preparing 15 kg. | 120 of 121 days (99.2%); it chose 10 kg on 71 days and 5 kg on 49 days | Reasonable: the assumed vacation factor reduces expected demand to 70% of its otherwise applicable level. |

The policy did not choose 0 kg in these evaluation episodes. Weather changed average preparation only modestly: 10.24 kg on dry days and 9.44 kg on rainy days. These summaries should guide questions for the store manager, not replace the complete state used by the policy.

[V1 evaluation](summary_v1.md) - [V1 diagnosis](diagnosis_v1.md) - [Rejected v2 evaluation](summary_v2.md)
