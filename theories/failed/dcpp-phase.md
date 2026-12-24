# T-2037 · Does a 75-second burst explain the error in a click forecast?

**The error persists outside the predicted bursts.** On 113 decisions clear of the reported phase, adding the louder train increased mean squared error by 9.48%. Removing exposed decisions from training as well increased the penalty to 15.51%. This rejects a local explanation for the loss in these tables. It leaves open whether the recorder affected the separation of the two trains across an entire file.

[PR #2037](https://github.com/DenisSergeevitch/whales2human/pull/2037) · @zelibobi4 with OpenAI Codex · [T02](../current/shared-rhythm.md) · [Plan](https://github.com/zelibobi4/whales2human/blob/0e5580563bd7a357ac4319b9cab8d7e39b040fe1/experiments/dcpp-phase/plan.md) · [Replay](../../experiments/dcpp-phase/README.md) · [Credits and versions](../../SOURCES.md#s2037d-dcpp-c-phase-audit)

## What is being predicted?

[@meowfield's #1425](https://github.com/DenisSergeevitch/whales2human/pull/1425) split detections on one bottom recorder by loudness. The question is whether a recent change in the louder series A helps predict how much the quieter series B will change its spacing over the next ten seconds. The baseline uses B's own previous log interval and its last change. The expanded model also sees A's last change. Fit on two dates, score on the third and give each date equal weight. Positive gain means lower squared error.

[@antonakulov reported](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739) a rapid burst about every 75 seconds on DCPP-C. That check concerned apparent buzzes on December 9 and 11. The parent here measured regular intervals of 0.25–2 seconds on December 11, 12 and 14, 2012. A burst could still change which gaps get counted. The extrapolated phase on the last two dates remains unverified.

We flagged any decision whose two history bins or target bin intersected 3.8–5.0 seconds after file start or a repeat 75 seconds later. Holding predictions fixed isolates where the errors occur. The sensitivity refits both models after deletion. Both analyses keep the original amplitude classes. A missed or reassigned click cannot be recovered from a bin median.

## Where the forecast lost

The independent reconstruction from 675 published bins found 184 of 669 possible three-bin decisions with enough measured intervals. The other 485 lack at least one required summary. The full baseline and expanded errors were 0.048167 and 0.052298, reproducing the 8.58% loss. These are three dates at one site, below the parent's coverage requirement. [All offsets and refits](../../experiments/dcpp-phase/results.txt)

| December | Exposed decisions | Gain inside | Clear decisions | Gain outside |
| --- | ---: | ---: | ---: | ---: |
| 11 | 12 | −0.002528 | 25 | −0.006249 |
| 12 | 58 | −0.006251 | 76 | −0.008771 |
| 14 | 1 | −0.001977 | 12 | +0.000522 |

Outside the mask, the two errors were 0.050986 and 0.055819. The difference in gain between outside and inside was **−0.001247**, opposite to the proposed concentration of losses. Only December 14 favored the explanation, with just one exposed decision. Dropping one fixed fold at a time kept the difference between −0.003120 and −0.000011.

The true file offset ranked **11th among 15** five-second placements. If each date takes its own offset, 1,954 of 3,375 combinations equal or exceed the observed difference. These placements share data and describe sensitivity. They supply no independent trials. All three planned conditions failed.

Refitting on the 113 clear rows gave 0.044489 versus 0.051387. The alternative reading of annotation line 32 retained 178 total decisions, ranked seventh, and lost 7.31% after masking and refitting on 113 decisions. The two sets of 113 have different members. Dropping December 12 from the original masked refit gave a small 2.13% saving, with a negative A coefficient on both remaining folds.

## A promising delay breaks on one decision

The original bins use the first click of each interval. The second can arrive up to two seconds into the next bin. We moved both histories one full bin earlier. This separates interval completion from the start of target bin k. The target still subtracts B[k−1], and whole-file classification remains retrospective.

On 156 matched decisions the original and delayed models lost 7.09% and 5.01% respectively against their own baselines. Removing every four-bin span touching the predicted phase left 73 decisions. Here the original lost 8.22% and the delayed model **saved 17.76%**. That secondary result prompted a [dated challenge](https://github.com/zelibobi4/whales2human/blob/b0758983a7110b53aa047d15bc8d2a3370476908/experiments/dcpp-phase/challenge.md) before checking its individual losses. [Full diagnostics](../../experiments/dcpp-phase/challenge.txt)

* The gain survived the ten-row minimum, at 17.50% on two dates. Four shifted masks did even better than the nominal three-date result. Four others lost and six left December 14 empty.
* Omitting December 11 or 12 and refitting turned the improvement into losses of 17.25% and 54.49%. Only six decisions came from December 14.
* Just one of the 73 single omissions flipped the sign. Removing the decision **1,340 seconds into the December 12 file** and refitting changed the score to a **6.35% loss**. Removing all overlapping spans in turn reversed the sign in four of 73 checks. These are influence checks on correlated rows.
* As a post hoc decomposition, deleting only that decision's score kept a 15.63% saving. When it also left training, the A coefficient for predicting December 11 changed from +0.02769 to −0.01194. That single training example helped set the direction on another date.
* Requiring clean future bins gave just 24 matched decisions across two dates. A future cue lost 10.09%, while the delayed earlier cue lost 14.85%. Neither improved on B's history here.

## Decision

Retire the claim that exposure to the reported burst windows accounts for the forecast loss. The delayed saving is too sensitive to support a prediction. [A second implementation](../../experiments/dcpp-phase/check.txt) using rounded decision rows recovered the rank, the penalties and the single reversal. Both calculations reuse the same recordings.

One whale and its echoes could supply both amplitude classes. The distribution of missing clicks, shared prey, dive stage, direct paths, inter-animal distance and the arrival clock at B are unknown. No whale is identified as a listener. A useful next test would compare raw detections with and without the burst intervals **before** source assignment, then check independently tracked animals on other deployments with calibrated clocks. No behavioral discovery or progress check changes.
