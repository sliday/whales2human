# T-736 · Does one track's change of pace carry over to the other?

**Inconclusive across dates.** The forecast got worse on the only date
with qualifying pairs. More importantly, four apparent examples of
a click arriving too late to prompt the next one all admitted earlier
arrivals when we allowed other source positions consistent with the
same buoy measurements.

## What was forecast

[Shared rhythm](shared-rhythm.md) · @SergeyRolich with OpenAI Codex ·
[PR #736](https://github.com/DenisSergeevitch/whales2human/pull/736)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/f41877fa473d0921c1b8973606118afa833f82ad/experiments/spread-plan.md)
· [receiver checks](../../experiments/spread-location.md)
· [commands](../../experiments/README.md#t-736--changes-in-spacing-across-buoy-tracks)

The idea is that B might copy a **change** in A's rhythm even when
the two click at different rates. We used eight minutes from four
[Rychen et al. WhaleSonic files](../../SOURCES.md#s09-whalesonic),
one window per recording date. These excerpts start at second 1800,
outside the early windows of [#85](../../experiments/pulse-path.md)
and [#608](https://github.com/DenisSergeevitch/whales2human/pull/608).
Previously used files, unknown overlap with unspecified F01 windows,
all exploratory. No parameters trained. The mixed-species recordings
have reported sperm whale activity. No species label for these peaks.

Use [#87](close-lead.md)'s 4–20 kHz detector and track builder.
Names A and B refer to candidate sources, independent of buoy names.
Use Rec-B as time reference. Bound receiver delays from the array's
maximum separation over the excerpt plus 25 m at 1400 m/s. This
uses deployment geometry as metadata. Require consistent delays to
Rec-C and D within 4 ms between successive peaks. Keep unique regular
histories of three peaks for A and four for B with gaps 400–1300 ms
and within 15% of their median. Exclude shared peaks, paths closer
than 12 ms in both delay coordinates and three inter-track offsets
within 8 ms, a screen for repeated copies which may also remove
real synchrony.

At 300 ms after B's fourth peak, select the latest qualifying A
ending 10–1300 ms before that peak on Rec-B and earlier on all
three buoys. History peaks on C/D can lag by at most 280 ms, leaving
room for the detector's 10 ms peak check. Exclude B anchors in the
final 2.5 s. Forecast the first unique continuation of B's delays by
1800 ms. Exclude returns by decision time or within 20% of one median
gap around twice that gap, where a missed peak is plausible.
A missing peak cannot establish silence.

Baseline is halfway between B's last gap and its three-gap median.
Add one quarter of A's second gap minus one quarter of its first.
Compare mean absolute errors in ms, reversing that sign and rotating
the updates against the same B returns within each date. Prior means
B's last two gaps already changed in the direction of the update.
The baseline captures local pace, without controlling prey or motion.
The outcome is a recorder peak. The whale could already have emitted it.

## Separate check on a known December 15 window

At second 600 the code recovered #608's 32/45 fourth-buoy histories
(12 disjoint, at most two raw after shifting). Of 50 B histories,
five were too late and 41 lacked a partner. The four remaining trials
all had returns. The same A history contributed twice.

| B anchor sample | Baseline miss (ms) | With A (ms) |
| ---: | ---: | ---: |
| 11336630 | 14.19 | 44.79 |
| 11411521 | 28.33 | 58.93 |
| 11566056 | 19.375 | 10.03 |
| 11716212 | 13.44 | 17.2025 |

Mean error rose from 18.834 to 32.738 ms (reverse 19.284, rotation
mean 35.340). Keeping only disjoint histories and targets left
13.815 vs 30.996 ms on two cases, both already moving in A's direction.
Only the last pair passed the fourth buoy, zero with the 30 s shift.
The fitted arrival at B ranged from 51 ms late to 297 ms early at
1450 m/s and 256 ms late to 157 ms early at 1500 m/s. Both orders
remain possible. This revisits the return in #608, distinct from
its earlier current-click test.

## New windows

| Date | Peaks on Rec-B/C/D/A | Unique A/B histories | B supported on fourth / disjoint | Largest shifted count / disjoint | Issued / scored |
| --- | --- | --- | --- | --- | --- |
| Dec 7 2023 | 195/300/124/221 | 0/0 | 0/0 | 0/0 | 0/0 |
| Dec 15 | 855/762/904/831 | 177/106 | 75/30 | 2/2 | 49/33 |
| Dec 29 | 834/681/664/894 | 13/1 | 0/0 | 1/1 | 0/0 |
| Jan 4 2024 | 560/456/590/897 | 32/19 | 14/7 | 5/3 | 0/0 |

No B edge exclusions. Ambiguous A/B histories excluded by date were
0/0, 33/11, 3/0 and 23/17. Of 126 B histories, 77 lacked a partner.
Ten returns were missing, five near double, one early and none ambiguous.
The fourth buoy had to reproduce each B history with one unique shift
and one peak per prediction within 4 ms. No whole-second rotation
(1–119 s) matched the actual counts on either date with support.
This checks alignment, without excluding echoes or identifying whales.

| Dec 15 returns | n | Own pace | With A | Sign reversed |
| --- | ---: | ---: | ---: | ---: |
| All | 33 | 54.797 | 56.763 | 56.207 |
| Both histories and return supported on fourth | 21 | 47.524 | 51.563 | 46.889 |
| Greedily disjoint on first three buoys | 13 | 66.220 | 67.273 | 66.943 |
| Prior change same direction | 15 | 83.117 | 82.664 | 86.259 |
| Remaining | 18 | 31.197 | 35.179 | 31.163 |

The fourth check also requires A first on Rec-A and eight distinct
peaks. Shifting Rec-A by 30 s left zero complete matches. A helped
12 times and hurt 21. Rotating A's updates by every nonzero trial
offset gave mean error 58.081 ms, worse than the actual alignment.
A small benefit was confined to the subgroup already changing in
the same direction. For example at B sample 2179817, A reduced
error from 353.5 to 351.725 ms. At 2208647 it raised error from
130.56 to 150.8675 ms. The [second implementation](../../experiments/spread_check.py)
recovered the supported counts, trial indices, errors and fourth
flags on both analyses from the same detector.

The planned one-ms improvement failed here. A post hoc check rules
out saving this mean by reducing the weight. Absolute error is convex
in the multiplier of the planned adjustment and its right slope at
zero was **+0.716 ms** per unit. Removing Dec 15 leaves no scored
forecasts, so no between-date interval or sign check is possible.
The rule required five scores on each of at least two dates.
Overlapping histories cannot replace independent encounters.

## Trying to overturn the apparent late arrivals

Fit A's last peak and B's return separately using only each pulse's
receiver delays. Model straight paths from fixed depths 20, 100 or
250 m with the array frozen at the return second. For each depth
try nine starting positions, retaining least-squares fits within
5 ms per relative delay. Subtract travel to Rec-B from each peak
time to estimate emission. Subtract A-to-B travel from the difference
in emission times. Positive means enough time for sound to arrive,
ignoring reaction time. This comparison uses B's return location.

Of 21 matches, three lacked fits, nine allowed both signs across
the two speeds, five gave only early arrivals and four only late.
We [challenged those four](../../experiments/spread-location.md)
on a 5 m grid spanning ±4 km on each horizontal axis. The table
shows a feasible early example or the largest margin found if
all grid pairs were late, rounded to ms.

| B return sample | Best optimizer margin at 1450 m/s | Grid at 1450 | Grid at 1500 |
| ---: | ---: | ---: | ---: |
| 5614129 | −3 | +989 | +976 |
| 5671571 | −218 | +748 | +735 |
| 10393838 | −795 | +255 | −4 |
| 10452471 | −103 | +867 | +623 |

Even the third case changes sign at 1450 m/s. The grid is finite.
These are single-pulse alternatives, with no proof of a continuous
track, local water depth, sound speed or direct path. A recorder
peak may be a reflection. The two sources could even be one animal.
No new public paired recording with verified direct arrivals and
independently localized whales was established here. The next test
needs synchronized animal tags, direct first arrivals separated from
echoes on B's waveform, independent caller tracks and motion history
on multiple fresh dates. Freeze the forecast before B emits.
