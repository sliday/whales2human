# Close pulse spacings are common even across distant median directions

[Plan](id-angularcollision-plan.md) · [Pairs](id-angularcollision-pairs.csv)
· [Rates](id-angularcollision-pair-rates.csv) · [Triples](id-angularcollision-triples.csv)
· [Dates and omissions](id-angularcollision-results.csv)

**123 of 256 overlapping train pairs separated by at least 30° had
pulse spacings within 0.15 ms.** The planned advantage for a nearby
competitor failed. This quantifies coincidences of reported values
on different tracks. It does not measure a false identification rate.
A median direction can change along one path. Track fragmentation,
unresolved reflections and selective measurement remain possible.

## Pair inventory

Use 692 original train rows with #1857 consensus pulse spacings.
All had echo=no. Excluding 30 with positive echo_minutes leaves 662.
Require at least 30 seconds in common after intersecting each train's
span with its spacing measurement span. This does not verify active
clicking throughout that interval. Compute the angle between unit
vectors of median azimuth and elevation within the same recording.

| Angle | Within 0.15 ms | Raw | Balanced | Files | Encounters |
|---|---:|---:|---:|---:|---:|
| ≤15° | 69/117 | 59.0% | 58.7% | 80 | 12 |
| >15° and <30° | 41/94 | 43.6% | 40.4% | 60 | 11 |
| ≥30° | 123/256 | 48.0% | 44.3% | 80 | 11 |

Each bin has different support. For balanced means give equal weight
to pairs in a file, then files within date and site, dates within
encounter, then encounters. Following #1857, chain all dates in
files.csv within site when successive dates differ by at most two days.

## Compare competitors of the same focal row

Within a 30 s three-way overlap, choose the smallest available near
angle then largest far angle before comparing spacing. Of 67 focal
rows, 24 matched both competitors, 18 only near, nine only far and
16 neither. These are dependent rows from 30 files on ten dates.

| Encounter start | Focal rows | Near matches | Far matches | Balanced near minus far, points |
|---|---:|---:|---:|---:|
| BLE 2018-11-29 | 8 | 4 | 1 | +37.5 |
| BLE 2019-02-08 | 6 | 1 | 5 | −55.6 |
| BLE 2019-06-16 | 2 | 2 | 2 | 0.0 |
| BLE 2019-10-03 | 13 | 10 | 10 | −4.2 |
| BLE 2019-10-28 | 36 | 25 | 14 | +28.4 |
| SAV 2020-08-17 | 2 | 0 | 1 | −50.0 |

The largest encounter supplied 36/67 rows. Raw near vs far agreement
was 42/67 vs 33/67. Equal encounter weighting reversed the difference,
53.97% vs 61.28% (−7.31 points). The 95th percentile from 9,999
within-file permutations was +25.25 points, upper-tail fraction
.6274. Each draw shuffles all eligible spacings together within
each recording and keeps the selected triples fixed.

Dropping one encounter gave differences from −16.27 to +2.34 points.
Keeping only four encounters with at least five focal rows gave
+1.54 points. Removing uncertain-tilt rows left two queries in one
file, insufficient for an independent check. A rigid rotation of
both vectors preserves their angle, but the available aggregates
cannot establish stable geometry. Sharing one pulse spacing is
compatible with multiple directions in these data. The test does
not resolve the number of sources.

## Replay

Credit @yesetsissenov's #1857 [train table](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/trains.csv),
[file ledger](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/files.csv)
and [spacing table](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-spacing/spacing.csv),
[UNH and JASCO ADEON](https://doi.org/10.25921/0ysj-0c90)
and [Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2).
Place these three CSVs in ../inputs/pr1857. Use Python 3.11 and
NumPy 2.3.5 from the repository root.

```sh
python3 -IB experiments/id_angularcollision.py ../inputs/pr1857
```

All input digests are checked. Spacings are stored as integer
microseconds. Independent exhaustive enumeration with the haversine
formula recovered the same 67 triples and all match indicators.
