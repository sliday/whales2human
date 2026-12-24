# Only one U 5R1 date pair tests three candidates

[Plan 2fbf54259](id-pairthird-plan.md) · [Code](id_pairthird.py) ·
[Counts by name and cell](id-pairthird-cells.csv) · [Scores and omissions](id-pairthird-summary.csv)

On 2010-02-01 → 2010-02-11, keeping all three earlier U 5R1 names
drops balanced shape accuracy from **78.82% to 61.81%** on the
same 51 later calls. Duration reaches 32.34%. Removing either date
or any ID leaves no three-name test in this stratum. All three
names return. The three binary comparisons reuse each target twice.

| Label | Forced shape hits / calls | #2333 right | Wrong | Refused |
|---|---:|---:|---:|---:|
| 5562 | 23/23 | 20 | 0 | 3 |
| 6035 | 5/12 | 1 | 2 | 9 |
| 6058 | 7/16 | 1 | 3 | 12 |
| Total | 35/51 | 22 | 5 | 24 |

Duration gating keeps 12 hits and 15 errors. With shape, 20 of
22 hits come from 5562. Across the original eight U 5R1 binary cells
including unchanged comparisons, forced shape goes from 88.87% to
85.47%. Across all 42 pairblind cells it goes from 63.00% to 58.31%
and duration from 55.21% to 47.74%. On the 27 cells actually expanded,
shape drops from 59.64% to 51.10%.

## Remove the requirement that both labels return

Keep all later named queries once per earlier roster with at least
two names. Score each later name equally in a cell, cells equally
within later date and dates equally. Gate counts below are unweighted
exposures to different rosters. A call may be known to one and
missing from another. Forced choices always err on missing names.

| Panel | Cells | Calls | Exposures | Forced shape / duration | Shape right / wrong / refused | Duration right / wrong / refused |
|---|---:|---:|---:|---:|---:|---:|
| U 5R1 | 7 | 105 | 223 | 53.54% / 27.93% | 108 / 24 / 91 | 60 / 71 / 92 |
| U 5R1 known | 6 | 96 | 184 | 88.17% / 45.93% | 108 / 5 / 71 | 60 / 61 / 63 |
| U 5R1 missing | 5 | 21 | 39 | 0 / 0 | 0 / 19 / 20 | 0 / 10 / 29 |
| All | 162 | 907 | 2477 | 36.05% / 32.89% | 271 / 238 / 1968 | 382 / 672 / 1423 |
| All missing | 92 | 395 | 785 | 0 / 0 | 0 / 93 / 692 | 0 / 242 / 543 |
| Three or more | 42 | 486 | 873 | 31.47% / 35.81% | 81 / 103 / 689 | 129 / 226 / 518 |

Every U 5R1 missing exposure is 6035 against two candidates.
Only three are on its raw first date, with one wrong offer per
method. Across all types the first-date subset has 32 calls and
57 exposures, seven shape and 19 duration false offers.

The overall forced shape lead spans +1.04 to +6.37 points after
single date omissions and +0.43 to +6.04 after ID removal and
refitting. With at least three candidates the ranges are −5.95 to
−1.86 and −6.57 to +11.76. Larger rosters change the panel as well.
Only the within-cell comparison isolates adding competitors.

These [S24G](../SOURCES.md#s24g-identity-cues) catalogue labels from
Gero and colleagues supply unit, type and click count. Reused calls
and dates do not validate physical attribution. Blank scores mean
no eligible comparisons or no binary baseline.

Run `python3 -IB experiments/id_pairthird.py ../inputs`.
