# Can a third channel 1/2 delay range test rejection?

Post hoc support audit after [delayties](id-delayties.md).
[Delayfusion](id-delayfusion.md) assessed outsiders against automatic
seeds. #2187 and #2189 evaluated two delay ranges in BLE with event
times supplied. Here ask about rejection of an additional measured
range on those same dates. No new group selection or file search.

## Support before performance

1. Replay #2187 on the original five and pilot four retained BLE files
   only. Fix both channel 1/2 ranges from the saved results. Check all
   original group times and labels. Keep the 16 kHz, 128-sample
   normalized correlation, lag −8 to 8, minimum .6, 480-sample spacing,
   12 dB peak threshold and two-bin groups. Use no channel 3/4 lag.
2. Count late marks outside both ranges, then those with at least one
   empty integer bin between their lag and either range. Exclude maxima
   at ±8 as censored. Require membership in an interior two-bin range
   with the same separation throughout and at least two measured events
   per half as for the original groups. Take the union of all such
   ranges, counting each event once. List all counts even if sparse.
3. For each file pair eligible late outsiders to original late marks
   with channel 3 RMS within 3 dB and separation 30–1000 ms, without
   reuse. Maximize count then minimize summed sample distance as in
   [delayreplica](id-delayreplica.md). Require ten matched pairs and at
   least three dates with two pairs each per panel. Stop unsupported
   panels at coverage. No widening, pooled rescue or new labels.
4. Only for supported panels preregister a second plan before any
   held delay scoring. Compare rejection with early-only calibration
   against correct retained orders. The group definitions already
   used both halves. This is a retrospective measurement comparison.
   A separated lag cannot verify a different animal or propagation path.
