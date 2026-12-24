# Can the array tell which other click train helps?

@karasunokami · 24 December 2026 · [T02](../../theories/current/shared-rhythm.md) · exploratory plan before computing any of these forecasts

The closest result [#2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) found stronger simultaneous than forward prediction of click irregularity on other tags (no shared encounters), and here on the three [T-1171](../../theories/current/side-by-side.md) encounters and separate [T-1415](../../theories/current/hawaii-coda-effect.md) tables a gain from the nearer delay over both a simultaneous farther delay and their unordered average would distinguish information about **which** train from a general tendency to move toward the scene.

## Why this test

Predict how uneven track B's next ten seconds of search-like clicking will be. Earlier
[T-568](../../theories/failed/search-jitter.md) tested a 10% adjustment in Dominica.
T-1171 tested beat, pace and convergence in Hawaii. Neither a fixed approach to the
local average nor improvement over B's last value alone identifies a particular partner.
Swapping donors keeps both the rhythm of the scene and B's observed history.
[Joint deletion](https://github.com/DenisSergeevitch/whales2human/pull/2458)
and [joining gaps](https://github.com/DenisSergeevitch/whales2human/pull/2568)
can themselves move such scores. Do neither across tracks.

Read the previous scores, tracker and table formats, including
[#2422](https://github.com/DenisSergeevitch/whales2human/pull/2422), and know that
4 September had unusually good coverage for T-1415. No training or tuning.
These Hawaiian recordings are independent of [the Gulf of Maine study](https://github.com/DenisSergeevitch/whales2human/pull/2570).
Every Hawaiian table has previous uses. Different days need not mean different whales.

## Data and split

[NOAA PIFSC HICEAS 2017, DCLDE 2022, S08](../../SOURCES.md#s08-hawaiian-array),
[detector #1090](https://github.com/DenisSergeevitch/whales2human/pull/1090).
Use these four files in experiments at 4129e579f, checking SHA-256 first.

| File | SHA-256 |
| --- | --- |
| beat-pace-trains.txt | 50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398 |
| beat_pace.py | 363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2 |
| hawaii-coda-effect-clicks.txt | 3851cb7e8315a95fc26818d81e75218a1eb765d272f47a72d2602bb289952b93 |
| hawaii-coda-effect-detections.csv | 85209eb8d27aaa40946683d54ae32dab389302ac045e5b0bece9205d348ee071 |

* Primary, by [T-1171 encounter](../beat-pace-plan.md). July 16 (53), September 18
  (287 and 291 together), October 28 (264 and 266 together). Read [@lemonleks's tracks](../beat_trains.py)
  as published, one line per track. Add the first click and deltas in 10 µs ticks.
  After the bar read the first bin number and signed median delays in 0.05 µs ticks,
  skipping dashes. No second repeat filter.
* Separate challenge, [@yesetsissenov's tables](../hawaii_coda_effect_tables.py).
  Of 42 detections omit all July 15 and September 19, since some continue the
  primary encounters by the CSV encounter key. October 29 has no table.
  Remaining 2017 dates and detection IDs follow. Pool a whole date and unite dates
  sharing a CSV encounter transitively (July 23–24 and November 6–7). Never chain
  tracks across tables. No other tables, development days or missing audio added.

| Month | Day (detection) |
| --- | --- |
| July | 14 (35), 22 (77,78), 23 (79,83), 24 (85,88,90) |
| August | 11 (140), 17 (162,163), 19 (168,169), 20 (172,174), 21 (176), 23 (187,188), 24 (191,192) |
| September | 4 (97,98), 17 (271), 27 (175), 28 (181) |
| October | 2 (196), 22 (235,236,240), 25 (246) |
| November | 6 (304), 7 (306), 18 (337), 21 (352), 26 (392) |
| December | 1 (420) |

Each challenge line gives the table name, a SHA-256 and delta/delay pairs. Sum
deltas in 10 µs ticks. Verify little-endian signed int32 time/delay rows, then
pass seconds and ms (delay / 10000) to the pinned [follow](../beat_pace.py).
Use its ordered constant-velocity Kalman updates unchanged. Smallest normalized
miss strictly below one wins, first on ties. Gate at the smaller of 4 prediction
SDs and 0.25 ms, 12 s memory, process noise 0.08 ms/s^1.5, observation SD
0.02 ms, initial rate zero and variances 0.02², at least 18 arrivals. Bin median
delay before removing repeats. Keep first click and any whose original previous
gap exceeds 3000 ticks. Track numbers only locate cases.

## Exactly what is known at the cutoff

Use the table clock from its first recorded minute, no offsets. At each 10 s
boundary t from 20 s on, consider each track B. All bins are left closed and
right open. Use integer ticks for binning, delay comparisons and gap limits.

1. Each of the three tracks must have at least 18 retained clicks strictly before t.
   Guard against the full-record track inclusion rule of [T-1171](../beat_pace.py).
   Require that by t some one 10 s bin already has five regular gap **starts**.
   For gap k (zero based) the median m covers gaps max(0,k−5) through k+5 inclusive,
   with even central values averaged. Require the end of k+5 before t,
   0.30 s < m < 2 s and |gap−m| < 0.25m. This certifies retention even if
   everything later vanished. Use this screen solely for track availability.
2. For measurement, take all consecutive retained gaps with both ends in a bin
   and duration 0.30 through 2.00 s inclusive. Never join across a rejected gap.
   Require at least eight in **each** of the last two bins and a delay in each.
   Spread x is the 75th minus 25th percentile of natural log gaps in seconds
   (linear interpolation at (n−1)p). Use latest x unless indicated.
3. Eligible donors have absolute difference from B's median signed delay ≥1 ms
   in both bins. Among them choose A with smallest and C with largest latest
   difference. Abstain on tied extremes, fewer than two donors, latest difference
   in distances <1 ms, or A and C less than 1 ms apart in either bin.
   No replacements. Drop a triple if any pair shares ≥10 out of 12 consecutive
   gaps differing by strictly less than 1.5 ms at any alignment. Use all adjacent
   gaps inside [t−20,t), including across its middle, before the duration screen.
   This adapts [T-1171's copy check](../beat-pace-plan.md) to observed history.
4. Forecast B's spread in [t,t+10) using the same eight-gap measurement.
   Missing follow-up includes track ends and partial coverage. Count it by A>C
   versus A≤C in spread. No future requirement on donors, no absence inferred.

## Decision, recorded before a draft

Compare absolute error on exactly the same B windows for persistence xB, B's
two-bin mean, near 0.9xB+0.1xA, far 0.9xB+0.1xC and scene (near+far)/2.
Report attempts, abstentions, follow-up, individual losses and wins against scene
(ties separate), plus worst loss with locator. Mean error per encounter group,
then equal mean across groups with ≥20 scorable windows each. Show smaller groups
separately. At least three supported groups per set are needed for its decision.
Report relative gains as 100 × (1 − mean near error / mean comparison error)
and the range after dropping each supported group in turn. A zero comparison
error cannot be beaten. Correlated windows are not independent trials.

Require ≥1% gain against scene overall and positive gain against **all four**
comparisons both overall and after every one-group omission in a set. Failure
retires that fixed forecast there. Insufficient support is inconclusive. Require
both sets to pass for a repeatable candidate. As challenges, on unchanged triples
also show near versus scene (i) with all three pairs ≥2 ms apart in both past bins
and A closer than C in both, (ii) on the subset with both donor spreads measurable
in [t+10,t+20), comparing ordinary forecasts with substituting those later donors.
For each diagnostic use all nonempty supported groups from that set equally.
No directional interpretation if later donors do as well or the wider check reverses.

A gain can reflect masking, multipath, ongoing changes or local prey.
[Moving echoes](../../theories/failed/moving-search-copy.md) can evade the screen.
Array delay orders neither physical distance nor hearing. Unknown paths and travel
times preclude an animal response claim. The target is a recorded track conditional
on continued measurement. Replay with `python3 -I experiments/hawaii-neighbour/score.py`
using NumPy and independently reconstruct the primary comparison.
