# T01 · Does a turn predict a call from the other whale?

**Inconclusive.** We compared both whales before 104 shared calls.
Using the latest turn reduced the movement model's error by 0.30%. We required 5%.
We did better with each tag's share of recent calls.
On 18 ties, the whale with the smaller turn received caller credit 15 times.
We matched that result with turns from one second earlier.

@sliday with Codex · 21 December 2026 · [Plan](../../experiments/turn-before-call-plan.md) · [Replay](../../experiments/README.md#turn-before-call)

## What we predicted

In the [earlier example](https://github.com/sliday/whales2human/blob/860d9bed9483b7be64a54c9bed0bbb02d47a4602/theories/failed/coordinated-turns.md), one whale's turn score changed sign before the first recorded click.
We reversed the question. Given a shared opening, could we predict which wearer would receive caller credit?
We expected the other whale to call after a stronger turn by its companion.
A caller that steadies itself before a call would give the same prediction.

We set the rule in `e005a750`. We fixed tag order before assigning roles.
We scored shared openings at least 0.25 and less than 0.75 seconds after a decision on a half-second grid.
We used earlier tag measurements and prior annotated starts. We used the future marks to select the cases.
We cannot predict whether a call will occur from this comparison.

We matched [S01](../../SOURCES.md#s01-dominica-dialogues) to the [S19A annotations](../../SOURCES.md#s19a-retagged-deployment).
Both tables cover the same recordings. We required one credited wearer and a matching opening on both tags.
We followed the [duplicate rule](../../experiments/README.md#which-recordings-count) and checked both records for earlier starts.
See the [successor audit](../failed/next-role-agreement.md) for the risks of skipping marks.

| Selection | Count |
|---|---:|
| Unique S01 pairs with four matching gaps | 333 |
| Both wearers or neither received credit | 51 + 116 |
| Competing starts or conflicting assignments | 26 + 3 |
| Shared openings before the new checks | 137 |
| Another wearer received credit for the same pattern that day | 4 |
| Another start intervened on at least one record | 29 |
| Missing sensor coverage | 0 |
| **Scored once per pair of marks** | **104** |

We used [S06 orientation](../../SOURCES.md#s06-depth-and-posture) to measure the horizontal change in the forward axis over one second.
We averaged half a second at each endpoint. Steep pitch reduces the score.
Five pairs of consecutive windows shared samples. The tags cannot establish a direct sound path, hearing or travel direction.
The [source check on one April stretch](../failed/sustained-lead.md) does not identify the animals for this sample.

## Recent calls gave the lowest error

The movement model used earlier turns, depth, pitch, recent call counts and time since the last mark.
We increased the probability of the smaller turn's wearer by up to 12.5 percentage points, depending on the contrast.
We trained on one group and scored the other. The S19A names connect two dates through TBB and two through FORK.
We kept each named wearer in one group. We gave each date equal weight.
The table gives mean squared error for the probability of a left-tag credit. Lower is better.

| Date | Left / total | Movement | Add turn | Recent share | Share plus turn |
|---|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 5 / 18 | 0.12445 | 0.12208 | 0.13130 | 0.13081 |
| 19 Mar 2015 | 1 / 4 | 0.47542 | 0.46953 | 0.26590 | 0.26126 |
| 31 Mar 2015 | 38 / 51 | 0.08384 | 0.08242 | 0.10273 | 0.10000 |
| 1 Apr 2015 | 13 / 31 | 0.24471 | 0.25161 | 0.20205 | 0.20700 |
| **Mean** | **57 / 104** | **0.23210** | **0.23141** | **0.17550** | **0.17477** |

We improved 55 movement forecasts and worsened 49.
On S01 rows 2115/2400, the probability of the correct left credit rose from 0.638 to 0.693.
On 2706/2776 it rose from 0.779 to 0.805 for the wrong side.
Half a second earlier, we improved the left forecast for 2705/2775. That call still continued at the next decision.

Equal probabilities scored 0.25000. Repeating the latest wearer scored 0.28656.
Favoring the larger turn gave 0.23318. Using the turn five seconds earlier gave 0.23245.
Within-date rotations of the turn contrast matched or beat our gain in 193 of 999 draws (corrected fraction 0.194).
The update saved 0.00365 on FORK dates and lost 0.00227 on TBB dates.

The best fixed weight from zero to one could save at most 0.43% against movement.
In a post hoc arithmetic check we even allowed a different weight per case with knowledge of the outcome.
The probability moves toward one side as the weight increases. The best setting for a binary outcome is therefore an endpoint.
Choosing the better endpoint for each call gave 0.22270, a maximum gain of 4.05% for this rule.
This limit applies to the specified adjustment of the movement model.

## The apparent gain depended on four calls

Removing 19 March reversed the primary gain to a 0.79% loss.
Removing the other dates in table order gave gains of 0.13%, 0.27% and 0.79%.
Removing the original example alone (1350/1501) left a 0.55% gain.
The left probability there rose from 0.0500 to 0.0503 despite a left credit.

| Check | Calls | Movement | Add turn |
|---|---:|---:|---:|
| All gaps agreed | 100 | 0.20501 | 0.20424 |
| Prior marks ended at least 0.3 s earlier | 93 | 0.17847 | 0.17739 |
| Both tags below 60° absolute pitch | 42 | 0.37618 | 0.37566 |
| Decisions at least six seconds apart | 65 | 0.28536 | 0.28239 |
| Hold out a date instead of a group | 104 | 0.21933 | 0.21864 |

The pitch check excluded all 31 openings on 1 April. We cannot infer transfer from that subset.
Nine prior marks still continued at the decision and two ended less than 0.3 seconds earlier.

## A flexible rule failed on the other group

After we saw the primary scores, we set the share check in `f74cb047`.
We counted wearer starts over 30 seconds and added one to each count before calculating the share.
The turn update reduced error by 0.42%. The earlier turn gave lower error again, 0.17393.
The best fixed weight saved 0.48%.

We also let larger contrasts produce any nondecreasing response within the [planned limits](../../experiments/turn-before-call-plan.md#can-turn-size-improve-the-stronger-baseline).
Fitting and scoring the same calls cut error by 5.61% to 0.16565.
Training on the other group **raised error by 10.21%** to 0.19342.
On FORK dates the error fell from 0.18432 to 0.17918. On TBB dates it rose from 0.16668 to 0.20765.
Removing nine decisions with disputed prior credits left a 10.94% loss.

## The 18 ties

The fixed adjustment never reversed any of the 86 strict favorites. On those decisions it added 0.00221 to the overall error.
On ties it saved 0.00294. We set the following checks after seeing 15 correct choices in 18 ties (`b040ad29`).

| Tied histories | Correct / total |
|---|---:|
| Neither tag had a wearer mark in 30 seconds | 8 / 9 |
| Both had the same positive count | 7 / 9 |
| First tie per run | 9 / 11 |
| Earlier marks ended at least 0.3 s before the decision | 12 / 15 |
| Both tags below 60° absolute pitch | 4 / 4 |
| No disputed credit in the preceding 30 seconds | 15 / 16 |

Both named groups scored well, 8/9 for FORK and 7/9 for TBB. All 18 had full matches.
We missed S01 rows 2184/2472, 2664/2755 and 2734/2804.
Moving the turn back by one through five seconds gave 15, 11, 12, 11 and 12 correct.
The earlier mean gave 13. The most recent wearer scored 5.5 with half credit for ties.

On 31 March we picked the left tag eight times and got seven right. On 1 April we got six of eight right.
The first two dates had one tie each. Shifting predictions within each date could change the score on 1 April alone.
Of 64 possible rotations, 24 matched the observed score. Choosing one constant side per date with hindsight gave 14/18.
We lack evidence for a response tied to the last second.

Two independent calculations reproduced the same cases and scores. We used previously studied recordings throughout.
For a new test, collect independent encounters with both callers localized and enough ties for each direction.
Compare earlier turns with the last second before the call. Measure caller posture to separate preparation from a response to a companion.
