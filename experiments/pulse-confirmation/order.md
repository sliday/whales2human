# Post hoc order check · 23 December 2026

The frozen replay (32c1bc1f0) found 8 and 3 clocks with A in band,
a B target and only late confirmation. Seeing these cases prompted
a check of whether a detector allowed to use later sound can end up
using the target itself. No refit or new claim of independent evidence.

For every late alarm with B in the target bin (including clocks with
no marked A), compare earliest confirmation frame end against earliest
B mark in that bin on the same recorder. Count ends before, tied and
after B, repeat shifting B ±10 ms as a stress test. Report frames
containing a B onset or a marked second A click from an opening in
the band. Neither proximity nor order identifies the pulse. Independently
check detector alarm times from PCM and frame scores and log losses
from exported logits, rebuilding the clock from sheet one.

## Second diagnostic after inspecting the order

All 12 ends were 0.45–25.22 ms past B. To ask how often confirmation
survives elsewhere in the original search, veto the B frame and
next two frames as possible second pulses and separately veto the
three immediately preceding frames. Rescan *all* alarm candidates
on those 12 clocks to j+45. Keep levels, noise and opening scores
fixed. This chosen interval contains every original end by design.
Only the number with a replacement is new. No source separation.
