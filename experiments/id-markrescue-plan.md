# Does removing a shared impulse leave independent cross-type support?

Marktypes identified a single bottleneck, the 5R2 clip 251 sharing
window 775 with 227. #2144 reported 19 pairs of identical windows.
#2147 masked those windows for feature computation, without requiring
independent remaining audio. Markatlas excluded non-singletons and
ambiguous detections. Preserve those strict screens here.

- Reconstruct both original component memberships among the 231
  labelled crops. Verify every #2144 window from raw signed 16-bit
  samples. In all linked crops mask both sides of each duplicate
  nonconstant 441-sample window, propagating each deletion along the
  #2144 clock to every aligned crop. No rejoining separated intervals.
- Count remaining full 441-sample pulse windows and require at least
  four with an intact #1399 background window [−1411,−970) and
  intervening PCM through +352. Reject any such contextual interval
  overlapping **any** remaining raw sample of another linked crop on
  the known clock, including background. Also scan all 362 mono files
  for exact variable 16-sample blocks aligned every 16 samples in
  each retained interval and arbitrary alignment in the other crop.
  This detects any fully varying overlap of at least 31 samples.
  A match to unlabelled raw audio also disqualifies a pulse.
- Check all ten catalogue pairs for two dates, with both labels
  sharing an exact type on each date and different types across
  dates. Report diagnostic attrition from simple bilateral masking
  through raw-context checks. The final screen retains markatlas
  singletons under **both original graphs**, excludes original
  shared-window clips, requires a unique optimal detector list and
  a nonzero catalogue IDN. A shortened 5R2 has only its original
  catalogue type as metadata. Never relabel it as a new pattern.
- Trace 251 and 227, their unmasked common sample count, context
  coverage and residual overlaps. Mark transfers requiring source
  confirmation unavailable without independent emitter attribution.
  This is a feasibility audit only. No classification or selection
  by acoustic performance.
