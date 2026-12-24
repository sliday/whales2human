# Does the lag partition rule work without historical timing bounds?

Retrospective @alitsvin check. Audioguardpartition b80deac60
improved whole-series swap credit from 68 to 72 on 13 guarded
pairs. Audioguardassign 92351bd77 reported chronological choices
without that guard. The new evaluation concerns five January 23
height collisions from audioguardceiling 9250c4b78. That date
lacks earlier observations. Selection below uses no learned
parameters, later dates or timing limits. Report the other 13
separately as a familiar comparison. No source attribution.

Freeze the screened height ordered collisions of five windows
from audioguardceiling. Align #2144 clocks and verify raw PCM
equality across each overlap. Repeat the free joint search of
audioguardassign. Per 44100 Hz crop take the 15 strongest absolute
local maxima of fourth-order 3–20 kHz Butterworth SOS forward and
backward output, earliest first on ties, >441 samples apart.
Choose two chronological fives with complete nonconstant [−88,353)
cuts and ≥441 samples across crops minimizing total one-based
admission ranks. Freeze the ten centers of the lexicographically
first optimum, lower crop number first. Count alternative unions.
Keep only optimal partitions of those ten centers.

Minimize the summed within-series absolute deviations from each
median single-window x39 lag, earliest maximum absolute demeaned
autocorrelation divided by zero-lag power over 89–220 samples.
Resolve ties by the prior chronological rule. Compare with that
rule alone and exact uniform distinct unordered partitions with
equal weight to available orientations within each. No feasible
sets means refusal and zero matches. Verify the 13 original free
baselines.

Count own matches to #2144 within ±88 inclusive and separately
the better total after a whole-series swap. Maximize complete
series and complete pairs separately. Show residual tie ranges,
one-to-one ceiling for fixed centers without partitions, optimal
partition ceiling and possible complete recovery in original
pools. Report dates and each early pair omission. Require more
swap matches versus both controls without fewer complete pairs
on January 23 and its pair omissions, robust to remaining ties.
Known outcomes and a single earlier date prevent confirmation.
