# Can fractional receiver delay resolve matched peak ties?

Post hoc follow-up to [delayreplica](id-delayreplica.md). We know the
integer orders have 11 and 18 ties with no reversals. [Grid](id-grid.md)
compared autocorrelation to a dense reading and [refine](id-refine.md)
tested catalog profiles. A local delayclosure audit used parabolic
refinement to check timing triangles. None evaluated the frozen
opposite-group pairs here. All nine BLE prefix hashes checked before
scoring. Two dates lack pairs and stay outside matched accuracy.

1. Reproduce channel 3/4 normalized cross-correlation over lags −8…8
   from the same 128 samples as #2187 for all marks. Check peak height,
   log RMS and integer lag against both manifests.
2. Keep the integer maximum for an endpoint, non-unique maximum,
   flat shoulder or curvature magnitude at most 1e-12. Otherwise use
   half (left − right) divided by (left − 2 peak + right). Require
   absolute offset at most 0.5. Apply to early templates and late
   marks, without moving the group labels or reselecting pairs.
3. Repeat the two-way minimum absolute cost assignment and individual
   nearest-median score against the two early group medians. Medians
   within 1e-12 are identical. Cost differences within 1e-12 earn
   half credit. Replay the integer decisions. Keep level unchanged.
   Include reversed offsets on both halves as a numerical control.
4. Give original tie transitions and changes to prior wins by date,
   pair and individual scores with equal date weights, omissions and
   the two panels separately. Require improved order over integer,
   level and reversed offsets without losing any pair win, in both
   panels, through individual date omissions. This is a stress test
   of a numerical estimator, with no independent physical delay truth
   or animal labels.
