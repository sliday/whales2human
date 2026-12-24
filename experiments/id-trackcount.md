# A spectral split often recovers both rows when issued, but misses most pairs

[T-2166](https://github.com/DenisSergeevitch/whales2human/pull/2166) · [Plan 9fc777fd8](id-trackcount-plan.md) · [Counts and omissions](id-trackcount-results.txt) · [Decisions](id-trackcount-decisions.csv)

**Negative against the planned gates.** In Remote only 19.2% of two-row
windows were split correctly, below 25%. In both panels log RMS alone
recovered more pairs than spectral shape. Remote's spectral rule made
fewer false splits than level and also issued fewer splits overall.
The thresholds transfer separately, so these comparisons concern the
specified operating points.

## Seven marks, unknown number of worksheet rows

Only three Remote eight-mark windows came from one row after excluding
reused rows. At seven marks Remote has 97 single, 281 double and 13
higher-order windows, S04 has 92, 198 and 8. In contrast, counting all
overlapping eligible starts gives 123, 1413 and 224 in Remote and 463,
1034 and 140 in S04. We remove 78 repeated Remote timing rows before
selection. No repeated whole channels or analysis cuts were excluded.
Clipping removes 152 S04 windows and none in Remote.

For each set of shuffled marks, maximize the fraction of variance
explained by two centroids over 63 partitions. Input is a 3–20 kHz
unit magnitude spectrum from −2 to +8 ms, log RMS or a spectrum
30 ms earlier. Earlier cuts can include other activity. Each method
must beat the higher 95th percentile on unclipped single-row windows
in the opposite corpus (60 for testing Remote, 97 for S04).
Timing and worksheet labels determine sampling and evaluation.
Neither enters the partition objective.

| Panel | Input | False split / singles | Split / doubles | Exact / doubles | Split / 3+ | Exact / all splits |
|---|---|---:|---:|---:|---:|---:|
| Remote | Spectrum | 1/97 | 55/281 | 54/281 | 0/13 | 54/56 |
| Remote | Level | 3/97 | 82/281 | 76/281 | 1/13 | 76/86 |
| Remote | Earlier | 2/97 | 3/281 | 2/281 | 0/13 | 2/5 |
| S04 | Spectrum | 5/60 | 34/83 | 34/83 | 0/3 | 34/39 |
| S04 | Level | 3/60 | 38/83 | 38/83 | 0/3 | 38/41 |
| S04 | Earlier | 6/60 | 1/83 | 0/83 | 0/3 | 0/7 |

For 1+6, 2+5 and 3+4 respectively, Remote spectrum recovers
2/29, 29/144 and 23/108 versus level 2/29, 38/144 and 36/108.
S04 gives 8/14, 17/47 and 9/22 versus 12/14, 18/47 and 8/22.

## Stress tests

Within file and a 1.2 duration ratio, Remote gives 50 pairs in 15 files.
Spectrum ranks doubles above singles in 37, level in 33 and earlier in 22.
Only 4 matched doubles are recovered exactly by spectrum versus 10 by
level, with 1 versus 3 false splits. S04 gives 28 pairs in 7 files and
20, 26 and 12 rank wins respectively. Spectrum and level both recover
12 doubles with 3 versus 0 false splits. Match IDs are local to panel
and method. The matched subset has limited coverage.

Keeping clipped S04 windows yields 86/198 exact with 9/92 false splits
for spectrum versus 120/198 and 3/92 for level. On the primary sample,
leaving out each file in turn keeps spectral recovery at 15.8–21.3%
in Remote and 38.5–44.4% in S04. It never exceeds level. Remote
date or undated group deletions also leave it behind level. Without
20 May, S04 retains only 3 singles and 2 doubles, including a false
split and one exact recovery. S04 provides little independent date support.

A row is a coda annotation. Two rows can belong to the same animal.
Recording geometry, gain or noise can separate rows. Requiring isolated
marks and using row identities to prevent reuse makes this a conditional
test of grouping, with no estimate of continuous-stream performance,
physical source count or caller identity.

## Replay

Credit Project CETI, DSWP and University of Haifa annotators via
Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) and
[S62R](../SOURCES.md#s62r-remote-codas) list access and terms.
[Date conventions](remote-shortage-checks.md). Use Python 3.11,
NumPy 2.3.5, soundfile 0.13.1 and xlrd 2.0.2 with Remote and S04
under ../inputs. The script checks the source manifests.

```bash
set -o pipefail
python3 -IB experiments/id_trackcount.py ../inputs | cmp - experiments/id-trackcount-results.txt
git diff --exit-code -- experiments/id-trackcount-decisions.csv
```
