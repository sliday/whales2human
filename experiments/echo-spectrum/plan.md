# Does a shift to higher frequencies carry between separated click sources?

23 December 2026 · @AlexandrYZ and OpenAI Codex · before scoring

[Neighbour clicks](../../theories/failed/neighbour-clicks.md) used these
same ADEON files for timing and movement. Here, if two searching animals
redirect their beams in succession, a rise in the frequency centre of A's
clicks could anticipate a rise on B even at similar levels and noise,
and should beat shifting A's change in time. [T-757](../../theories/failed/coupled-levels.md)
looked at level and roughness on Dominica worksheet tracks and
[T-1073](../../theories/failed/click-accent.md) at the next gap within a
coda. Neither shares recordings. A common noise or detection change and
regression to B's usual spectrum are strong rivals. Test **received**
spectra on acoustically verified source tracks. No named whale, source
spectrum, beam direction, hearing or behavioural response inferred.

## Split and fixed signal processing

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO and NOAA NCEI. One multichannel FLAC
per UTC day from BLE AMAR705 with six or more ordered pairs in the
[prior inventory](../adeon/neighbours-recordings.csv), maximizing that
count, ties to lexically last filename. Use whole files starting at
sample zero. The inventory gives exact start and SHA-256. All 2020.

- Fit array and train only on Jan 26, Mar 15 and 17, Apr 15 and May 3.
- Evaluate only on Jun 7, 8, 9, 12, 15, 16, 21 and 26, Jul 3, 4 and 6.
  Treat consecutive calendar dates as one group, including across
  midnight. No other views, partial dates or drifting recorders.
  Independent of our California #2092. All selected files are spent
  in #1255. Exploratory, same deployment, possible repeat individuals.
  Inspected prior results, metadata and started raw detection only.
  No cue, target or cross-track spectrum scores inspected.

Run `python3 -IB experiments/echo-spectrum/extract.py DIR`, then
`python3 -IB experiments/echo-spectrum/score.py DIR`. Keep DIR outside
the checkout. Use [lander.py](../adeon/lander.py) and
[neighbours.py](../adeon/neighbours.py) at 4ba6d7d26 as the measurement
instrument, all named functions at defaults except as specified here.

1. Require 16 kHz and four channels on one sample clock, zero offset.
   No separate clock fit. Also run a decoy with channel four circularly
   delayed 16,000 samples before detection. Use lander.detect and usable
   (2–7.6 kHz, power >15 times local noise, 8 ms peak spacing, six
   pair delays, misclosure <0.5 sample, minimum correlation >.35,
   slowness norm between .4 and 1.6). Drop any peak with absolute raw
   full-scale fraction ≥.98 on any channel within ±96 samples.
   Keep float64 tables. Fit fit_array then fit_up then refine_up on real
   training tables in date order only. Use nominal BLE depth 868 m and
   1500 m/s per lander, also for decoy processing with the real calibration.
2. Call whales on each table separately. Use neighbours.sperm (≥60
   marks, median gap >.4 s and >40% of gaps within .12 log units of
   their local seven-gap median). Require neighbours.separation ≥10°
   (median over 25 points, ≥20 s overlap) and copy_share <.25 in both
   directions (any adjacent pair of 4 ms bins within ±2.6 s in supported
   60 s blocks). Never join tracks. These are retrospective assignments.
3. Use **only** paired direct marks with a distinct surface return from
   the tracker's one-to-one match, never its interpolated additions.
   Both paths must have misclosure <.25 sample and minimum correlation
   >.55. Check observed delay against geometry independently of spectral
   change. With raw direct and echo elevations u,v require 0 < u < v < 90°
   and absolute delay error ≤80 ms against
   2 × 868 × (sec v − sec u) / ((tan u + tan v) × 1500).
   Report the same test after shifting channel four. No source claim if
   any decoy pair issues a forecast. A recurrent reflection and separated
   bearings support two sound sources, without individually verified IDs.

## Fixed forecast and comparison

Use half-open seconds on the recorder. At t = 22, 27, … through
t + 10 ≤ file duration take early [t−22,t−12), late [t−12,t−2)
for both tracks. Require ≥2 verified direct marks per track per bin.
The two-second margin exceeds the 1.25 s echo search. Require ≥10°
between the two tracks' median raw unit directions in each bin
(componentwise median then normalize). Per B and t choose A with the
most verified marks over both bins, ties to earliest first verified
history mark then lowest local track index (zero based). No target
screen until selection. Abstain on scoring if B has <2 verified marks
in [t,t+10). Report losses by cue sign. A delayed target [t+3,t+13)
on available follow-up only is a sensitivity check.

For each bin use medians of verified direct clicks. Frequency = lander
power centroid in kHz, level = lev in dB, noise = lev minus snr in dB.
Predict B's target frequency. Find the 25 nearest **scored** training
histories (all if fewer) by summed absolute differences over both bins
of B frequency divided by .2, A and B levels divided by 5, A and B
counts divided by 5, and B noise divided by 3. Break ties by date,
B index, t. History predicts B late plus the median training-neighbour
change (target minus late). Also score simply repeating B late.

Add 0.15 times A's late minus early frequency to history, testing modest
same-direction coupling. For an offline control replace A's change
by the preceding one in issued time order within file and ordered pair,
wrapping including unscored windows, before scoring. No refitting.
Check rows where B had not already shifted the same way (product of
A and B changes ≤0). Verify truncating fixed marks at t preserves inputs.

Score mean absolute error in Hz within each consecutive-date group,
then equally across scoring groups. Report every group, ranges after
dropping each, individual misses and an independent recount. Inconclusive
if fewer than 25 training or 60 test scores, three scoring test groups,
20 changed scored controls, ten scored non-aligned histories, or a decoy
forecast. Otherwise retain only for ≥2 Hz lower error than history,
a win over persistence and rotation, lower error than history on
non-aligned rows and after dropping each group. Else retire the update.
An identified listener test would need synchronized tags and independently
verified arrival at the recipient.
