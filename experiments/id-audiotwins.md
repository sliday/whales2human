# Minimum ranks distinguish roster size in the paired mask test

Of 137 later known clips, 109 have the correct lowest cost and
28 would keep the same wrong name after masking. A different
threshold per clip can keep the correct candidate alone only if
its score is strictly preferable. This optimistic bound allows
a threshold chosen with both outcomes in hand.

| Scalar | Strict wins / ties / losses on 109 | Ceiling / 137 | Equal names | Equal dates | Wins on 35 paired offers |
|---|---:|---:|---:|---:|---:|
| Negative rank |79 / 0 / 30|79|69.6%|55.4%|35|
| Roster-scaled rank |79 / 0 / 30|79|69.6%|55.4%|35|
| Member rank |100 / 0 / 9|100|77.7%|68.1%|29|
| Runner-up gap |41 / 0 / 68|41|49.1%|28.2%|0|
| Cost |109 / 0 / 0|109|85.5%|72.5%|35|

Cost ordering follows by construction. Removing the unique winner
replaces its cost by the second smallest. In the 28 other cases
the winner, cost and member rank stay fixed. Its gap widens 21
times and ties seven times. On correct trials the gap compares
second minus first against third minus second. The latter is
larger on all 35 clips with both a correct and a masked #1802
offer. The paired bound cannot establish a common cutoff.

## Chronological rule

Before each date accept a score only if strictly better than
every earlier forced masked winner on the same score. One threshold
applies across all labels and both lists. Withhold on January 26
(nine queries). The original gate in the first row has no warmup.
Columns give intact hits, errors, refusals, masked false assignments,
masked refusals and hits whose masked counterpart is withheld.
Final percentages weight the latter outcome equally over four
names or eight dates, counting refusals as zero.

| Rule | Hit | Error | Held | Mask error | Mask held | Right only | Names | Dates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| #1802 |72|11|54|66|71|37|38.3%|22.5%|
| Raw or scaled rank |75|14|48|18|119|62|48.4%|37.2%|
| Member |50|8|79|19|118|39|24.5%|24.0%|
| Gap |13|4|120|18|119|0|0%|0%|
| Cost |32|4|101|17|120|19|11.2%|16.1%|
| Gate + raw or scaled rank |67|11|59|9|128|63|48.8%|37.9%|
| Gate + member |36|4|97|14|123|30|20.9%|20.2%|
| Gate + gap |5|1|131|9|128|1|0.4%|0.7%|
| Gate + cost |24|1|112|8|129|20|11.6%|16.8%|

On the same 128 post-warmup clips, adding either rank veto keeps
all 67 hits and 11 intact errors while reducing masked errors from
66 to nine. Across 137 the veto refuses 43.1% intact and 93.4%
masked, versus 39.4% and 51.8% originally. Eight remaining masked
errors occur February 1 and one February 3. Five lost hits are
warmup refusals. February 17 still contributes eight intact errors.

## Why this fails as evidence of newcomer detection

[Post hoc denominator audit](id-audiotwins-floors.csv) confirms
[#1802's minimum rank observation](id-tailgate-bound.txt). All
83 intact and 66 masked offers beat every available negative.
Only the denominator varies. Even the largest issued intact
scaled rank 4/57 is smaller than the smallest masked 3/42.
All 35 paired ranks thus separate mechanically. From February 2
the past threshold is 3/38, then 3/42 from February 7. A new
outsider facing the same four candidates would share the intact
rank floor for its winner. The mask experiment changes that floor.
Earlier labelled returns and artificial omissions are required.
No claim of field rejection, independent identity or improvement
on the joint outsider constraints in #1802.

## Replay

[Plan a53aeda3a](id-audiotwins-plan.md) · [Code](id_audiotwins.py)
· [Pairs](id-audiotwins-pairs.csv) · [Bounds](id-audiotwins-bounds.csv)
· [Past cutoffs](id-audiotwins-thresholds.csv) · [Decisions](id-audiotwins-decisions.csv)
· [Summary and refusals by label and date](id-audiotwins-summary.csv)

Run `python3 -IB experiments/id_audiotwins.py`.
Uses the frozen Jan 23 [sequence costs and member ranks](id-sequence.csv)
from S01/S07 (Sharma et al., Paradise et al. and DSWP, CC BY 4.0).
Raw rank is one plus the count of other-label costs no greater
than the query cost, divided by one plus the negative sample size.
Scaled rank multiplies this by the roster size. Lower ranks and
costs, larger member fractions and larger gaps are preferred.
