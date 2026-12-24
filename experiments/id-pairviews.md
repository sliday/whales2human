# Agreement broke seven correct choices and fixed none

**Retire the joint correction.** On 61 clips the two proposed rules agreed 28 times, correctly on 16. All seven changes to the earlier classifier moved a correct 5560 choice to 5561. Both evaluation dates lost balanced accuracy.

[Joint plan d1ee1ad74](id-pairviews-plan.md) · [Tempo 9e12b1835](id-pairtiming.md) · [Pulse 17619a6c9](id-pairacoustic.md) · [Changed clips](id-pairviews.txt)

## Two explanations on the same calls

In [#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111), 19 of 28 four-name misses exchanged 5560 and 5561. Nine chose 5703. Here we supply a two-name choice. Train on 22 and 19 clips respectively from 23 January 2005. At clip end compare all later dates containing both labels. This differs from the rotating training dates in [#1414](id-pair.md) and [#1544](id-cepstrum.md). These are reused recordings and catalogue labels that may incorporate acoustic evidence. No independent localization, unknown caller rejection or recipient prediction.

Use [#1802](id-tailgate.md) median costs for these two names. Replace the winner only if the two new choices agree. Each date weights recall equally over the two names. The mean gives each date equal weight. The last column counts individual hits.

| Rule | Feb 3 (45) | Feb 17 (16) | Mean | Hits /61 |
|---|---:|---:|---:|---:|
|Original lag plus two profiles|73.12%|79.17%|76.14%|44|
|Relative gaps plus tempo|50.00%|62.50%|56.25%|29|
|Weaker of two profile similarities|62.06%|66.67%|64.36%|36|
|Joint correction|66.60%|62.50%|64.55%|37|

Adding tempo to relative gaps left the score unchanged. The resulting rule chose 5561 on 58 of 61 clips. Taking the weaker similarity lost to the mean of the two similarities (66.44%). The rules share recordings and may share errors. Agreement alone is a poor confidence test here.

## Does the coda type explain the higher score?

After seeing 91.83% with type 1+1+3 we [held targets constant](id-pairviews-type-plan.md) and varied the original classifier's reference pool. [Counts and reference deletions](id-pairviews-type.txt).

On the same 33 targets, all reference types already scored 87.66%. Using only the 17 matching references broke two correct choices on February 3 and fixed two on February 17. Equal weighting explains how the mean rose with unchanged hit count. Removing both sides of shared audio left 15 targets and eight references. Both scored 90%, with just one example of 5561 on February 17. Matching when possible and falling back to all references otherwise gave 78.14% across 61 targets versus 76.14% originally. After overlap removal this fell to 73.54% versus 75.43%. Type is supplied by the catalogue. The two dates cannot establish transfer.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0. Use the committed derived tables or the [#1754 input replay](id-pooledlag.md#replay) and [frame extraction](id-pairtiming.md). Two Codex agents implemented the component tests separately. The NumPy check recomputes all 61 choices per method against their votes and the original cost table. Tested on Python 3.11 and NumPy 2.3.5.

~~~sh
python3 -IB experiments/id_pairtiming.py | cmp - experiments/id-pairtiming.txt
python3 -IB experiments/id_pairacoustic.py | cmp - experiments/id-pairacoustic-results.txt
python3 -IB experiments/id_pairviews.py | cmp - experiments/id-pairviews.txt
python3 -IB experiments/id_pairviews_type.py | cmp - experiments/id-pairviews-type.txt
~~~
