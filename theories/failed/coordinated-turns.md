# T01 · The possible recipient’s turn score changed before the first click

**Click spacing failed our test of coordinated turns.** Across 137 shared openings, the cue reduced error by 2.46% against movement history.
Our target was 5%. Predicting zero extra coordination gave lower error than either model.
One opening reversed the small gain when we removed it. On that recording, the possible recipient's turn score changed sign before the first click.

@sliday with Codex · 21 December 2026 · [Exploratory plan](../../experiments/coordinated-turns-plan.md) · [Code and replay](../../experiments/README.md#coordinated-turns)

## One opening on 19 March 2015

![B's sustained negative turn scores began before its first recorded click. A's began after its first click.](../../experiments/coordinated-turns.png)

We selected [S01](../../SOURCES.md#s01-dominica-dialogues) rows 1350 and 1501 after scoring.
Both tables credited sw078a (A) as the caller. We treated sw078c (B) as a possible recipient.
The tags agreed on the first four gaps. The annotators counted nine clicks on A and ten on B.
The first two gaps took 40.9% of the opening. The last two together lasted longer, opposite to the pattern we expected.
This same opening accounted for the apparent [depth benefit](speed-correction.md).

Both whales had negative scores in the first two forecast seconds.
We traced each sequence back from the end of the first forecast second until we found a nonnegative score.
We used a one-second lookback at each 0.1 s step. Times refer to the end of that interval.

| Tag | Last score before its first click | Score at decision | Start of the negative sequence relative to its first click |
|---|---:|---:|---:|
| B, possible recipient | −6.842 | −7.312 | −0.8145 s |
| A, possible caller | +5.958 | +5.359 | +1.3275 s |

B's sequence began at sample 7441 and A's at 32131, counting from zero.
On B's clock the first negative endpoint was at 744.1 s. We placed A's first click at 744.9342 s using the nominal offset.
Across eleven offsets, B's first negative endpoint preceded A's first click by at least 0.33 s on the common clock.
A's endpoint followed the forecast time by 0.52 to 1.52 s.
We cannot attribute the start of B's recorded trend to this opening.

The [S06](../../SOURCES.md#s06-depth-and-posture) tags estimate body orientation. These estimates cannot establish the exact start of a physical turn.
We lack independent source locations and arrival times. A shared dive or a prior sound could explain both movements.
In [#90](https://github.com/DenisSergeevitch/whales2human/pull/90), @KarimovDev found that B turned away from A's initial direction in this example.
Both whales can turn in the same direction without B facing A.

## Test of simultaneous turns

We set the rule in `1760df7d`. We reused [four pairs and their clocks](../../experiments/paired-motion-plan.md#one-observation-per-shared-opening).
Of 333 candidate pairs in S01, 51 credited both wearers and 116 credited neither.
We excluded 26 with competing marks and three with conflicting assignments against [S22](../../SOURCES.md#s22-retagged-dominica-codas).
All 137 remaining pairs had sensor coverage. We counted each shared opening once.
The two tables cover the same recordings. The marks cannot rule out echoes or a third whale.

At B's fifth click, we transferred the decision time to A. We used the first two gaps on B as a fraction of all four.
We expected a higher fraction to predict more turns together in the same direction.
We held out one date at a time. Both models used prior turns, depth, pitch, recent calls and opening duration.
We added the fraction to the second model.

We measured five one-second turns from one to six seconds after the decision.
Each signed score uses the change in the horizontal components of the forward axis. Steep pitch reduces its weight.
This score depends on the sine of the heading change. A larger turn beyond 90° can give a smaller score.
For each paired second, we took the smaller absolute score. We gave it a positive sign for matching directions and a negative sign otherwise.
We subtracted the mean across 20 unequal pairings from the mean across five simultaneous pairings.
We call this difference C. It measures extra coincidence on this timescale. Zero can include steady turns by both whales.

| Date | Calls | Mean C | Predict zero | Repeat prior C | Movement | Add spacing |
|---|---:|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 20 | −1.205 | 4.688 | 4.167 | 4.907 | 4.889 |
| 19 Mar 2015 | 6 | +0.990 | 1.926 | 5.186 | 1.478 | 1.326 |
| 31 Mar 2015 | 64 | −0.128 | 0.906 | 1.422 | 1.416 | 1.382 |
| 1 Apr 2015 | 47 | −0.176 | 0.076 | 0.060 | 0.340 | 0.344 |
| **Equal date weights** | **137** | **−0.130** | **1.899** | **2.709** | **2.035** | **1.985** |

The last four columns give mean squared error in score units. Lower is better.
The fitted cue coefficient was negative in all four folds, opposite to our prediction.
We improved 71 forecasts and worsened 66. S01 rows 3428/3523 gained 1.538 squared units and 3420/3515 lost 2.493.
Rotating the cue within date and caller matched or beat our gain in 146 of 999 draws (corrected fraction 0.147).

## How one opening changed the result

We set the influence check in `206e57db`. We removed each opening in turn and fitted both models again.
Only removing 1350/1501 reversed the gain. The saving fell from +0.05004 to −0.04437.
Of that drop, 0.06867 came from changes in the fits and 0.02575 from changes in the score.
We averaged each contribution over both orders of removal.
On 29 April, removing this example from training changed the saving from +0.01841 to −0.22960.
On 31 March the saving fell from +0.03404 to +0.00754. On 1 April it fell from −0.00381 to −0.00396.
The 19 March forecast stayed the same because we held that date out.

| S01 rows with a partial match | Movement error² | With cue, error² | Mean saving after removal |
|---|---:|---:|---:|
| 3419 / 3514 | 2.675 | 2.521 | +0.03809 |
| 1350 / 1501 | 4.830 | 4.163 | −0.04437 |
| 2102 / 2388 | 0.075 | 0.021 | +0.04549 |
| 2103 / 2389 | 0.441 | 0.275 | +0.03300 |

We removed all four partial matches from scoring alone and saved 0.02190.
We removed them from training alone and lost 0.06395. Removing them from both cost 0.09232.
A disagreement after click five does not establish an error in the cue.

## Timing and sensitivity

We set the example checks in `fad1c1ce` and `bc968a73`.
For 1350/1501, C rose from zero during the earlier window to +2.151 after the opening.
In the earlier window both whales had positive scores. Each B score exceeded all five A scores.
Changing their order could not change the mean. B's pitch reached 76° before and 18° after.
The first two matched seconds contributed +1.188 and +1.299 to C. The last three contributed −0.597, −0.010 and +0.270.

At offsets from −0.5 to +0.5 s, the later C ranged from +1.194 to +2.372.
The two most negative shifts place the transferred decision before A's opening. They test sensitivity alone.

Across the sample, 77 of 133 consecutive intervals overlapped. We counted 102 overlapping pairs in total.
With at least six seconds between decisions, we kept 77 openings. Error rose from 1.116 to 1.153.
The same cue increased error by 2.71% on 19 first openings and 5.37% on 133 full matches.
Deleting each date in table order gave gains of +18.33%, −3.64%, −61.63% and −57.80%.

We found 20 distinct steps with a heading change above 90° in 0.1 s across the 22-second windows.
In 82 outcomes, at least one tag reached 60° absolute pitch.
On the other 55, the cue increased error by 6.68%. This check uses future posture.
Shifting A by half a second gave gains of −2.68% and +1.56% at the earlier and later settings.
For the earlier control, mean C was −0.089 and the future cue raised error by 1.27%.

Separate implementations reproduced the scores, clock checks and influence of the selected opening.
These four dates cannot provide fresh confirmation.
On independent encounters, test for a new turn by B after arrival. Exclude turns in progress before arrival using B's full prior path.
