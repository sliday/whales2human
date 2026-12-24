# Are distinct mono components related by constant gain or polarity?

Pcmchallenge and pcmshort tested exact sample copies. #1729
rescaled queries to check decisions and id-response-plan changed
polarity for detector tests. This is a separate recording-integrity
check on every pair of 362 S07 mono crops, including the 231 labelled
files. No click detector, identity or date for candidate selection.

- Index a sign pattern of 32 raw samples spaced three frames apart,
  every 128 frames on the first clip. Scan all offsets and both
  polarities of the second, once forward and once in reversed time.
  Require a matching sign key and a common signed gain with absolute
  magnitude 0.25–4 such that every aligned sample differs by at most
  one PCM16 count from that gain times the indexed sample. Check all
  4,096-frame spans containing the matched key by intersecting the
  feasible gain intervals, without rounding or fitting click shapes.
  Either file may supply the indexed side. Silence and rounding can
  prevent keys. No unconditional completeness claim.
- Require no clipping (absolute sample below 32,735), and in each
  of eight 512-sample pieces at least 16 levels and RMS after mean
  removal ≥8 counts on both sides. Check the lowest-RMS piece on the
  indexed side as an explicit background proxy. Even a strong click
  cannot establish a copy by itself. Reject highly periodic beds
  with absolute normalized centered correlation ≥.98 at lags 1–16
  on the whole indexed segment. Count existing exact components and
  new ones separately. Compare labelled days only where available.
- Positive controls include all 109 exact pairs above 4,096 inclusive
  and planted copies of exactly 4,096 raw samples from each S07 clip
  at its midpoint, at gains ±0.5 and ±1.5 with rounding, planted
  into independent padding at deterministic different offsets on
  each side. Report both unconditional and quality-eligible recall.
  The reversed-time control has identical search opportunities.
  Freeze all settings here. No tuning or prediction of identity.
