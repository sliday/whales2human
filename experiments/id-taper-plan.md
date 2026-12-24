# Does one tapered autocorrelation window preserve names under small shifts?

Exploratory after [#2203](https://github.com/DenisSergeevitch/whales2human/pull/2203)
found 42/583 decisions sensitive to either half-millisecond shift.
Its post hoc departing-edge energy check failed. A fixed taper could
still reduce discontinuities across the extraction boundary. #1395
used short Hann spectra, #1544 shifted cepstral cuts. Here change the
same pulse transform in training, gallery and query and refit the
component-weighted verifier. The original outcomes are familiar.

## Fixed transform

Use all 15 #2203 single exclusions and its flags. Reproduce rectangular
decisions on unchanged and ±22-sample displaced queries. Also use a
symmetric 441-point Tukey window with alpha 0.10, giving 22 samples
from each endpoint to the flat interior, matched to the stress size.
Subtract the ordinary cut mean first, multiply, compute normalized
absolute autocorrelation and pool as #1399. Keep x0–8 and every anchor
unchanged. Recompute all gallery features at zero shift. Fit once per
fold and window, holding out each whole date with future dates allowed.
Shift only the query cuts for the two stress tests. No taper search.

## Decision criteria

First compare unshifted .80 unique-winner decisions. Require retention
of >=95% of the original correct issues and no increase in either
missing-label or known-label errors. Report gains and losses separately.

For the matched test freeze each date and exclusion's original unshifted
rectangular proposal count. At each shift including zero, take that
many highest unique winning scores for each representation separately
across the same queries regardless of label or status. Use smaller clip
index for boundary ties, flag ties or insufficient support. This
retrospective comparison can issue below .80. Record changes from
each representation's own zero-shift decisions, the union across ±22,
lost hits and new hits, false issues, wrong enrolled labels, abstentions
and direct name switches. Compare absolute counts at .80 too.

Report dates and omissions without refitting and repeat after excluding
#2203 ambiguous queries, recomputing quotas on remaining cases. Require
the same preservation screen at zero shift under matched volume and
strictly fewer union changes for the taper overall, without more lost
hits in either direction, in both populations. Require fewer matched
union changes after each date omission. Report failures without tuning.
The same recordings and queries recur. This cannot verify identity
or estimate how often real marks move.
