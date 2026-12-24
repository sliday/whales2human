# Which apparent pauses survived a fourth microphone?

[T-1045](../theories/current/missed-click.md) · [Forecast](../theories/failed/path-profile-breaks.md)
· [Plan and amendments](missed-click-plan.md) · [Table replay](README.md#missed-clicks-on-the-bottom-array)
· [All supported and paired cases from audio](README.md#replay-all-supported-and-paired-restorations)

## Sensitivity to files, dates and receivers

We kept all 86 [test files](missed-click-sample.txt), including
files with no regular histories. The primary result uses A1, A2
and A3. In each row count returns on all eligible local B paths.
A *pause* lasts at least 1.6 periods. *Restored* requires one peak
and a successful replay. *Supported* also requires an extra receiver.
Parentheses give the number of UTC dates with support.

| Recordings used | Files / dates | Returns | Pauses | Restored | Supported | Excess (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full primary test | 86 / 35 | 3,986 | 381 | 101 | 11 (8) | +.014425 [.005822, .024604] |
| Omit #411 files | 61 / 35 | 2,796 | 273 | 78 | 8 (5) | +.012533 [.003819, .023908] |
| Omit #411 dates | 24 / 10 | 1,526 | 143 | 47 | 7 (4) | +.034414 [.011565, .060787] |
| Omit five early files | 81 / 35 | 3,502 | 323 | 83 | 9 (7) | +.012704 [.004183, .022876] |
| Omit four early dates | 73 / 31 | 2,652 | 237 | 68 | 6 (6) | +.010793 [.003391, .019283] |
| Omit #411 and #1064 files | 55 / 35 | 2,214 | 213 | 58 | 6 (4) | +.010302 [.001760, .021152] |
| B3/B1/B2 on the same recordings | 86 / 35 | 1,227 | 139 | 26 | 2 (1) | +.006642 [−.005595, .026905] |

For each date with pauses, subtract the displaced hits divided by
20 from the supported count, then divide by **all pauses** that
day. Average the fractions across dates. The interval resamples
dates 10,000 times. The full primary difference of .014425 is
1.44 percentage points. All omissions leave support on at least
three dates and a positive lower bound. Some leave few busy dates.
The second receiver group fails both checks.

The [overlap and processing log](missed-click-plan.md#input-audit-before-inspecting-the-new-outcomes)
lists five recordings processed before committing the input hashes.
Their ten reports matched on replay. [#411](https://github.com/DenisSergeevitch/whales2human/pull/411)
shares 25 files at 22:00 in December and January. Dropping these
whole dates leaves only November. [#1064](https://github.com/DenisSergeevitch/whales2human/pull/1064)
shares six more files and overlaps 25 dates. The exclusions test
reuse within one deployment. Animals and encounters can recur.

### What happens to the paired forecast?

A positive saving means lower Brier loss after adding A's change
in pulse shape to B's prior history and activity. We saw no
corroborated restorations on paired trials in either view. Raw
and corroboration-based scores are identical in every row.

| Recordings used | Issued | Scored | Flagged | Scoring dates | Mean saving (95% date interval) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full primary test | 210 | 164 | 39 | 16 | −.007937 [−.018257, +.002017] |
| Omit #411 files | 157 | 124 | 28 | 14 | −.005013 [−.016657, +.006200] |
| Omit #411 dates | 97 | 80 | 13 | 7 | −.004550 [−.011929, +.000603] |
| Omit five early files | 196 | 152 | 36 | 14 | −.009882 [−.021178, +.001037] |
| Omit four early dates | 148 | 115 | 26 | 12 | −.011887 [−.024250, +.000331] |
| Omit #411 and #1064 files | 135 | 110 | 24 | 12 | −.010171 [−.021216, −.000459] |
| B3/B1/B2 on the same recordings | 30 | 24 | 6 | 6 | +.038519 [−.009815, +.086852] |

Only the first row determines the verdict. In particular, the last
row falls short of the required 40 scores and ten flags. The two
views share dates and waveforms. Never add their counts.

## The eleven corroborated returns

Each line is one primary case. Match the UTC file start and B4
tick to the [trials](missed-trials.csv) and [receiver checks](missed-witnesses.csv).
Times after the tick column are in ms. The previous period is the
median of three gaps. The neighbor's time is relative to the
suppressed peak on that channel. The extra receiver's residual is
observed minus predicted. The last column gives the smallest maximum
clock shift on the grid that fits all six pulses on at least one
supporting set of four microphones. Zero means a nominal fit.

| File UTC | B4 tick | Period | Gap | Restored | Neighbor | Extra receiver residual | Clock shift |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| 2023-11-25 22:00 | 9202866 | 788.12 | 1571.04 | 799.20 | A3 −20.44 | B1 +0.18 | 2 |
| 2023-11-26 02:00 | 16119410 | 836.76 | 1602.92 | 813.98 | A2 +19.84 | B1 −0.46 | 0 |
| 2023-11-26 02:00 | 17374275 | 766.94 | 1470.16 | 731.26 | A1 −12.80 | B3 +0.06 | 0 |
| 2023-11-26 02:00 | 18740502 | 1106.02 | 1983.94 | 1012.10 | A1 −11.30 | B3 −0.18 | 6 |
| 2023-11-29 02:00 | 24433013 | 715.38 | 1425.78 | 725.22 | A2 +5.76 | C −0.28 | 0 |
| 2023-11-30 04:10 | 28904334 | 611.62 | 1808.48 | 606.04 | A1 +5.46 | C +0.18 | 7 |
| 2023-11-30 04:10 | 29494328 | 524.84 | 1222.44 | 583.20 | A3 −6.40 | C +0.10 | 7 |
| 2023-12-06 22:00 | 7290741 | 632.18 | 1839.98 | 636.90 | A1 +18.30 | B3 −0.06 | 0 |
| 2023-12-08 22:00 | 14844916 | 740.44 | 1441.22 | 731.66 | A1 +24.34 | B3 −0.30 | 0 |
| 2023-12-14 22:00 | 5642855 | 466.48 | 901.46 | 441.50 | A3 +24.82 | C +0.16 | 0 |
| 2023-12-25 02:00 | 12939645 | 466.54 | 930.68 | 481.88 | A3 +7.22 | B1 +0.08 B2 +0.04 B3 +0.12 C −0.02 | 0 |

Of 404 receiver probes on the 101 restorations, 361 gave no offset,
six lacked edge coverage and four had multiple offsets. The remaining
33 unique offsets covered 21 restorations on nine dates. Fourteen
receiver hits yielded the eleven cases above. Only one case had
support from more than one extra receiver. In the 90 unsupported
cases, 80 had no usable offset and ten failed despite an alignment.

For example, the 25 November return at tick 9202866 passes the
timing rule. B1 has a peak 0.18 ms late. Its waveform correlation of .6827
fails the tighter check and the six pulses do not fit the nominal
geometry. A match on an extra sensor alone cannot distinguish a
direct pulse from a reflection.

## Four paired restorations

All four lacked the forecast flag. Two had the stronger peak on
A's next triple. None passed the separate microphone check. The
other nine paired pauses had no earlier waveform candidate.

| File UTC | B4 tick | Period | Gap | Restored | Neighbor | On A? | Extra receiver check |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 2023-11-25 22:00 | 9419912 | 684.46 | 1354.04 | 678.32 | A3 +8.18 | Yes | C had two peaks and a +40 ms veto |
| 2023-11-29 22:00 | 24502704 | 852.08 | 1674.02 | 830.88 | A3 +4.32 | No | No alignment |
| 2023-11-30 04:10 | 25125504 | 557.18 | 1011.86 | 506.06 | A2 +16.98 | Yes | No alignment |
| 2023-12-08 22:00 | 14799622 | 755.18 | 1391.94 | 702.74 | A3 −5.44 | No | B1 had one peak but −40, +20 and +40 ms vetoes |

## Every primary date

All 860 minutes contribute to the file count. The columns through
*Supported* cover all B paths. *Issued* onwards require a separate
eligible A. A dash means no forecast could be scored that day.
Dates with no pauses stay in the file ledger but supply no recovery
fraction. Compare the [file totals](missed-files.csv) and the
[scorer](missed_scores.py).

| Date UTC | Files | Returns | Pauses | Restored | Supported | Issued | Scored | Flags | Breaks | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-11-21 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-11-22 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-11-23 | 2 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-11-24 | 2 | 30 | 6 | 0 | 0 | 1 | 1 | 0 | 0 | +0.000000 |
| 2023-11-25 | 2 | 297 | 21 | 7 | 1 | 56 | 45 | 7 | 14 | +0.004222 |
| 2023-11-26 | 4 | 326 | 31 | 7 | 3 | 20 | 17 | 4 | 4 | −0.004706 |
| 2023-11-27 | 3 | 150 | 18 | 6 | 0 | 1 | 1 | 0 | 0 | +0.000000 |
| 2023-11-28 | 2 | 156 | 11 | 5 | 0 | 2 | 2 | 1 | 0 | −0.025000 |
| 2023-11-29 | 2 | 246 | 18 | 7 | 1 | 13 | 11 | 1 | 1 | −0.006364 |
| 2023-11-30 | 3 | 317 | 38 | 15 | 2 | 4 | 3 | 0 | 1 | +0.000000 |
| 2023-12-02 | 2 | 57 | 5 | 2 | 0 | 1 | 1 | 1 | 0 | −0.050000 |
| 2023-12-03 | 3 | 541 | 57 | 5 | 0 | 37 | 28 | 9 | 15 | +0.020357 |
| 2023-12-04 | 2 | 6 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-05 | 2 | 25 | 7 | 3 | 0 | 2 | 2 | 1 | 0 | −0.035000 |
| 2023-12-06 | 2 | 168 | 12 | 2 | 1 | 5 | 4 | 3 | 1 | −0.037500 |
| 2023-12-08 | 2 | 287 | 44 | 9 | 1 | 28 | 25 | 4 | 5 | −0.008000 |
| 2023-12-09 | 2 | 116 | 6 | 1 | 0 | 1 | 0 | 0 | 0 | — |
| 2023-12-10 | 3 | 33 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-11 | 5 | 73 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-12 | 2 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-13 | 2 | 26 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | — |
| 2023-12-14 | 4 | 311 | 28 | 10 | 1 | 14 | 6 | 2 | 2 | +0.010000 |
| 2023-12-25 | 2 | 206 | 25 | 8 | 1 | 5 | 3 | 0 | 1 | +0.000000 |
| 2023-12-26 | 2 | 206 | 16 | 6 | 0 | 17 | 13 | 5 | 7 | +0.030000 |
| 2023-12-27 | 2 | 43 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-28 | 4 | 109 | 7 | 2 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-30 | 2 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2023-12-31 | 2 | 48 | 4 | 1 | 0 | 0 | 0 | 0 | 0 | — |
| 2024-01-03 | 2 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2024-01-05 | 3 | 40 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | — |
| 2024-01-06 | 2 | 45 | 4 | 1 | 0 | 0 | 0 | 0 | 0 | — |
| 2024-01-07 | 2 | 27 | 6 | 3 | 0 | 0 | 0 | 0 | 0 | — |
| 2024-01-08 | 4 | 54 | 4 | 0 | 0 | 2 | 2 | 1 | 0 | −0.025000 |
| 2024-01-09 | 2 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2024-01-10 | 2 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | — |

The [file ledger](missed-files.csv) includes 11 files with no regular
B history, 16 with no scored return, 35 with no pause, 62 with no
issued pair, 65 with no scored pair and 78 with no corroboration.
These counts overlap. Of 4,816 regular histories, 4,480 lacked
an eligible A and 126 reused a query. Of 210 issued pairs, 45 had
no tracked return and one returned early.

## Second receiver group

B3/B1/B2 produced 1,472 regular histories. There were 199 missing
and 46 early returns. Of 1,227 scored, 139 were pauses on 14 dates.
The corresponding counts of files with no regular history, scored
return, pause, pair, scored pair or corroboration were 57, 59, 65,
78, 80 and 85. Of 26 restorations, ten had an alignment and two had
a supporting receiver. Displaced times passed 12/520 times.

Both matches came from 25 November at 22:00 and passed the tighter
waveform and timing check. At tick 6849578, A3 agreed and all six
pulses fit at nominal clocks. At tick 11330223, A1 and A3 agreed
in time but neither set of four had any fit on the specified clock
grid. Four paired pauses yielded no single-peak restoration.

Of 96 [hidden controls](missed-controls.csv), 95 jumped to the sixth
click, 51 recovered exactly and none gave a unique wrong answer or
a proposal after erasure. A held-out sensor aligned on 45 and
supported 21. Ten passed the tighter rule. Displaced controls
passed 35/1,920 times. These artificial omissions start with a
tracked event and cannot estimate the true proportion of missed
emissions.
