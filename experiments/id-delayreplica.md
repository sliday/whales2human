# Delay and level often leave different peak pairs unresolved

[Plan c8b297c04](id-delayreplica-plan.md) · [Coverage](id-delayreplica-coverage.txt) · [Locked pairs 72211ce8a](id-delayreplica-pairs.csv) · [Scores](id-delayreplica-scores.csv) · [Date omissions](id-delayreplica-results.txt)

**No stable delay advantage.** At similar channel 3 level, channel 3/4
delay assigned nearby peaks to the correct channel 1/2 groups whenever
it resolved the order. It tied on 11 of 19 pairs in the original panel
and 18 of 33 in the [pilot replay](id-delayreplicate.md). Level also
made zero outright reversals. The difference comes entirely from ties.

| Panel | Pairs | Both right | Delay alone right | Level alone right | Both tied |
|---|---:|---:|---:|---:|---:|
| Original | 19 | 4 | 4 | 3 | 8 |
| Pilot | 33 | 9 | 6 | 10 | 8 |

## Matched comparison

On each date match opposite channel 1/2 groups in the late 7.5 s half,
30–1000 ms apart and within 3 dB RMS on channel 3. Maximize the number
of pairs without reusing peaks and then minimize summed time distance.
An independent maximum bipartite matching checks cardinality. This
retains 38/183 late marks on four of five original dates and 66/140 on
three of four pilot dates. December 9 and June 12 respectively have
no eligible edges. No delay or credit on the second pair entered matching.

Assign one peak to each group by minimizing total absolute distance to
early group medians, separately for delay and log RMS. Equal costs to
1e-12 earn half credit. Two peaks on the same side of both medians
can tie even with distinct values. Also replay the individual choices
without imposing one of each group. All individual credits match the
input tables. Average within dates and then over dates equally.

| Date | Pairs | Delay order | Level order | Individual delay | Individual level |
|---|---:|---:|---:|---:|---:|
| 2019-04-15 | 5 | 50% | 70% | 50% | 70% |
| 2020-06-20 | 6 | 58.33% | 50% | 58.33% | 50% |
| 2020-07-03 | 5 | 90% | 90% | 90% | 70% |
| 2020-07-04 | 3 | 100% | 66.67% | 100% | 50% |
| **Original mean** | **19** | **74.58%** | **69.17%** | **74.58%** | **60.00%** |
| 2019-01-31 | 7 | 92.86% | 92.86% | 92.86% | 50% |
| 2019-04-10 | 19 | 73.68% | 73.68% | 73.68% | 65.79% |
| 2020-06-16 | 7 | 50% | 78.57% | 50% | 71.43% |
| **Pilot mean** | **33** | **72.18%** | **81.70%** | **72.18%** | **62.41%** |

Removing July 4 reverses the original order comparison to 66.11% vs
70%. Removing both July dates leaves 54.17% vs 60% on both scores.
The pilot level advantage on ordering disappears when June 16 is
omitted. Individual pilot delay falls behind level without January 31.
Both panels fail the planned stability criterion.

Exchanging peak labels independently within each pair gives upper
tails for delay of 0.00391 and 0.000031, respectively. Using the same
flips for both methods gives 0.297 and 0.957 for the advantage over
level. These are descriptive exchange references. Peaks share recordings,
trains, filters and early templates. Group selection and matching also
condition on the signals. Similar levels can still differ by up to 3 dB.
These comparisons cannot isolate delay from received level, reflections
or array geometry. They concern acoustic consistency given event times
and known group composition, with no verified animal labels.

## Replay

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
via University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Reuse the [#2187 marks](https://github.com/alitsvin/whales2human/blob/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck-marks.csv)
from the peak condition of [#2189](https://github.com/DenisSergeevitch/whales2human/pull/2189)
and the [separate pilot marks](id-delayreplicate-marks.csv).
Both inputs are SHA-256 checked. Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1.
From the repository root with
the pilot replay alongside these files, run the following.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments/id-channelcheck-marks.csv" -o "$tmp/id-channelcheck-marks.csv"
set -- "$tmp/id-channelcheck-marks.csv" experiments/id-delayreplicate-marks.csv
python3 -IB experiments/id_delayreplica.py "$@" | cmp - experiments/id-delayreplica-coverage.txt
git diff --exit-code -- experiments/id-delayreplica-pairs.csv
python3 -IB experiments/id_delayreplica_score.py "$@" | cmp - experiments/id-delayreplica-results.txt
git diff --exit-code -- experiments/id-delayreplica-scores.csv
```

## What happens to tied pairs?

[Fractional delays](id-delayties.md) increased both panel means,
but reversing the fractional correction produced the same original
mean. In [permutations](id-delayplacebo.md) the gains exceeded
the 95th percentile on each full panel. Removing April 15 erased
the original gain. [Moving the window](id-delayjitter.md) changed
one of 104 pair scores. Robustness to window placement does not
resolve the dependence on recording date.

### Preparing the original panel for the supplements

For the optional waveform replays, follow the [pilot audio instructions](id-delayreplicate.md)
and fetch the original marks, manifest and five marked prefixes
with the commands below. The destination paths match the commands
in the three supplements. Run from the repository root in a fresh
workspace.

```bash
set -eo pipefail
out=../research-id-channelcheck/experiments
mkdir -p "$out" ../inputs/channelcheck
src=https://raw.githubusercontent.com/alitsvin/whales2human/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments
for table in id-channelcheck-marks.csv id-channelcheck-prefixes.sha256 id-channelcheck-results.txt; do
  curl -fsSL "$src/$table" -o "$out/$table"
done
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
tail -n +2 "$out/id-channelcheck-marks.csv" | cut -d, -f1 | sort -u |
while read -r name; do
  device=$(printf '%s' "$name" | cut -c1-7 | tr '[:upper:]' '[:lower:]')
  curl -fsSL --range 0-1048575 --max-filesize 1048576 \
    "$base/adeon_ble_${device}.1-2-3-4.16/audio/$name" \
    -o "../inputs/channelcheck/$name.prefix"
done
```

## Rejection beyond the two groups

The [outside-range audit](id-delayreject.md) found 21 matched
events on just two original dates and two on one pilot date.
Neither panel met the three-date requirement. No rejection
threshold was estimated for these additional groups.
