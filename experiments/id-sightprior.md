# Prior unit photos lose 42 forced hits despite a gain by day

[Plan 6894a0432](id-sightprior-plan.md) · [Code](id_sightprior.py) · [Photo dates and members](id-sightprior-dates.csv) · [Query cells](id-sightprior-cells.csv) · [Rates and counts](id-sightprior-summary.csv)

The previous photo list fails the planned two-weight test on the
same 2,676 named calls as sightfilter. With equal test dates forced
hits rise from 36.18% to 39.37% of queries, but totals fall from
898 to 856. Same-day photographs overstate the historical result
by 208 hits. Gated answers use the original #2333 radius and require
at least two survivors.

| List | Empty / one / competing | Known template lost | Forced right / wrong | Gated right / wrong |
|---|---:|---:|---:|---:|
| Full | 418 / 315 / 1943 | 0 | 898 / 1360 | 164 / 247 |
| Prior unit date | 529 / 1008 / 1139 | 340 | 856 / 1291 | 87 / 67 |
| Same day | 444 / 532 / 1700 | 3 | 1064 / 1168 | 117 / 205 |

With the prior list 340/1,610 known queries lose their template.
On the 1,066 open queries gated errors fall from 180 to 31.
Of 180 total errors prevented, 176 disappear where fewer than two
candidates remain, alongside 75 of 77 lost hits. On 1,139 still
competitive queries the gate moves from 89 right and 71 wrong to
87 and 67.

## Timing

| Previous photo lag | Calls | Lost templates | Forced hits full → prior | Gated wrong full → prior |
|---|---:|---:|---:|---:|
| No unit history | 295 | 0 | 0 → 0 | 0 → 0 |
| One day | 1028 | 60 | 356 → 358 | 195 → 41 |
| 2–7 days | 767 | 255 | 388 → 322 | 31 → 15 |
| 8–30 days | 456 | 16 | 101 → 128 | 17 → 9 |
| Over 30 days | 130 | 9 | 53 → 48 | 4 → 2 |

All four photo dates more than 30 days back cross calendar years.
Acoustic history crosses years on 943 calls, including many with
recent photos. There forced hits move from 188 to 189. With acoustic
history in the same year they fall from 710 to 667. Calendar years
only approximate field seasons.

Post hoc, March 26, 2015 alone loses 141 forced hits. The March 21
list retains only 5562 among previously enrolled U names and misses
5151. Omitting that test day reverses the total difference to +99
with histories fixed. March 2, 2015 alone removes 138 gated errors.
The previous day retains only 5719 among historical A names while
the test label 5586 is new. These concentrated changes cannot
establish a monotonic effect of lag.

## Availability and circularity

[S01](../SOURCES.md#s01-dominica-dialogues) gives dates without
absolute coda onsets. [S1663B](../SOURCES.md#s1663b-dominica-photographs)
has camera times without ID-release timestamps. The earlier local
sourcetime check also documented conflicting tag clocks. There is
no certified same-day ordering. Each query unit uses the latest
strictly earlier photo date containing a name linked to that unit
by any prior eligible S01 type, without checking target IDs or
falling back when the type-specific list empties. Even this assumes
previous labels were available promptly. Photographed presence can
inform the original catalogue labels. This retrospective replay
on Gero and colleagues' recordings and Konrad and colleagues'
photographs cannot validate real-time identification.

Run `python3 -IB experiments/id_sightprior.py ../inputs`.
