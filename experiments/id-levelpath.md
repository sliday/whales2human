# Louder insertions sometimes split, almost never lose recovered share

[Plan](id-levelpath-plan.md) · [All transitions](id-levelpath-steps.csv)
· [Order controls](id-levelpath-order.csv) · [Date omissions](id-levelpath-omissions.csv)

**Only one of 150 plantings showed declining recovered share as more
clicks were detected.** It supplied both reversals in 593 strict
detection increases (0.34%). One decline reached five percentage
points. Removing either its donor date or its host date removed the
entire result. The planned repeatability criterion failed.

More fragmented output was much more common. 23 plantings went
from one qualifying fragment to several on an adjacent increase.
In all 23 transitions recovered share increased. The opposite change
occurred 60 times. These counts describe the number of qualifying
fragments, without a correspondence between fragments at different
levels.

## Matched interventions

A read-only check of [#1857's generation procedure](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon_trains_quality.py#L65-L111)
found the waveform, selected positions, host, scale, taper and
direction fixed within each planting. Every level starts from a
fresh copy of the host and changes the multiplier on the same
multichannel donor cuts. That amplifies background inside each
6 ms before / 20 ms after cut as well. This analysis uses published
outputs only. The original software was not executed.

A detection is credited within 2 ms and 25 degrees of a planted
event. Qualifying tracked fragments must pass a spectral gate and
have at least 70% credited detections. Share is the sum of those
credited detections in qualifying fragments divided by the number
laid, zero without a fragment. It is published to three decimals.
The detector count includes credited clicks outside these fragments.

| Gain step, dB | Detector count up | Share up | Share down | Appeared | Lost | One to several | Several to one |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12 to 15 | 150 | 146 | 0 | 20 | 0 | 13 | 14 |
| 15 to 18 | 150 | 147 | 0 | 1 | 0 | 4 | 21 |
| 18 to 22 | 150 | 146 | 1 | 0 | 0 | 5 | 14 |
| 22 to 26 | 143 | 139 | 1 | 0 | 0 | 1 | 11 |
| Endpoints 12 to 26 | 150 | 147 | 0 | 21 | 0 | 10 | 46 |

The four adjacent steps had seven ties in detection count, no
decreases, and 20 ties in share. Three insertions never qualified.
The longest fragment had an echo flag on four of 750 rows across
three plantings. One flag persisted from 12 to 15 dB, one appeared
when a fragment first qualified and one changed from no to yes
at 22 dB. All three eventually became no. At increasing levels,
the counts for absent / untested / no / yes were 24/66/59/1,
4/24/120/2, 3/3/144/0, 3/2/144/1 and 3/1/146/0.
Untested is a separate state.

## Order and dependence

All 150 paths had nondecreasing detector counts, versus 1.31
expected under all 120 orderings of each planting. For share the
comparison was 149 vs 4.29. An independent count using factorials
of tied groups gave the same expectations. The arbitrary-order
means for one-to-several and several-to-one transitions were both
70.8. For the specific combination of rising detections and falling
share the mean was 0.6 events. That ordering control preserves
dependence between detection and share. It does not randomize the
experiment or provide independent significance tests.

The 150 host recordings span 42 dates. The same 92 source trains
from 66 recordings on 20 donor dates recur. Weighting first by
train, then file, then donor date gave a 0.42% fraction of paths
with any reversal. Equal host-date weighting gave 0.16%, compared
with 0.67% unweighted. The two weightings separately address reuse,
without assuming independent hosts or donors.

## Inspecting the exception after scoring

On host AMAR384.20191003T224618Z, train 14 from
AMAR384.20191102T082618Z gave 124, 136 and 137 credited detections
at 18, 22 and 26 dB, with shares 0.782, 0.690 and 0.683. One
qualifying fragment remained throughout. Its first retained click
was 4.40, 37.25 and 42.13 seconds after the planted onset. The
table cannot identify which clicks changed membership. The same
donor train with 142 planted positions had nondecreasing share
on two other hosts. This comparison does not isolate a cause.

## Reproduction and credit

Credit @yesetsissenov's [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857),
[UNH and JASCO ADEON](https://doi.org/10.25921/0ysj-0c90)
and [Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2).
Use the [train-quality CSV](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/planted.csv).
With that file saved locally, run the standard-library analysis.

```sh
python3 -IB experiments/id_levelpath.py ../inputs/pr1857/trains-planted.csv
```

The script verifies the input SHA-256. The steps table encodes share
in thousandths and includes the separate endpoint comparison. In the
order table raw counts are totals and weighted columns are means per
planting. The omission table drops a date in either role jointly.
These donors were loud, already tracked trains. No conclusion follows
about changes in an animal's real behavior, range or identity.
