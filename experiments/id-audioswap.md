# The past rank veto loses 189 of 256 hits at equal roster size

On each of 137 returning clips, compare three rosters retaining
the recorded name against the single roster omitting it. Every
roster contains three names. The [#1802](id-tailgate.md) gate
keeps 256 hits with 22 errors on 411 available trials. The added
audiotwins veto keeps **67 hits and five errors**, while hidden
errors drop from 66 to nine on 137 clips. Refusals with the name
available rise from 133/411 (32.4%) to 339/411 (82.5%). Even
excluding nine warmup clips the drop is 237 to 67 hits.

| Outcome | Gate | Gate plus past veto |
|---|---:|---:|
| Correct available, hidden refused |138|51|
| Correct available, hidden issued |118|16|
| Wrong available, hidden refused |0|3|
| Wrong available, hidden issued |22|2|
| Available refused, hidden issued |58|9|
| Both refused |75|330|
| Clips with correct-only on at least one of three comparisons |64|34|
| Clips with correct-only on all three |37|1|

The first six rows count comparisons. Each hidden decision
recurs three times. The last two count clips.

## What changes with the winner?

On **56 comparisons with the same winner**, cost and member rank
remain fixed and the winner is always wrong. The available rank
wins 21 times, entirely through more negatives at equal numerator.
The original gate issues on both sides 22 times, hidden alone 22
and neither 12. The veto leaves two both, three available alone,
four hidden alone and 47 neither.

On **348 switches to the correct name**, 187 available ranks win
(131 fewer blocking negatives and 56 equal numerators with more
negatives), 69 tie and 92 lose. The gate gets 138 correct-only
and 118 correct with masked issuance. The veto gets 51 and 16.
Seven other comparisons switch between wrong winners. All seven
originally issue only when hidden and all seven become refusals
on both sides.

## Why an apparently common threshold selects names

For a fixed winner, 35–43 available negative clips imply the
.10/3 criterion requires zero negative costs no greater than the
query cost. Every issued rank is 1/(N+1). The script checks exact
equivalence of the added veto to a count rule on every trial.
The earlier best masked rank is 6/11 on February 1, 1/38 on
February 2 and 3, then 1/42. The strict final cutoff admits only
N=43, the 22 examples of 5560 plus 21 of 5703. Only 5561 or
5727 can then win. This mechanism removes all 84 correct 5703
offers across dates, including three withheld during warmup.

| Recorded name | Available comparisons | Hits before / after | Correct-only before / after | Hidden errors per clip before / after |
|---|---:|---:|---:|---:|
|5560|186|89 / 31|27 / 15|34 / 8|
|5561|99|56 / 32|0 / 32|31 / 0|
|5703|84|84 / 0|84 / 0|0 / 0|
|5727|42|27 / 4|27 / 4|1 / 1|

## Other catalogue labels

5130 receives zero offers across four omissions on 16 clips.
On each 2007 channel 9/13 clips get a name under at least one
omission (19/52 offers). The veto keeps 1/13 clips and 1/52
offers, clip 802 labelled 5981 receiving 5727 when 5561 is
omitted. No outsider gets a name under every omission. Channels
reuse recordings. These examples cannot validate general rejection.

[Plan 96a9fbf46](id-audioswap-plan.md) · [Code](id_audioswap.py)
· [Roster decisions](id-audioswap-trials.csv) · [Pairs](id-audioswap-pairs.csv)
· [Clips](id-audioswap-clips.csv) · [Dates and names](id-audioswap-summary.csv)
· [Other labels](id-audioswap-outside.csv)

Run `python3 -IB experiments/id_audioswap.py`.
Uses [January 23 costs and member ranks](id-sequence.csv) from
S01/S07 (Sharma et al., Paradise et al. and DSWP, CC BY 4.0).
Freeze every date before adding forced masked scores from known
labels. The rule assumes earlier catalogue labels are available.
Audio and labels recur across comparisons and prior studies.
