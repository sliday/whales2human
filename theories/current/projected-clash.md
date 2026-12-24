# T02 · Does a whale postpone a start to avoid another click?

**Inconclusive.** Accounting for the other rhythm beat repeating the
wearer's last period by 53 ms per date. A constant delay captured
almost all of that gain. On the date with ten of thirteen forecasts,
the rhythm adjustment made the error larger.

At a marked click of another local role A, project its next click
by repeating its last gap. Project wearer B's next series from its
last two starts. If those projections are within 50 ms, postpone
B's forecast by half A's last gap. This predicts a directional shift
of a new series, distinct from [phase preference](https://github.com/DenisSergeevitch/whales2human/pull/105)
or [separation during a series](https://github.com/DenisSergeevitch/whales2human/pull/22).
See the [frozen plan](../../experiments/clash-plan.md), commit
`504982e`. No changes to the score or eligibility.

## Absolute error in milliseconds

| Date | Cases | Repeat | Postpone | Advance | Add 75 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 10 | 216.25 | 228.80 | 221.10 | 223.47 |
| 2015-03-19 | 2 | 273.80 | 157.18 | 405.93 | 198.80 |
| 2015-03-26 | 1 | 2527.40 | 2472.27 | 2582.53 | 2452.40 |
| Equal dates | 13 | 1005.82 | 952.75 | 1069.86 | 958.22 |
| Equal cases, descriptive | 13 | 402.88 | 390.36 | 431.19 | 391.13 |

Removing each date in turn leaves gains of 21.29–85.88 ms over
repeat and 51.28–179.51 over advance. Against the constant delay,
the gain ranges from −12.60 to +18.14 ms. Removing March 19 reverses
it. This misses the planned robustness requirement. The single March
26 return (line 1917 in [W03](../../discoveries/paired-starts.md))
arrived 2.527 s late. Any small positive shift would have helped.

## Did the projected click occur?

Of the 13 forecasts, three had no next A mark in that series and
four missed B's projected start by over 50 ms. In the remaining six,
B started early three times (CSV lines 199, 976, 1005) and late
three times (544, 979, 1917). At line 199 the next A mark arrived
32.5 ms before B was due, but B had started 197.1 ms early.
This retrospective check cannot select forecasts. A delayed response
is only one possible way to avoid a collision.

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supplied
860 role-1 rows in 71 recordings with that role. Remove the first
start per recording, 94 unsuitable periods and 679 without a trigger.
Three of 16 triggers lacked a marked return within eight seconds.
None of the 13 scored triples matched the disputed-tag screen.
Only the three dates above contributed scores across the seven
development tags. Histories overlap. The seven dates are reused,
with one primary tag per day and no fitting or independent replication.
Missing marks cannot establish silence. Echoes, source identity,
propagation delays, movement and shared activity remain unresolved.
Conditioning on B still being absent at the trigger can itself favor
postponement. On new paired tags compare with equally late forecasts
where the two projections miss each other and verify direct arrivals.

## Replay

Run `python3 -I experiments/clash.py ../sperm-whale-dialogues.csv`
with the pinned S01 file outside the checkout. No manual scoring.
Each case prints REC, B history lines, B target, A line and click
number, time until B is due, A gap, signed B lateness, dispute flag,
actual next A gap if marked and four errors in table order. Censored
lines omit the target. A separate decimal-time recount scanning from
A clicks back to B matched all 16 triggers and target assignments.
