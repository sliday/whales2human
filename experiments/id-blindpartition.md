# Spectrum recovers 83 of 93 Remote partitions with four marks per track

[T-2163](https://github.com/DenisSergeevitch/whales2human/pull/2163) · [Plan 0061bb576 and verification 2a2f5e26d](id-blindpartition-plan.md) · [Counts and omissions](id-blindpartition-results.txt) · [Decisions](id-blindpartition-decisions.csv)

**Remote passed the planned screen.** Without hints about which
marks came first or which belonged together, the spectral rule
recovered both rows exactly in 83/93 trials. Removing the four-per-row
constraint reduced this to 71/93. Every test still supplies exactly
two rows' worth of selected marks. The method cannot decide whether
a second track actually exists.

| Remote, 4+4 | Order changes /30 | Same order /63 | Balanced accuracy |
|---|---:|---:|---:|
| Spectrum |24|59|78.92%|
| Log RMS level |23|43|66.99%|
| RMS envelope |4|8|14.06%|
| Spectrum 30 ms earlier |3|1|7.54%|
| Regular log intervals |2|10|8.26%|
| Alternating times |0|21|18.84%|

Average within file, then equally across files in each order stratum.
Balanced accuracy averages these two rates. The spectral gain over
level came mostly from ordinary cases (18 paired wins, two losses).
For reversals alone, spectral and level rates were 70.51% and 69.41%
(three wins, two losses). The two timing controls assume alternating
or regular rhythms even though selection can skip intermediate clicks.

## How much information did the group size supply?

Enumerate 35 unordered 4+4 splits or all 127 nonempty two-way splits.
For each split minimize total squared distance to the two centroids.
Use only unit-normalized 3–20 kHz magnitude spectra from shuffled
10 ms demeaned Hann windows. Neither label, timing nor filename enters
the acoustic cost. Evaluate up to swapping group names. Even under
unrestricted sizes the worksheet truth here is always 4+4.

| Remote | 1+7 | 2+6 | 3+5 | 4+4 | Exact | Balanced |
|---|---:|---:|---:|---:|---:|---:|
| Spectrum |4|6|10|73|71|64.14%|
| Level |3|12|20|58|56|52.25%|

With the forced split, mean best-label mark agreement was 96.24%.
Omitting one file or date/undated group at a time left balanced
accuracy between 76.64% and 81.85%. Shifting all cuts −1 and +1 ms
gave 77.67% and 79.42%. Reversing the shuffled input order preserved
every result. A second shuffle and direct centroid calculation
reproduced spectral credits and tie counts. Keeping only the first
unclipped pair per file yielded 77.45% balanced, or 59.80% without
the size constraint.

## S04 and selection

Use [#2161](https://github.com/DenisSergeevitch/whales2human/pull/2161)'s
channel one, 96 kHz Remote and 60 kHz S04, same time-only isolated
doublets, complete-file and cut checks, and worksheet deduplication.
Take the first and last two retained marks per row. Require 50 ms
between early and late sets. Only evaluation sees the grouping and
order change. No Remote case was clipped. Of 60 S04 cases, clipping
removed 40. Spectrum got 20/20 remaining splits (18/20 without size)
but only four were reversals, below ten. Including clipped cases gave
59/60 and 50/60. These familiar recordings lack independently verified
caller identities. Some undated files may share days.

## Replay

Credit Project CETI, DSWP and University of Haifa annotators via
Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) and
[S62R](../SOURCES.md#s62r-remote-codas) list access and terms.
[Date conventions](remote-shortage-checks.md). Python 3.11, NumPy
2.3.5, soundfile 0.13.1 and xlrd 2.0.2.

```sh
set -o pipefail
python3 -IB experiments/id_blindpartition.py ../inputs | cmp - experiments/id-blindpartition-results.txt
git diff --exit-code -- experiments/id-blindpartition-decisions.csv
```
