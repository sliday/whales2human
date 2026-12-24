# T-2148. A second track does not improve partial naming at equal coverage

[Plan 970ee0cc2 and a489f3f4d](id-partialpair-plan.md) · [Results](id-partialpair-results.txt) · [Decisions](id-partialpair-decisions.csv)

**Failed.** With one of two simultaneous tracks enrolled, success
requires naming it correctly and leaving the other unnamed. The
same-reference veto achieved 52.36% averaged equally across six
held days versus 52.46% by distance and 54.69% by runner-up margin.
The veto assigned a name to 37/144 missing tracks (25.69%) and,
when neither was enrolled, 14/48 (29.17%). Both exceeded the 10%
limit. Repeated masks of 24 pairs supply these trials.

## What changes at the same answer count?

Use the [#1511](id-coincident.md) median integer-peak lag for each
name over all clips on other dates. For every three-name subset of
five reference labels, each track proposes the unique closest name
within 4.41 samples. The veto keeps a proposal only if the other
track is farther from the same reference. No true names or number
enrolled are passed to this decision. The ten rosters produce six
trials with one known, three with both and one with neither per pair.

| Method with one enrolled | Hit | Wrong enrolled | Withheld enrolled | Absent issued | Exact / 144 | Equal-day exact |
|---|---:|---:|---:|---:|---:|---:|
| Independent |125|6|13|85|49|32.08%|
| Veto |116|6|22|37|88|52.36%|
| Distance |118.25|6|19.75|35.55|88.38|52.46%|
| Margin |122|6|16|31.80|93.20|54.69%|
| Resolve duplicate names then distance |116|6|22|37|88|52.36%|

The last three controls retain the same 279 issues as the veto
across all availability counts, matching separately by date and roster.
Distance favors smaller gaps to the winning reference. Margin favors
larger distance to runner-up minus winner distance, then smaller
winner distance. The last control resolves identical proposals in
favor of the closer track and drops both on a tie. Outcomes are
expectations for uniform boundary ties. When both tracks fall in
a tie of size t with k slots, the chance of both issues is
k(k−1)/(t(t−1)). The one-known comparison alone has 159 veto issues
versus 159.8 expected from distance. In a [secondary check](id-partialpair-control-plan.md)
matching additionally on true availability, exact rates were 52.36%
versus 52.91% and 55.14% for margin. That extra quota uses truth
and cannot serve as a live decision. [Full diagnostics](id-partialpair-control.txt).

The primary difference from distance ranged from −0.65 to +0.53
percentage points under day deletion. Four days tied. All 37 false
assignments arose with 5560 (22/63) or 5561 (15/42) absent. None
occurred on 5130 (0/30) or 5727 (0/9). There were no 5703 targets.
With two enrolled names the veto got 43/72 pairs entirely correct,
100 correct individual assignments, six wrong and 38 withheld.
Distance got 43/72 with 103 correct and three wrong. With neither,
the veto correctly withheld both in 10/24 pairs.

## Dependence and earlier days

The supplied 24 same-type pairs have positive matched-span overlap,
different catalog IDs and 48 distinct clips. As in #1511, require a
unique shift and exact PCM over the entire intersection of at least
2205 samples. Delete marks within 441 samples inclusive of any
opposite mark and require four survivors per track. Recompute mean
absolute normalized autocorrelation lag at 89–220 samples over
441-sample windows starting 88 samples before each surviving mark.
All 226 retained windows were unique among the 1,275 original marks
by [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144).
Each pair belongs to a different connected clock component. No
component spans dates. One pair per component and the median of
component medians per reference name gave 55.14% versus 55.24%
for distance, with the same 37 false assignments.

With strictly earlier references and the entire available roster,
five January 23 pairs had no history. The eight trials with only
one enrolled name all came from February 1 with 5130 missing.
Every rule got seven exactly right, misnamed one enrolled track
and left all eight absent tracks unnamed. Among 11 pairs with both
known, the veto got six entirely right versus seven before filtering.
There was no natural neither-known comparison with training support.
One day with a single absent identity cannot establish transfer.
Selection uses supplied tracks and acoustically informed catalog
labels. More simultaneous encounters with independently localized
unlisted callers would be needed to test useful partial naming.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Scoring uses Python 3.11 standard library with [pair inputs](id-partialpair-input.csv)
and [#1754 references](id-pooledlag-features.csv). Optional first
command rebuilds pair inputs using [#1399 inputs](id-pulse.md#replay),
NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. Supply the directory
containing the pinned [anchor CSV](https://github.com/alitsvin/whales2human/blob/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments/id-sharedmarks-anchors.csv).

```sh
python3 -IB -W ignore::FutureWarning experiments/id_partialpair_raw.py ../inputs ../research-id-sharedmarks/experiments
python3 -IB experiments/id_partialpair.py > ../partial.txt
cmp ../partial.txt experiments/id-partialpair-results.txt
python3 -IB experiments/id_partialpair_control.py > ../strata.txt
cmp ../strata.txt experiments/id-partialpair-control.txt
git diff --exit-code -- 'experiments/id-partialpair*.csv'
```
