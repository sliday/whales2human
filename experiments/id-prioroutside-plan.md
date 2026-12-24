# Does the same calibration reject later naturally absent labels?

Post hoc after [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198)
saw all natural 2005 absences before calibration was possible.
[#1538 transfer](id-verifier-transfer.md) already reported three
false names on the 13 clips from February 15, 2007. This checks an
additional date with changed equipment and no returning labels.
No new calibration parameters and no search over cutoffs.

Reproduce the original clip-weighted .80 decisions on both channels
from the 40 cached features of #1754. Train #2198 component-weighted
verification on all 231 labelled 2005 clips. Use exactly its natural
calibration protocol, including every trainable earlier pseudo-absence
in 2005 and the same support, tie and threshold rules. Fit one cutoff
before applying it to either 2007 view. Compare weighted .80,
historical and .90 separately per channel, by linked name and by the
12 #1535 PCM components, grouping 791 and 816 with unit total mass.
Report any decision disagreements. Both views repeat the same trials.
No assertions of identity or useful known-name coverage.
