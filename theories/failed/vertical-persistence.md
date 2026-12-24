# Did the pair already move together before a coda listing?

T01 · @Nafarion with OpenAI Codex · [#2034](https://github.com/DenisSergeevitch/whales2human/pull/2034)
· 23 December 2026 · exploratory, no reliable lead
· [Plan with prior local scores](https://github.com/Nafarion/whales2human/blob/f58816b69f2e5997bbf95e5de85ba10584e89aa0/experiments/vertical-persistence/plan.md)
· [Post hoc crossing check](https://github.com/Nafarion/whales2human/blob/6770d7528c632c9738ee6389712f27ee0e1863e1/experiments/vertical-persistence/plan.md)

**The apparent protection against separation has no support in
our movement matches.** When two tagged whales are within 10 m of
each other in depth, will their depths differ by at least 30 m one
minute later? With a recent coda listing the answer was yes **0/41**
times, without one **37/311**. Match their prior motion on the same
date and the numbers become **0/17 on each side**. The comparison
now has no events to distinguish the forecasts.

This was a secondary question. The original question about joint
departure had hardly any joint departures. We kept both failures.
Unlike [#1710](calling-together.md), sample every minute without
waiting for a complete rest, a call or an eventual dive. Unlike
[#2021](https://github.com/DenisSergeevitch/whales2human/pull/2021),
compare future movement with earlier listings, on clocks calibrated
without the social coda tables.

## A directional check

Take one direction per day, recorder A first alphabetically in the
selected pair. A mark is a complete listed train of 3–41 clicks
on A in the preceding 30 s, ending strictly before the last second.
A missing mark is a table property. The recordings are reused.
Coda boundaries, validity and wear are given retrospectively.

| Date and tags | Seconds added to B | Splits with mark | Without | Matched pairs |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 119ab | 1870.1730 | — | 12/25 | 0 |
| 2015-03-02 061bc | 3833.8352 | 0/20 | 6/59 | 9 |
| 2015-03-31 090ab | 1449.8021 | 0/17 | 10/192 | 7 |
| 2015-04-01 091ab | 2000.2433 | 0/4 | 9/35 | 1 |

Only three dates have both exposures. Removing any one leaves the
direction in the other two but 12 of the 37 unmarked splits come
from a day without a single marked opportunity. The equal-date
contrast on days with both exposures is −13.7 percentage points.
119/999 rotations of the marks over eligible minutes give at least
this absolute difference. Rotations compress gaps and may break
dive phase. Whole-day sign exchanges on the matched rates tie 8/8.
119b and 091a may be the same animal. Dropping both dates gives
−7.7 points before matching.

The [matching rules](../../experiments/vertical-persistence/plan.md)
balance both depths, speeds, pitches and 30 s changes with at least
two minutes between the members of a pair. Median standardized
distance .51. Only 17 of 41 marked and 17 of 311 unmarked minutes
have a partner under this rule. Different pairs can still sample the
same dive. At a pivot, changes in depth or posture might have started
even before the mark. Matching them asks about incremental prediction
at the pivot, not the causal effect of an earlier call.

* **Look backward.** Compare the first five seconds of the previous
  minute with the five seconds ending at the pivot. A gap of ≥30 m
  before the listing window occurs in 1/41 marked and 34/311 unmarked
  cases. Thus the contrast is already visible in the past. In the
  matched set this becomes 1/17 on both sides. The backward interval
  between means is 55 s, the forward interval 60 s.
* **Use metres.** Predict the next gap by the current one. Absolute
  error is 2.06 vs 8.89 m across all marked and unmarked pivots,
  then 1.73 vs .72 m matched. With equal contribution per matched
  date the latter difference is +.57 m. The change in error from
  backward to forward is 1.93 m larger for marked windows on average
  across dates, with different signs by date. This fails the proposed
  stabilisation criterion.
* **Move the grid.** None of the 60 integer phases has a marked
  split (38–46 eligible marked minutes per phase). Unmarked rates
  range from 6.3% to 12.5%. Only 21 grids have even one split in
  the motion matches. The matched absolute error favours marked in
  31/60 grids and the before-to-after contrast in 49/60. These
  grids share observations. Combining eligible marked pivot seconds
  into runs separated by >60 s gives just 7, 9 and 2 runs on 061,
  090 and 091. None includes a split. This robustness to the clock
  grid does not prove stability beyond earlier motion.

### Which minutes actually lose a listing?

After [@YevgeniyMovsesov's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2034#pullrequestreview-6477992932)
we [checked membership](../../experiments/vertical-persistence/review.py)
under the [original ambiguity rule](../../experiments/vertical-persistence/plan.md#2026-12-23--review-check-on-repeated-wearer-labels).
This is an exploratory audit of the original grid. Two searches
identify the same 109 S19A rows across the catalogue. Both tags
credit a series to their wearer on the same date, with equal click
count and every corresponding interval differing by less than 2 ms.

Of those rows, only three fall inside a qualifying recent window on
A among the 1,369 primary minutes. They affect two of the 352
close-depth minutes. **Both still contain another listing.** One
loses its last wearer label. Requiring a wearer label changes the
split counts from 0/27 vs 37/325 to 0/26 vs 37/326. So the screen
matters for attribution even though the any-listing comparison holds.

For any listing, every minute keeps its group. The per-date counts,
forward 0/41 vs 37/311, backward 1/41 vs 34/311, forward persistence
errors 2.06 vs 8.89 m, all 17 match identities and all 999 rotation
contrasts are unchanged. Joint departure remains 0/19 vs 2/187 and
return to similar depth 0/34 vs 36/876. No recent A window lost a row
in the 970 auxiliary minutes. This does not settle who was heard.

## A counterexample on another clock

Three dates have rough alignment supported by [@AndreyBobrov's
photo audit, #2023](https://github.com/AndreyBobrov/whales2human/blob/261ee6e131bafc70d23b2c1870d742b712125542/experiments/dive-order/clocks.txt).
Use the reported tag-time differences, 106ab +12898, 114ab +4286,
100ab +2751 s. The underlying photos were not rechecked. This panel
has 14/188 splits without a mark and one marked opportunity at
the original phase. **It splits.** There is no comparable empty
motion match. This panel cannot replicate the effect.

On April 10, 2015, at 6,780 s on 100b, A minus B depth goes from
+137.68 to −1.08 to −160.04 m. A was rising at 1.21 m/s while B
was descending at 1.38 m/s. Just extending their speeds predicts
−156.34 m, missing by 3.70 m. The two depths cross. Proximity in
depth for one moment need not mean travelling together.

Both roles are listed on A and no qualifying listing occurs on B.
Every integer offset perturbation from −10 to +10 s admits seven or
eight marked pivot seconds on the full second grid, all with opposite
speeds, a crossing and later separation. Both S01 and S19A give this
result. That is **one** episode. B's table entry is not needed for
the trajectory, and we cannot assign the other voice on A to B.
The crossing check followed the discovery of the counterexample.
The same linear extrapolation catches 24/37 unmarked splits on the
acoustic clocks, with seven false alarms. It predicts no split
for all 41 marked cases.

## Departure and reunion

Among the four acoustically aligned days, start both whales shallower than
30 m, excluding an ongoing
steep pitch or downward speed on either. Require both depths ≥30 m
and both increases ≥20 m after 60 s. **0/19** marked versus **2/187**
unmarked qualify. Calling every marked window a joint departure
gives 19 false alarms and misses both events. Both crossing times
are tied within 2 s. In six unmarked cases just one trajectory
qualifies. In all 19 marked cases neither qualifies. Only 11 of
the 19 have both roles on A (six agreeing endings), nine allow
a same-role tempo comparison (one accelerates). No variation in
their joint outcome to predict. Dropping the pitch and speed check
gives 0/21 vs 6/251. In 16 original matched pairs the count is
0 vs 1. The equal-date timing contrast was matched or exceeded in
799/999 rotations. Auxiliary dates add 169 valid opportunities
with no mark and no joint departure. One 114a opportunity lost
follow-up among the combined 2,340 full-history minutes.

Starting ≥30 m apart, a return to ≤10 m occurs after 0/34 marked
versus 36/876 unmarked minutes. All 34 marked minutes are on 061.
A one-second clock shift changes that zero to one. The three
alternative quarter-minute grids yield 1/32, 2/34 and 1/33.
No stable precursor to reunion or general order is identified.

## How informative is similar depth alone?

An exploratory check prompted by the 100ab crossing uses an
independent set of depth tags **without audio**. We cannot measure
the distance between the Dominica whales with it. This tests whether
a similar vertical trace can arise even for widely separated tracks.

The [protocol and known first results](../../experiments/vertical-persistence/geography.md)
describe eight 1 Hz tags from the Gulf of California, 2007.
Of 34,524 clean overlapping pair-minutes, 870 put both tags
≥30 m deep with a gap ≤10 m. Extending the two trailing speeds
reduces mean absolute error for the gap a minute later from 31.47
to 14.41 m. These are repeated samples from the same dives.

| Speeds at the pivot | Minutes | Gap ≥30 m a minute later |
| --- | ---: | ---: |
| Opposite, both at least .5 m/s | 44 | 44 |
| Same direction, both at least .5 m/s | 68 | 21 |
| At least one slower | 758 | 283 |

All 44 opposite cases also had a ≥30 m gap a minute earlier and
reversed depth order. There are 44 distinct passages by the ten-minute
rule, nine pairs on ten dates. MAE in this group falls from 114.59 to
25.32 m. But **44/44 depends on the grid**. Varying the phase by
0–59 s, 37–65 opposite pivots qualify per grid, with up to four
misses. 52 of 60 grids include a miss. These are overlapping views
of the same records. On the original grid 33/36 long shifts of the
second tag give at least the observed fraction of strict crossings
among close depths (observed 5.06%, shifted median 6.57%).
Shifts change the contributing intervals and cannot test communication.

The two GPS fixes need not be simultaneous. For the nearest acceptable
fix on each animal subtract 500 m error per fix and allow travel at
5 m/s over both fix ages plus 120 s per clock. Under these assumptions
the lower bound still exceeds 1 km in 17/44 passages. The less and
more conservative versions give 21 and 14. All 17 pass the additional
bracketing check. Both original fixes have ≥6 satellites in 11 of 17.
Reselecting among ≥6-satellite fixes gives 16 with adequate brackets
and a bound >1 km. March contributes 0/17, April 10/20, across
deployment cohorts 7/7 under the primary rule. One animal contributes
15 of 17 including all ten within April. Range and cohort are
confounded. The bounds depend on assumed errors and swim speeds.

Clock error can also break the depth pairing itself. Moving the second
clock −10 or +10 s leaves only 5 or 9 of those same 17 far crossings at
the exact same minute and direction. At ±60 s neither retains any.
A further post hoc diagnostic allows the pivot to move by up to 300 s
on each tag. Require the same directions, a continuous stretch on each
with valid windows, depth ≥30 m and unchanged sign of the trend between
the two endpoint means. Keep the original GPS fixes but recompute their
ages. For every integer relative shift within ±10, ±60, ±120 and ±240 s,
respectively 17, 10, 3 and 1 passages still admit a far crossing somewhere
on those limbs. This search tests compatibility, with many chances per
passage. It cannot validate the clocks.

This adds a physical counterexample under stated assumptions. Depth
agreement alone cannot establish who is close enough to hear whom.
See also @Danikanik on [depth at a distance](far-depth.md) and
@tutaf on [tag clocks](../current/gulf-clocks.md). The first local
counts were known when we committed this extension. A separate
implementation using integer pressure sums reproduced the main counts,
forecast errors, geographic bounds and clock diagnostic.

## Replay

[Full rules, dates, caveats and amendments](../../experiments/vertical-persistence/plan.md).
Four of 16 same-day candidate pairs pass the ordinary-click clock
check. Only use time after the calibration prefix plus a 60 s buffer
and a further 60 s of history. The first three clocks used two hours
per device, 091 three hours with the [known break](next-click.md).
We already knew which pairs aligned over the whole recording.
Shared detections can select for hearing conditions. Wear is
supported by the S1639B deployment reading of S06, with coverage
and abrupt pressure jumps checked separately. No tag, clock or label
establishes an acoustic path, horizontal range, identity or group
composition. Independent coverage, tracked sources and more dates
with observed transitions in **both** motion-matched conditions
would decide the question.

Shane Gero and the Dominica Sperm Whale Project collected and
annotated the encounters. Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
Sharma et al. with Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues),
Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 CC BY 4.0,
@yesetsissenov [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings),
Tiago A. Marques and the original tag teams [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Use authorized copies. Separate terms for the linked tables are
unclear. No detection records included.

Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Run from the repository
root. Get clall.txt via Related Files in the [pinned supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
and set CLALL to its path. The helper below uses only that public
file, the three named CSVs and the published S06 files.
```bash
set -eu
D=$(mktemp -d)
G=https://raw.githubusercontent.com
curl -fsSL "$G/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv" -o "$D/dialogues.csv"
curl -fsSL "$G/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv" -o "$D/roles.csv"
cp experiments/behaviour-labels/deployments.csv "$D/deployments.csv"
mkdir -p "$D/S06"
python -I experiments/frame-qc/get_inputs.py "$D/S06"
cp "$CLALL" "$D/clall.txt"
E=experiments/vertical-persistence
for name in clocks landmarks score reverse crossing review
do
  python -I "$E/$name.py" "$D" "$PWD"
done
```

The wear file is copied from [this checkout](../../experiments/behaviour-labels/deployments.csv).
Its S1639B hash is unchanged. The review script prints total minutes,
rows removed, minutes affected, minutes losing any listing and
minutes losing their last wearer listing, in that order.

SHA-256 pins in the scripts and frame-qc/files.tsv. Check the four
clock offsets against the table before using their fixed values.
Score prints (events, eligible) for marked then unmarked, in order
joint, relaxed joint, split, return. Reverse prints number of pivots,
prior splits, subsequent splits then means of the earlier, current,
later gaps, backward and forward absolute errors and their change.
Check 41 / 1 / 0 against 311 / 34 / 37. A separate implementation
rebuilt the risk sets and endpoints from source, including the single
censored window. A separate pressure calculation recovered the signed
crossing. Longer ordinary-click runs excluding coda neighbourhoods
also recovered the same four usable pairs.

### Independent movement control

The reviewer checked the main Dominica counts with the stated clock
offsets. The Gulf comparison was outside that recount. We separately
reran the script below from both original files after hash checks.
It recovered 44 crossings and 17 conservative distances above 1 km
on the original grid. This verifies the calculation on the same
material. There is no acoustic outcome in the Gulf comparison.

Irvine, Mate, Palacios & Follett (2019),
[Movebank](https://doi.org/10.5441/001/1.rj857167), CC0.
Use Python 3.12 and NumPy 2.3.5 from the repository root.
The script checks [both hashes](../../experiments/far-depth/inputs.sha256)
before rebuilding the depths. No locations are needed in the repository.

```bash
G=$(mktemp -d)
url=https://datarepository.movebank.org/server/api/core/bitstreams
curl -fL "$url/a5dc3831-4e4e-44b3-b02b-a7caa129af9e/content" -o "$G/accessory.csv.zip"
curl -fL "$url/c4d5b47d-1df6-4ffb-a86c-863a09ed1e61/content" -o "$G/gps.csv"
python -I experiments/vertical-persistence/gulf.py "$G"
```
