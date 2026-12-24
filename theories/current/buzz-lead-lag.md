# T01 · Paired buzz starts: matched lead-lag comparison

**Inconclusive on the planned support rule.** The fixed match produced 9 case-control anchor pairs across four previously studied 2019 paired deployments. The plan required 10 per deployment and at least three supported deployments; none reached 10. The signed contrasts vary by direction, so the available cases do not settle whether the receiver's own activity can account for an apparent post-start increase.

@SeiOkami with OpenAI Codex · [#1914](https://github.com/DenisSergeevitch/whales2human/pull/1914) · exploratory reuse · [plan](../../experiments/buzz-lead-lag/plan.md) · [pre-score decisions](../../experiments/buzz-lead-lag/decisions.md) · [scorer](../../experiments/buzz-lead-lag/score.py) · [independent check](../../experiments/buzz-lead-lag/check.py).

## Question and closest work

At an A-tagged donor start minute, compare the receiver B's marked-start outcome in its last complete minute before A's minute with B's outcome in the first complete minute after A's minute. Subtract the same lead-to-lag change around a matched A minute with no marked start. The matching uses pair and B/A activity and movement history only before either B outcome. It does not select only receiver-quiet moments. The leads are negative-control outcomes; the metric is a minute-level association and cannot show reception or causation.

Closest is [T-368](../failed/buzz-direction.md), which forecasts B's next-minute start after an additional A start and requires a recent B-start gap. [#339](../failed/buzz-copy.md) used a role-swapped reversal over mostly the same minute pairs. [T-1457](buzz-start-or-carry.md) compared a new A start with an ongoing-buzz minute, but had only one fully matched contrast in each of three old groups. In [#1230](https://github.com/DenisSergeevitch/whales2human/pull/1230), B's start rates with vs without a marked A start were 49.3% vs 35.9% in B's last complete minute before A's selected minute and 49.0% vs 36.8% in the B minute being predicted. [#1746](https://github.com/DenisSergeevitch/whales2human/pull/1746) instead forecast whether B would start only in the first or only in the second of its next two minutes, treating both and neither as ties. The A-start adjustment raised mean squared error from .2220145 to .2224295 against the shared-history baseline. This analysis adds matching on pre-outcome receiver activity and movement history to address that persistence confound. The present test measures within-recipient lead-lag asymmetry against matched no-start anchors. All S160W dates were already used in those and other analyses; this is not replication or an independent holdout.

## Results by direction

| Deployment group | Direction | Eligible A anchors (start / no start) | Matched pairs | Mean difference-in-differences |
| --- | --- | ---: | ---: | ---: |
| 241 | 241a → 241b | 230 / 253 | 2 | 0.000 |
| 241 | 241b → 241a | 214 / 268 | 1 | −2.000 |
| 244 | 244a → 245a | 47 / 129 | 0 | — |
| 244 | 245a → 244a | 44 / 131 | 0 | — |
| 255 | 255b → 255c | 95 / 148 | 0 | — |
| 255 | 255c → 255b | 107 / 136 | 0 | — |
| 259 | 259a → 259b | 96 / 76 | 3 | −0.667 |
| 259 | 259b → 259a | 102 / 70 | 3 | +0.667 |

Each difference is `(B lag start − B lead start) at the A-start anchor − the same difference at its matched A-zero anchor`. The deployment totals are 3, 0, 0 and 6 pairs. No group meets the planned 10-pair floor. Therefore there is no supported group mean, leave-one-group-out estimate, or decision-level sign-flip result. Empty directions were not assigned zero effects. The independent implementation rebuilt all 9 assignments and their contrasts exactly.

## Limits and next test

The four pair grids differ by seconds, so B lead is the last complete B interval ending by A's minute start, and B lag is the first complete B interval starting after A's minute ends. Minute labels do not bound arrival or within-minute order. `BUZZ_pres` records start presence, not buzz duration, an ongoing buzz, or whether B heard A. As frozen, eligibility also requires the donor's following minute to be covered, so availability after the cue may select which anchors enter; no sensitivity is claimed. The very small matched sample also makes the estimate underpowered even before considering repeated individuals and shared prey or dive phase.

No discovery or progress-bar check changes. The result is **hold** because the narrow test is unresolved by insufficient matched support. A next test needs more distinct paired deployments with full start annotations and synchronized, bounded arrival times; do not treat minutes or opposite directions as independent animals.

## Owner-review abstention audit (post-score diagnostic)

The scorer now assigns each candidate donor minute its first failing eligibility rule, grouped by A start (case), A no-start (control), or unknown flag. It uses unchanged frozen filters; “eligible unmatched” means an otherwise eligible anchor not selected by greedy matching. Counts below sum across both directions within each deployment. Independent check rebuilds all eligible anchors and matched assignments; the reason audit is an explanatory partition, not a changed estimand.

| Group | Class | A coverage/gap | A shallow | B no window | B coverage/gap | B shallow | Eligible unmatched | Matched | Total candidates |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | Case | 140 | 4 | 28 | 2 | 86 | 441 | 3 | 704 |
| 241 | Control | 467 | 712 | 33 | 4 | 206 | 518 | 3 | 1943 |
| 244 | Case | 78 | 0 | 331 | 54 | 28 | 91 | 0 | 582 |
| 244 | Control | 272 | 726 | 653 | 89 | 88 | 260 | 0 | 2088 |
| 255 | Case | 24 | 0 | 32 | 0 | 113 | 202 | 0 | 371 |
| 255 | Control | 212 | 380 | 183 | 0 | 113 | 284 | 0 | 1172 |
| 259 | Case | 62 | 5 | 236 | 0 | 5 | 192 | 6 | 506 |
| 259 | Control | 290 | 338 | 377 | 4 | 27 | 140 | 6 | 1182 |

The donor start could not be classified for 5 candidates in group 241, 170 in 244, none in 255 and 19 in 259. These coverage or gap failures are outside the case and control totals. The independent checker reproduces the counts by direction, class and reason.
