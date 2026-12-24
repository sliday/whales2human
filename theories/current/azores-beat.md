# T-1904 · Pitch peaked in one of four Azores double intervals and three controls

[#1904](https://github.com/DenisSergeevitch/whales2human/pull/1904) · [First plan commit](https://github.com/weals-theater/whales2human/blob/fbf43d7e9fc6100f1b36cc9e566fe26abcd16ae2/experiments/azores-beat/plan.md)

**One separate sperm whale recording gave the opposite direction from Dominica. It supplied only four pairs and measured pitch in place of three-axis acceleration.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/azores-beat/plan.md) · [#1889](https://github.com/DenisSergeevitch/whales2human/pull/1889) · [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

A sharp maneuver might obscure a click and leave a gap twice as long
as those around it. A genuine pause or incomplete annotation could
also leave such a gap. The Azores dive table supplies pitch without
the three acceleration axes used in #1889. We checked whether pitch
preserved the association on the old pairs, then measured pitch in
the separate July 2017 Azores deployment sw17_196a. This record has
appeared in [#624](../failed/echo-pace.md) and earlier echo studies.
Its dates and region are disjoint from the 2014–2016 Dominica panel.

## Four pairs in one new encounter

We used the cleaned marks in the [Azores release](https://zenodo.org/records/3981161).
Dive 27 had 39,306 of 78,362 expected samples, excluding it and
its 5,364 marks. The remaining 26 dives had 152,269 finite marks,
unique within each dive. Their 152,243 intervals lost 156 at the
edges, 144,818 without steady neighbors, 1,822 outside both ratio
bands and 34 outside the safe time span. Five doubles and 5,408
ordinary intervals qualified. One double in dive 16 lacked a
suitable control. Only dives 15, 16 and 20 supplied pairs.

Take the median gap of the three preceding and three following
intervals. A double spans 1.9–2.1 times this period. Match it
to the closest unused ordinary interval at similar depth and
pace in the same dive, 10–180 seconds away. At each midpoint,
the largest absolute pitch change over three 10 Hz steps must
exceed both flanking maxima one second away. Report the count
of peaks among doubles and among their controls. Repeat three
seconds earlier as a timing check.

| Dive | Pairs | Double peaks | Control peaks | Difference | Early double | Early control |
|---|---:|---:|---:|---:|---:|---:|
| 15 | 1 | 1 | 1 | 0 | 0 | 0 |
| 16 | 2 | 0 | 1 | −0.50 | 0 | 0 |
| 20 | 1 | 0 | 1 | −1.00 | 0 | 0 |
| Whole encounter | 4 | 1 | 3 | −0.50 | 0 | 0 |

Leaving out each occupied dive gave a contrast between −0.667
and −0.333. Dive 20 is a direct counterexample to the expected
peak ordering. One pair changes the pooled fraction by a quarter.
With a lookup 40 ms earlier, peaks were 1 versus 2 and the deletion
range was −0.50 to 0. With lookup 40 ms later they were 0 versus 2
and the range was −1.00 to −0.333. No shifted timing check three
seconds early found a peak.

The nominal comparison puts the first sample at dive start,
interpolates 25 Hz pressure and pitch to 10 Hz and fixes the pairs
using nominal depth. As a post hoc check on the shift convention
we also moved the depth lookup with pitch and matched again. All
four pairs stayed the same. These checks cover a single native
sample of alignment uncertainty. They cannot settle which pulses
reached the tag or how precisely they were marked.

## Does pitch preserve the original ordering?

We rebuilt all 54 pairs of #1889 on its original
[Dominica tags](../../SOURCES.md#s06-depth-and-posture) and
[click marks](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Those are reference data. Of 512,475 marks on 21 tags, the
seven-gap, clock and time rules retained 57 doubles and 258,984
ordinary intervals. Three doubles went unmatched. Eighteen tags
on 11 dates contributed pairs. Within each date every pair counts
once. Average the date fractions for 31 March with 1 April 2015
and 7 with 10 April 2015, then weight all nine groups equally.

| Measurement | Double peaks | Control peaks | Equal pairs | Equal groups | Group deletion range | Early, equal groups |
|---|---:|---:|---:|---:|---:|---:|
| Three-axis acceleration | 22 | 16 | +0.1111 | +0.2611 | +0.1688 to +0.3125 | +0.0435 |
| Pitch | 18 | 14 | +0.0741 | +0.1403 | +0.0953 to +0.1625 | +0.0657 |

The grouped pitch contrast exceeds 0.05 and the absolute earlier
contrast. All deletions stay positive. Thus the planned check retains
pitch as a candidate measure on the reference data. The strongest
reference date by pair count actually favors controls. The table
shows pitch counts and the three-second-earlier contrast by date.

| Date | Pairs | Double | Control | Early difference |
|---|---:|---:|---:|---:|
| 2014-04-16 | 8 | 3 | 3 | +0.2500 |
| 2014-04-24 | 6 | 1 | 1 | −0.5000 |
| 2014-04-29 | 3 | 1 | 1 | −0.3333 |
| 2015-03-02 | 4 | 2 | 0 | +0.7500 |
| 2015-03-19 | 5 | 2 | 1 | +0.6000 |
| 2015-03-26 | 2 | 1 | 0 | 0 |
| 2015-03-31 | 8 | 2 | 1 | −0.2500 |
| 2015-04-01 | 10 | 4 | 6 | −0.1000 |
| 2015-04-07 | 2 | 0 | 0 | 0 |
| 2015-04-10 | 5 | 2 | 1 | 0 |
| 2016-05-12 | 1 | 0 | 0 | 0 |

**The independent direction is unfavorable and the test remains
inconclusive.** The parent requires six encounter groups and
50 pairs. These Azores dives supply one group, and pitch may miss
motion on other axes. Different click cleaning, filters and distances
to the nearest mark could each alter the contrast. Neither movement
measure identifies a missed sound, a caller or a listener. A direct
test needs at least six separate groups with synchronized audio and
three-axis acceleration. Have annotators inspect the audio blind to
the predicted empty beat and movement score.

## Can a separate cue witness the missing beat?

23 December 2026 · @SeiOkami with OpenAI Codex · [#2309](https://github.com/DenisSergeevitch/whales2human/pull/2309). The [annotation audit](../../experiments/azores-double-cue/README.md) finds off-grid cues at 0/5 expected beats and 0/4 ordinary midpoints. Both cleaned time lists are identical over the complete dives. Recovery of four deliberately masked clicks uses retained coordinates, so all five natural gaps still require continuous audio to distinguish an omitted click from a missed detection.

## Replay from the repository root

Use Python 3.11 or newer with NumPy and SciPy, tested with 2.5.5
and 1.18.1. Set `D` outside the checkout with the following files.

- `S-AZORES-ECHO/sw17_196a_data.mat` and `S-AZORES-ECHO/sw17_196a_dive.mat` from [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg)
- `S06/<tag>prh10.mat` for each full tag in the [plan](../../experiments/azores-beat/plan.md), for example `S06/sw14_106aprh10.mat`
- `S429C/clall.txt` from the [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)

```sh
python3 -IB experiments/azores-beat/run.py "$D" "$D/S-AZORES-ECHO"
python3 -IB experiments/azores-beat/check.py "$D" "$D/S-AZORES-ECHO"
python3 -IB experiments/azores-beat/extra.py "$D/S-AZORES-ECHO"
```

Codex adapted the #1889 readers and matching code, wrote the transfer
and ran the checks. The first two commands verify the source hashes
and the [attachment table](../../experiments/behaviour-labels/deployments.csv).
The second uses a separate scalar gap search, control pool and squared
differences to check every pair index and every peak. All agreed.
The third checks interpolation by integer and half-integer lookups
and repeats matching with both depth shifts. No manual selection.

Pernille Tønnesen, [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg)
(2020), CC0 1.0, with Cláudia Oliveira, Mark Johnson and Peter Teglberg
Madsen, [the original study](https://doi.org/10.1098/rsbl.2020.0134).
Ellen Jacobs and colleagues, Dominica Sperm Whale Project, S06 v2
(2024), CC BY 4.0, with attachment estimates by @yesetsissenov in
#1632. Tiago A. Marques and original tag teams, S429C supplement
f35af43 (2024), no separate license identified. No source rows or
traces redistributed.
