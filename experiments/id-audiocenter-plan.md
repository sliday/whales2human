# Does moving the click center explain the stereo change?

Local follow-up for @alitsvin after audiochannel 771744f76.
Only one of its 172 2015 clips has identical native detections.
All 13 in 2007 do, so treat that cohort as a negative control.
[Crosswindow](id-crosswindow.md) varied halves of the signal
and [outsiders](id-outsiders.md) compared 2007 lag decisions.
Neither crosses detector and channel for #2130 probabilities.

Freeze the prior gallery, eligibility and common annotation slots
from audiochannel. Apply both independent sets of #1399 centers
on both channels after conversion, with the same S01 interval
inputs. Collapse repeated identical pairs. Require four distinct
centers per view, drop ambiguous many-to-one clips from the cross,
and verify midpoint scores on all original clips. Report shifts
before and after rounding, with an additional stricter subset
requiring every native pair within the existing 2 ms matching
tolerance. No inference of physical pulse identity.

For full and profile compare channel at A and B centers, detector
at A and B channels, the two own-channel views, and the original
midpoint contrast. Count changed winners, orderings, .90 decisions
and confidence shifts. Report mean absolute channel and detector
contrasts averaging over the other factor within clip, and absolute
difference of differences on maximum probabilities. Partition
winner and gate changes into channel-only, center-only, both and
neither, and report crossing clips. No model selection or claims
about source accuracy.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiocenter.py ../inputs`.
