# Can one whale predict the direction of the other's tempo change?

[T-563](https://github.com/DenisSergeevitch/whales2human/pull/563)
· @TeaOwl with Codex · 2026-12-21 · exploratory ·
[plan](../../experiments/sparring-sign-plan.md)

**Inconclusive.** In scene 3, copying the partner got 8 of 13
directions right. Simply reversing the recipient's previous change
got all 13. Scene 8 left just three overlapping forecasts for Ali.
Both rules made the same three correct predictions. We needed ten
per scene, both recipients represented and at least five disagreements
with reversal. Only scene 3 qualified.

[Later timestamp audit](../failed/sparring-raw.md) · [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545) on the same pair and date. Without the plot screen, copying scored 71/157 and 27/49 against 92 and 28 for reversal. The plot counts below stand.

## What the pictures let us test

[Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring) assigned
clicks to Ali and Daren using an array, video and photo identification
on 4 May 2023 off Mauritius. We reuse [T-137's reader](../../experiments/sparring_tempo.py)
on panels 5b, 3b, S3b and S5b. Scenes 3 and 8 are the primary pair.
Scenes 4 and 9 have weaker track assignments. These are two recordings
of the same pair on one day. No fitting or independent holdout.

At a marked click by B, compare the time taken by B's last three gaps
with the three before them. Will the **next** three take longer or less
time than the last three? Copy A's latest such change, or continue or
reverse B's own change. Use the latest A mark at least 100 ms earlier
even after subtracting one column of age, and no more than 600 ms
earlier after adding one column. Require plotted gaps of 50–600 ms.

One column spans 18.84–28.89 ms. If each plotted position is uncertain
by half a column, the difference between successive three-gap spans
can move by two columns because the middle mark counts twice. Abstain
unless both prior differences exceed two columns in magnitude. Set
aside ambiguous outcomes separately. This conditional rounding model
cannot recover hidden marks or bound the full timestamp error.
[Scene 8 changed sign on a timestamp replay of a different score](../failed/sparring-tempo.md).
We could not retrieve the validated table here.

## Where the forecasts went

First exclusion only. History includes missing or out-of-range gaps.
The last two columns split targets with three valid following gaps.

| Scene | Marks | B history | A age | A history | B unclear | A unclear | Missing third | Invalid target | Ambiguous | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 197 | 12 | 20 | 5 | 90 | 40 | 0 | 0 | 17 | 13 |
| 8 | 135 | 12 | 71 | 2 | 35 | 7 | 0 | 0 | 5 | 3 |
| 4 | 216 | 42 | 84 | 16 | 42 | 19 | 1 | 0 | 8 | 4 |
| 9 | 128 | 12 | 36 | 4 | 38 | 17 | 1 | 0 | 12 | 8 |

Hits on the same scored targets. Rotation is the mean hit count over
all nonzero circular shifts of A signs within each recipient and scene,
then summed. It preserves sign runs around the circle but can break
local context. A singleton has no nonzero shift.

| Scene | Copy A for Ali | Copy A for Daren | Reverse B | Continue B | Rotation | Disagree with reversal | Disjoint copy vs reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 6/9 | 2/4 | 13/13 | 0/13 | 6.5/13 | 5 | 5 vs 8 of 8 |
| 8 | 3/3 | 0/0 | 3/3 | 0/3 | 3/3 | 0 | 1 vs 1 of 1 |
| 4 | 0/1 | 2/3 | 4/4 | 0/4 | unavailable | 2 | 1 vs 3 of 3 |
| 9 | 0/3 | 5/5 | 6/8 | 2/8 | 5/8 | 1 | 2 vs 3 of 4 |

Equal primary scene accuracy was 80.77% copying A, 100% reversing,
0% continuing and 75% rotating. Dropping scene 8 leaves 61.54% copying.
We required five percentage points over each alternative in each
primary scene. The weaker scenes averaged 56.25% copying, 87.5%
reversing and 12.5% continuing. Greedy disjoint scoring skips the
next two possible anchors on that recipient after a scored anchor.
Histories, partners and targets can still overlap.

In scene 3 at Ali mark 22, Daren mark 12 indicated shortening by
six columns. Ali had shortened by four and then lengthened by four.
The other misses were Ali 68 and 69 and Daren 24 and 71. In scene 8
Ali 17–19 used only Daren 42 and 43. Adjacent wins share target gaps.

Including all ambiguous outcomes gives outer accuracy bounds of
8–25/30 and 3–8/8 for copying (2–10/12 and 5–17/20 on weaker scenes).
The [post-score check](../../experiments/sparring-sign-check.md)
allows a gain or loss only where rules disagree. The copy minus
reverse hit margins could range from −16 to +6 and −3 to +3
(−5 to +1 and −10 to +8). These bounds ignore shared marks and
need not be jointly attainable. No independent-trial interval applies.

## Why reversal can look unusually good

The same middle span enters the two changes with opposite signs.
Consider the three observed spans in all six orders. If the outer
spans are within two columns of each other, putting them side by
side would fail the resolution screen. In every retained ordering
the middle span must be an extreme. **Reversal is then forced by
selection** given those three values. This uses the outcome and
cannot tell us in advance when a whale will reverse.

That happened on 10/13 and 3/3 scored primary targets (4/4 and 6/8
on the weaker panels). We also removed all partner requirements and
counted reversals among B's resolved triples. The comparison gives
each retained permutation equal weight, ignoring serial dependence.
With all three spans mutually separated, four of six orders reverse.

| Scene | B reversals | Expected count under reordering | Forced | Reversals on mutually separated spans |
| --- | ---: | ---: | ---: | ---: |
| 3 | 31/34 | 28.67 | 18 | 13/16 |
| 8 | 13/24 | 18.67 | 8 | 5/16 |
| 4 | 30/36 | 31.00 | 21 | 9/15 |
| 9 | 14/22 | 19.00 | 13 | 1/9 |

This diagnostic explains why an apparent perfect baseline warrants
caution. Timing helps assign tracks, overlapping pulses and echoes
can obscure marks, and recorder times do not establish arrival at B.
Missing marks cannot establish silence. Repeat on fresh synchronized
tracks with independent source checks, travel times and time precision
sufficient to score small changes without choosing large outcomes.

[Replay](../../experiments/README.md#t-563-sparring-direction).
Codex separately reconstructed the colour channels, used rational
tick scales, checked all scored stem tuples and explicitly rotated
the signs. Counts and the permutation calculation agreed.
