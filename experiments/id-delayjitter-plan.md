# Does fractional BLE delay survive a small change in window placement?

Post hoc stress test after [delayties](id-delayties.md) and
[delayplacebo](id-delayplacebo.md). The original gain depends on April 15
and pilot permutation support is sensitive to April 10. #2189 moved to
disjoint side cuts 10 ms away. The local closure check tested triangle
consistency and the pilot ±8 search varied relative delay. Here move the
entire overlapping 3/4 cut relative to fixed 1/2 marks, retaining the
same events, matching and group labels.

- Replay all seven paired dates with the frozen filter and peak rules.
  Shift **both** early and late cuts by −8 and +8 samples (−0.5 and
  +0.5 ms at 16 kHz), one direction at a time. Retain all original
  matches independent of shifted level. Recompute integer and refined
  templates and both assignments. No tuning or rematching.
- For early and matched late marks separately count integer changes,
  jumps greater than one sample, unchanged integer with changed
  fractional offset above 1e-12 and unchanged measurements.
- For each pair evaluate four refined assignments. Start at the original,
  change just fractional offsets while retaining original integer peaks,
  change just integer peaks with original offsets, and move both.
  These hybrids are numerical diagnostics. Where the peak changes the
  offsets may describe different lobes. Partition changed decisions
  by whether changing offsets alone, integers alone, both individually,
  or neither reproduces the new credit. Also count changes with no
  integer changes among any contributing early or matched late marks.
- Require positive refined gain over simultaneous shifted integer,
  separately in each direction and panel through each single date
  omission. Report transitions for prior wins, ties and errors, and
  the two April exclusions. Average equally over dates with pairs.
  Repeated overlapping windows are dependent and cannot establish
  physical accuracy, natural marking error rates or identity.
