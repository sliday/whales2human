# Can short nonconstant PCM copies connect additional catalogue records?

Pcmchallenge and pcmleak stopped at 1,102 samples. #2144 tested
fixed marked windows, markrescue searched only their contexts.
Check all 362 S07 mono crops without prior labels or date filters.

- Independently enumerate exact variable runs at arbitrary shifts,
  ≥64 samples. Index 32-sample keys every 32 and add edge keys at
  constant plateaus. Full equal-run verification. Positive control
  reproduces all 116 previously recorded ≥1,102 runs. Negative
  control reverses the second waveform of every unordered pair,
  repeats the identical search, and keeps the same quality checks.
- Focus on maximal runs 64–1,101, separately ≥441 and ≥128. Count
  all variable runs as an upper envelope. For plausible shared
  recording material require ≥128 samples, ≥16 distinct values,
  ≥50% changing adjacencies, ≤5% zeros, no |sample| ≥32735 and
  absolute normalized correlation <.98 at lags 1–16 after centering.
  Reject a third occurrence in another file of the central 64 samples
  as a possible common bed. Require a single offset and exact
  agreement across the whole implied crop intersection with no
  mismatched sample. Flag interior-only or common-prefix copies
  separately. Do not equate compatible geometry with attribution.
- Lock short runs before comparing metadata. Project all 362 onto
  the 231 labelled clips at each screen on top of every prior
  ≥1,102 edge. Compare #2141 components and #2221 date and omission
  masks, direct and indirect bridges and same versus different
  assigned dates. Do not assign dates to the other clips. Only a
  support audit. No retraining or inference from absent matches.
