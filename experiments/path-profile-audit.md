# How the two paths and their returns were checked

[T-834](https://github.com/DenisSergeevitch/whales2human/pull/834)
· [Results](../theories/current/path-profile.md)
· [Plan](path-profile-plan.md)
· [Replay](README.md#later-clicks-across-receivers)
· [Every pair](path-profile.csv)

## What we tested

A click can contain several closely spaced pulses.
[#787](https://github.com/DenisSergeevitch/whales2human/pull/787)
tested marked onsets. [#202](../theories/failed/sensor-shape.md) compared recordings
of the same pulse. Here each of two paths supplies **three earlier
clicks and a new one**. Can we match both new clicks to their
histories when the microphone changes? This is easier than
identifying an arbitrary click.

Use [#70](../theories/current/bottom-pressure.md)'s detector on [S09](../SOURCES.md#s09-whalesonic).
A and B name sound paths within a file. A1–A3 name sensors.
Link peaks by two repeated arrival delays (±3 ms) before measuring
shape. Each path needs three gaps of 350–1,500 ms within 15% of
its median. Use the latest A ending during B's last gap on A1.
Require ≥12 ms separation on at least one delay for each comparison
across paths. Reject shared peaks, three cross-path offsets within
8 ms, overlapping 24 ms windows and reuse of either new peak as
a query. Detection itself depends on level. Echoes can pass.

1. **Match.** Center 24 ms on each peak. Filter at 4–20 kHz,
   take RMS in 0.1 ms bins and subtract its mean. Normalize the
   autocorrelation vector for lags 1–10 ms to unit length. Overall
   gain cancels. Noise, clipping and propagation still matter.
   Assign the two new A1 profiles to the two means on A2 by least
   total squared distance. Score once per pair, half for ties.
   Compare to median earlier level (peak 0.5 ms RMS in dB).
   The combined rule uses shape if the two references or the two
   queries differ by ≤3 dB, otherwise level.
2. **Forecast.** At B's fourth click +250 ms on A1, predict the chance
   of a break. A break means the next B gap differs by >10% from
   B's three-gap median. Detection takes at most 221 + 25 + .24 ms.
   Use the first matched B return within two seconds of click four
   if after the decision on A1 and after A on all three sensors.
   Otherwise leave it unknown. Score every eligible pair, even if
   the profile assigned the two queries incorrectly.
3. **Compare.** Start at a .10 chance of a break. Add .10 each for
   ≥6 A1 peaks in the preceding two seconds, a B gap >5% off pace,
   or a latest B peak below five times background on any sensor.
   The proposed flag adds .10 if A's last A1 profile is farther
   from its earlier mean than any two predecessors are apart.
   Try B's own profile or A's level in its place. Lower Brier score
   means less squared error in predicted probabilities.

The delay matcher favors the longest eligible path. A tie ends
the competing paths and starts new ones. Ties and missed detections
can both hide a return. Arrival order at a whale could differ.
We lack measures of hearing, prior swimming and prey.

### Decision rules

Use the [thresholds set in advance](path-profile-plan.md).
No model fitting. Weight scoring dates equally. Each test needs
≥40 cases with ≥10 per date on at least three reserved dates.
Require a positive saving when dropping each date and at the lower
95% bootstrap limit (10,000 date draws). Few dates give coarse bounds.

- Matching needs ≥60% for profile and ≥5 points over level. Test
  the combined rule separately for the same five-point gain. Both
  must beat background windows 30 ms earlier.
- Forecasting needs ≥10 verified flags, ≥.002 Brier saving, a win
  over both rivals and upper tail ≤.05 in 9,999 within-file circular
  rotations of A's flags on verified returns. Bound the gain over
  all pairs by treating missing outcomes both ways.

Shift A2 by ±1 s to challenge the path assignments. On B1–B3
require two sensors to recover **both** histories at unique offsets
within ±3.5 s of A1 (±4 ms residual), with disjoint peaks and
≥12 ms separation between trains' delays across receivers. Limit
each delay between these receivers to 240 ms. Check windows 10 s
either side. A miss can reflect weak sound.

For possible intervening clicks we use #70's relaxed detector
(2.3 times background, ±3 ms local maximum) after the decision
and more than 12 ms before the scored return. Flag any triple
within ±3 ms of B's delays. Check long gaps more strictly
[by waveform](#what-if-the-detector-missed-other-returns).

## Reserved recordings

All 190 minutes in [the manifest](path-profile.sha256) from
[Rychen et al., S09](../SOURCES.md#s09-whalesonic). Times in
December 2023 and January 2024. Reused queries are excluded.
A dash means no opportunities in the denominator. The last
column counts breaks among measured returns in each group.

| UTC start | A1 peaks | Reused queries | Pairs | Profile / level / combined right | Returns | Breaks after flag / other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dec 01 01:30 | 3,783 | 2 | 4 | 3 / 3 / 4 | 4 | 2/2 vs 1/2 |
| Dec 07 08:30 | 1,365 | 19 | 27 | 20 / 20 / 24 | 21 | 1/4 vs 7/17 |
| Dec 15 21:30 | 758 | 0 | 0 | — | 0 | — |
| Dec 15 22:00 | 2,043 | 0 | 0 | — | 0 | — |
| Dec 16 22:00 | 654 | 0 | 0 | — | 0 | — |
| Dec 17 22:00 | 664 | 0 | 0 | — | 0 | — |
| Dec 18 22:00 | 1,187 | 0 | 0 | — | 0 | — |
| Dec 18 23:50 | 1,762 | 3 | 4 | 3 / 4 / 4 | 4 | — vs 0/4 |
| Dec 20 22:00 | 602 | 1 | 1 | 1 / 1 / 1 | 0 | — |
| Dec 22 10:10 | 824 | 0 | 0 | — | 0 | — |
| Dec 22 22:00 | 1,656 | 0 | 1 | 1 / 0 / 1 | 0 | — |
| Dec 23 22:00 | 3,325 | 2 | 2 | 2 / 2 / 2 | 0 | — |
| Dec 24 22:00 | 2,372 | 1 | 2 | 1 / 1 / 1 | 2 | 1/1 vs 0/1 |
| Dec 24 23:10 | 2,588 | 0 | 0 | — | 0 | — |
| Dec 29 17:20 | 973 | 0 | 0 | — | 0 | — |
| Jan 01 19:30 | 372 | 0 | 0 | — | 0 | — |
| Jan 02 18:30 | 88 | 0 | 0 | — | 0 | — |
| Jan 04 17:40 | 712 | 0 | 0 | — | 0 | — |
| Jan 11 08:10 | 2,408 | 0 | 0 | — | 0 | — |

Of 28,136 A1 peaks, 10,595 lacked a triple and 275 had ties.
Of 6,209 extensions, 32 were near the edge, 4,859 short or
irregular, 1,250 lacked a partner, 28 reused a query and none of
the remaining 41 had overlapping windows or a second possible A.
These are 328 history positions, **220 distinct A1 peaks on 36
paths**. Both A2 shifts gave zero pairs. B1–B3 covered 40 pairs.
One had both histories on one sensor, none on two with distinct
delays. Neither control offset matched both histories on any sensor.

## What happened on the two development dates?

In [#70](../theories/current/bottom-pressure.md)'s high-yield windows we used
25 minutes from three files. These are already studied dates.

| December 2023 UTC | A1 peaks | Two trains | Reused queries | Pairs | Profile / level / combined right | Verified returns | Breaks after flag / other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 22:00, last 5 min | 2,019 | 32 | 14 | 18 | 14 / 16 / 16 | 15 | 3/4 vs 1/11 |
| 19 22:10 | 3,274 | 26 | 10 | 16 | 9 / 15 / 14 | 13 | 1/5 vs 3/8 |
| 21 22:00 | 1,914 | 53 | 23 | 30 | 25 / 24 / 25 | 21 | 1/2 vs 5/19 |

Of 7,207 A1 peaks, 1,286 lack triples and 56 produce ties.
Of 2,779 extensions, 12 are near the edge, 1,972 short or irregular,
684 lack a partner and 47 reuse a query. All 64 pairs passed the
window check. The 512 A1 history positions represent 333 distinct peaks on 50
local paths. Fourteen follow-ups are missing and one too early.
The profile won alone 6 times and level alone 13. With either level difference
≤3 dB they tied at 14/19. With both close it was 1/3 vs 3/3.
Only 2/17 alarms on A1 repeated on both A2 and A3. None of the 64
pairs passed the separate B1–B3 check. Shifting A2 by a second
either way gave zero pairs. Four pairs had enough overlap with the
marked WAV after [clock alignment](../theories/current/close-lead.md).
None matched both four-click histories in the human marks.

Across dates weighted equally, profile gets 75.49%, level 85.59%
and combined 85.78%. Omitting a date puts the profile difference
between −23.53 and +3.33 points. Compare **48/64 vs 55/64**
by level in pooled counts. Match the same emission instead and
shape gets 51/64. Use background 30 ms earlier and it gets 31/64.
Require disjoint histories (26 vs 31 of 34), tighter delays and
echo rejection (1 ms drift limit and no three offsets within
16 ms, 23 vs 25 of 30), or receipt of the A2 references
before both queries (42 vs 49 of 58). None restores a lead.

Of 49 returns, 5/11 flagged gaps broke pace vs 9/38 others. Giving
dates equal weight, adding A lowers Brier from .18339 to .17750.
B's own flag does better at .17512, A's level gives .19131.
Within-file rotation tail .064 (exact 257/4,095). Unknown outcomes allow the saving
to range from −.00175 to +.01746. Among 31 returns where B was
steady (all three gaps within 5%), 3/7 flagged vs 1/24 others
broke pace. Removing gaps with any weaker intervening triple
leaves 24 returns overall, 1/4 vs 3/20. Pooled error now rises
from .14042 to .14208.

The other receiver comparisons explain why we need to change
microphones. On A1 alone, shape gets 62/64 vs 55 by level. From
A3 to A1 it gets 59 vs 53. The entire A3 advantage comes from Dec
21 (29 vs 23, tied 30/34 on Dec 19). These controls motivated
a level comparison for A3 before reserve. The primary comparison
remains A2 to A1.

## What if the detector missed other returns?

In the first Dec 19 file the prediction apparently helped. Of 15
returns, three of four flagged gaps broke pace, compared with one
of eleven others. Brier fell from .18067 to .15667. All four breaks
had possible intervening peaks on a looser search. Omit all ambiguous
intervals and only five returns remain, with zero breaks.

We then applied [#70's stronger waveform check](../theories/current/bottom-pressure.md)
to gaps ≥1.6 periods. Look between .65 and 1.35 periods after the anchor
with ≥.50 period left. Require both delay errors ≤.30 ms and
waveform similarity ≥.70 on at least two sensors (absolute peak
correlation of a 1.2 ms template within ±.4 ms). Do not use these post-decision measurements
to choose a forecast. Four returns have such an alternative. Times are 50 kHz ticks
from the named UTC file.

| December file | B tick | Period ms | Scored ms | Earlier tick | Earlier gap ms | Similarity on A1 / A2 / A3 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 19 22:00 | 28286776 | 739.06 | 1,480.06 | 28323250 | 729.48 | .981 / .948 / .977 |
| 19 22:00 | 28788276 | 673.90 | 1,502.10 | 28824981 | 734.10 | .884 / .794 / .521 |
| 19 22:10 | 28351468 | 1,097.30 | 1,866.58 | 28394520 | 861.04 | .743 / .940 / .705 |
| 21 22:00 | 2701790 | 863.24 | 1,751.68 | 2745853 | 881.26 | .854 / .947 / .828 |

A stronger neighbor lay +23.04 ms from the candidate on A2
(row one), +22.46, −24.18 and +8.92 ms on A3 (rows two to four).
Only in row one did that neighbor match A's very next extension.
Rows one, two and four clear the original amplitude threshold.
In [all three replays](path_profile_witness.py)
restoring one peak reproduced the earlier triple and preserved
A's next click. Row three (2.58 times background) also needs a
lower threshold. No A2 shift of ±20 or ±40 ms passed both
correlation and timing. Rows two and four were known in #70.

The first two flagged gaps now count as regular. In that file the
baseline scores .10067 vs .10333 with A. The other two substitutions
affect unflagged gaps.

### Two earlier pulses also appear on a fourth recorder

[After seeing the four alternatives](path-profile-plan.md#a-withheld-sensor-for-disputed-development-gaps),
look for the recipient alone. Can a sensor outside A1–A3 recover
the intervening pulse without using its time to pick the alignment?
This differs from the [#70 buoy check](../theories/current/bottom-pressure.md#could-another-recorder-decide).
Use the other **bottom** sensors.

For all eight gaps ≥1.6 periods, require a single alignment of B's
four history pulses and original return within 4 ms of a constant
offset set at B's fourth click. Search ±1.5 s on C and ±3.5 s on
B1–B3. We found three such alignments in 32 searches. One (B1,
Dec 19 at 28206618) had no candidate to test. Two others
[passed the test](path_profile_witness.py).
Each had a single peak on the weaker detector within 4 ms of the
candidate and none at ±20 or ±40 ms. The second and third disputed
rows above had no external alignment.

| File and B tick on A1 | Extra receiver | Offset ms | Predicted tick | Found tick | Error ms | Similarity to prior pulse |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 19 22:00 · 28286776 | B2 | −963.00 | 28275100 | 28275114 | +0.28 | .845 |
| 21 22:00 · 2701790 | C | −510.46 | 2720330 | 2720322 | −0.16 | .935 |

On B2 the worst alignment error on the five other pulses was
3.82 ms, close to the limit. On C it was .22 ms. Neither series
exceeds any pairwise travel limit at the nominal 1,469 m/s in the
[S09 calibration](../SOURCES.md#s09-whalesonic). Minimum margins
.72 and 7.26 ms. Pairwise limits are necessary but insufficient for
a direct path. The tick errors measure repeatability relative to
the previous pulse. Absolute clocks are less precise.

**How specific is that check?** After seeing these hits, apply the same
rule every 10 ms up to 400 ms either side. B2 passes 0/80, C passes
2/80 (−360 and +30 ms), neither as close. These overlapping controls
are descriptive. Conversely, the original A2 and A3 channels align
all 16 times, yet only one of eight candidate probes passes the
isolation rule. Strong nearby sounds can defeat this check too.

| Which gap counts on the same 49 returns? | Baseline | With A | With B | A level | Saving with A |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen detector | .18339 | .17750 | .17512 | .19131 | +.00589 |
| Only the two fourth-receiver matches | .16792 | .16560 | .16798 | .17940 | +.00232 |
| All four waveform alternatives | .15720 | .15845 | .15726 | .17226 | −.00125 |

Substituting just those two pulses changes which forecast wins
and removes 61% of the apparent improvement over baseline. The
remaining gain depends on the unverified second row. Neither
sensitivity replaces the original score.

### Can four arrival times come from one point?

[After the pairwise check](path-profile-plan.md#do-the-four-arrival-times-fit-a-common-point)
we tried to rule out a single straight path to each receiver from
one point per pulse. Use the nominal layout and speed. With A1 at
the origin, let `r` be distance from source `x` to A1. The difference
`d` in travel distance to sensor `s` gives
`2 s·x = s·s − d² − 2rd`. Solve three such equations, then impose
`x·x = r²` and verify all four distances directly. Even a point
above the water counts. Each pulse may have a different point.

| Extra sensor | Four earlier clicks fit? | Disputed click | Later click | Clock settings fitting all six | Least shift needed on the grid¹ |
| --- | --- | --- | --- | ---: | ---: |
| B2, Dec 19 | yes, no, yes, yes | yes | yes | 1,635/3,375 | 1 ms |
| C, Dec 21 | no, no, no, no | **no** | no | 38/3,375 | 6 ms |

¹ Minimize the largest absolute shift. The yes/no columns use
the recorded times. For the last two
columns try every whole-ms shift from −7 to +7 for each clock relative
to A1. Hold the same three shifts for all six pulses. A second
calculation with the null space of the three linear equations
reproduced both counts. Those fractions describe the grid, with
no probability assigned to any setting.

**Dec 21 is a counterexample to trusting close timing alone.**
On C the disputed arrival was just .16 ms from prediction, yet not
even one of the six pulses fits the nominal geometry. The reported
[S09](../SOURCES.md#s09-whalesonic) clock RMS of 2.5–6.6 ms
and roughly 2 m position uncertainty matter. Curved or reflected
paths are also possible. The shifts only show sensitivity.
We kept the two substitutions as a check on the detector.

## A human-marked exchange

In the overlapping Dec 19 WAV [Mine et al., S87M](../SOURCES.md#s87m-norway-annotations)
marked 527 sperm whale sounds on buoy B. Individuals are unknown.
Use [#87](../theories/current/close-lead.md)'s broadband peaks without the
spectral cut in the first 270 s. Within 2 ms of the boxes we found
467 distinct peaks, two boxes with multiple peaks. Apply the B/C/D
travel bounds and 4 ms tolerance. Exclude eleven ambiguous histories.
Of 121 unique four-click histories, 92 lack a partner, 13 reuse a
query and three have overlapping windows.

In seconds 221.48–269.38, B queries with C references give **12/13**
by shape, 11/13 by level or combined, 7/13 by background. Shape wins
alone at 100 kHz ticks 25935172 and 26618267, loses alone at 26937961.
Earlier D also gives 12/13. The 104 positions use 63 distinct B
peaks. Disjoint histories leave five pairs (5 vs 4). All 13 pairs
align on a fourth buoy but none show 12 ms separation (2.80–5.21 ms).
Task 2 has only 14 sperm whale marks, much earlier.

**The one covered flag.** This follow-up came after the matches.
Two pairs are near the edge and two lack a return. One of one flagged
vs two of eight unflagged gaps broke pace. At tick 26699677 B's gaps
were already shortening (972.18, 923.76, 840.84 ms). The next gap
was 1,592.16 ms. No intervening broadband quartet matched all delays.
A [looser search](path-profile-plan.md#after-the-descriptive-return-check)
gave ten candidates vs 4, 4, 4 and 3 shifting C by −40, −20, +20 and
+40 ms. Best timing error .73 ms, median waveform correlation .508.
The B peak at 26779608 lies 2.98 ms before a box, outside the pad.
Counting it gives 799.31 ms, an early break instead of a late one.
Both exceed 10%. We cannot distinguish a reaction from acceleration
or a missed click.

## What was checked independently?

Codex designed and implemented the [plan](path-profile-plan.md).
The [second reader](path_profile_check.py) uses
direct filter coefficients, Fourier autocorrelation and both explicit
pairing costs. Given the times, it remeasures the tag and buoy
comparisons, reconstructs the bottom peaks and background **only
through the decision** and checks the other train's gap and scores.
After seeing the results we extended the recount to A1 and A3
as reference channels, both competing flags and the repeat flags
on A2 and A3. The same 105 pairs agreed. The reader remeasures
the stronger neighbors directly. It does not repeat the
full track search or establish physical identity. An independent
source search and timing audit prompted the [21-sheet recount](../theories/current/path-profile.md#the-tag-labels)
and [field lead](../theories/current/path-profile.md#what-would-settle-this).
We rechecked both against the originals.
The optional channel selection in [#70](bottom_pressure.py)
leaves all 2,019 / 1,755 / 1,644 peaks and the 32 original forecasts
unchanged in the first development excerpt.
