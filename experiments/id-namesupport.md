# Balanced peak splits are poorly supported on the complete catalogue grid

[Plan](id-namesupport-plan.md) · [Coverage](id-namesupport-coverage.txt) · [Mark support](id-namesupport-support.csv) · [Decisions](id-namesupport-decisions.csv) · [Date totals](id-namesupport-summary.csv)

Local exploratory audit. Of 257 complete seconds, 62 had four clean
matches to the leading peaks. On those 62, lag issued seven splits
with four exact partitions. On the full grid it issued **45 splits
with only four verifiable exact partitions**. Thirty-eight lack four
clean references. This is poor support for automatic use. Unmatched
peaks and incomplete annotations do not establish false sources.

## Fixed support and comparison

Reuse [#2296](https://github.com/DenisSergeevitch/whales2human/pull/2296)
top-four peaks and unique nearest matches within 88 frames, excluding
repeated windows and anchors within 441 frames of another. Count
catalogue multiplicities among the four matched peaks. Clip and name
multiplicities agreed on all clean cases. The three classes coexist
on Jan 23, Feb 1, Feb 3 and Feb 7 of 2005. Half of the 48 single-name
controls are on Feb 18, a date with no balanced examples.

From each detected peak, use demeaned raw [-88,353) frames. Compare
the first largest absolute normalized autocorrelation at integer
lags 89..220 against natural log RMS. Split into two pairs only if
the unique best partition reduces summed absolute deviations from
the one-group median by at least 75%. This fixed criterion is
equivalent to twice the central gap divided by the sum of the
outer range and central gap, with zero for constant input.
No training or per-file thresholds. All 257 windows were available.

|Four matched names|Seconds|Components|Lag issued / exact|Log RMS issued / exact|
|---|---:|---:|---:|---:|
|4+0|48|46|2 / 0|2 / 0|
|3+1|8|8|1 / 0|1 / 0|
|2+2|6|6|4 / 4|3 / 1|
|Incomplete|195|128|38 / 0|57 / 0|
|All|257|173|45 / 4|63 / 1|

Lag withheld 212 and log RMS 194, including 55 and 56 on clean
inputs. The two incorrect log RMS partitions of confirmed 2+2
occurred in components 174 and 277. Lag withheld both 232 and
277. Two of its four exact cases share one date and label pair.

|2005 day|Clean / all|Lag issued clean / all|Lag exact|Log RMS issued clean / all|Log RMS exact|
|---|---:|---:|---:|---:|---:|
|Jan 23|15 / 86|1 / 17|1|2 / 22|1|
|Jan 26|1 / 9|0 / 2|0|0 / 2|0|
|Feb 1|8 / 36|2 / 9|2|1 / 14|0|
|Feb 2|0 / 17|0 / 4|0|0 / 6|0|
|Feb 3|5 / 50|2 / 8|0|0 / 12|0|
|Feb 7|6 / 13|1 / 2|1|2 / 2|0|
|Feb 17|3 / 16|0 / 1|0|1 / 2|0|
|Feb 18|24 / 29|1 / 2|0|0 / 2|0|
|Mar 2|0 / 1|0 / 0|0|0 / 1|0|

Few balanced examples, shared dates and acoustically selected
anchors limit interpretation. These are agreements with catalogue
assignments. Neither the number nor identity of animals is verified.

## Replay

Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) via
[id-pooledlag](id-pooledlag-features.csv). Python 3.11.6 with
NumPy 2.3.5 and SoundFile 0.13.1. Put S07 under INPUT. The main
scripts hash-check the frozen tables and audio. The independent
check uses direct products and the sorted-gap identity.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/anchors.csv"
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$a"
for key in peaks decisions
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool-$key.csv" -o "$d/id-namedaypool-$key.csv"
done
python -IB experiments/id_namesupport_coverage.py "$a" "$d" | cmp - experiments/id-namesupport-coverage.txt
python -IB experiments/id_namesupport.py INPUT "$a"
python -IB experiments/id_namesupport_check.py INPUT "$a"
git diff --exit-code -- experiments/id-namesupport-*.csv
```

## Transfer and review volume

[Remote and S04](id-rowquartets.md) used the same rule with lags
measured on each recording's native clock. The lag rule recovered
26/45 balanced partitions on Remote versus 20 for level. On S04,
the corresponding counts were 8/15 and 13. Lag more often split
four matches to a single row in both panels.

[Agreement at equal volume](id-splitagreement.md) required both
rules to propose the same partition. Only 11/130 Remote, 7/109 S04
and 1/16 S07 offers had a verified exact split. Most of the remaining
offers lacked four clean matched marks. Run both individual analyses
before replaying the agreement calculation.
