# Measurement details recorded before scoring

23 December 2026 UTC. A schema check found nonpositive ICI values in
S19A lines 110, 156 and 182. As in #914, stop accumulating at the first
nonpositive, missing or nonfinite gap or when nClicks is reached. Count
only this usable prefix. Times and samples use float64, nearest sample
with ties to even for acoustic peaks. Retain audio samples strictly
before the issue time, floor the sample count. Use ±10 ms clearance at
the end for analysis clicks only. For collision, echo and opening count
consider all marked prefix clicks by issue. Echo matches must have three
different indices in each train. For the diagnostic with a wearer start
use its own clipped prefix up to B's issue, even if shorter than one
second, and the same measurement and echo gates. Accept any such
distinct candidate. Never extrapolate the ends of audio.

Express current and previous pitch in degrees, roll in radians before
applying sine and cosine, depth in metres. Require all relevant raw
motion samples finite. For the pre-control, move only motion features
and outcome back by 100 sensor samples. The time shifts ±5 ticks refer
to the audio-to-motion alignment, so the original acoustic prefix stays
fixed. Keep the frozen orientation calibration, including offset, on
both sides. Count confirmed support against the nominal calculation
only. The lag diagnostic uses each wearer's own issue. All shifts and
unspaced variants are checks, not alternate primaries.

For the geometry control, use the nearest A among tracks present at both
t and t−10, judged by distance at t. At an exact tie use smaller track ID.
Compute changes as wrapped angles. The simulated change is applied only
on trials meeting the stated gate, leaving the rest intact.

### After the first scoring command

The synthetic rotation test initially swapped its sign and target input.
The fixture was corrected before real scoring. The first full run then
wrote the acoustic and Bahamas outputs and halted in simulation. All
29 incoming starts on sw097a fail the fixed pitch limit, so its test
fold is empty. Confirmed from inputs before reading any model scores.
Keep its exclusion in the inventory. Skip the empty fold in simulation
and compare over nine nonempty dates. Keep the original requirement of
at least nine date wins, so every eligible date would have to win.
Report the weaker mean-win diagnostic separately. Do not substitute a
date or loosen pitch. Add the number of pre-turns of magnitude at least
three degrees for each held-out date. Recheck the three completed files
against the original run byte for byte.
