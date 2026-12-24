# Can an apparent two-series split survive a single-series control?

Local exploratory after #2296. Six of 257 leading fours admitted
two matches per name. #1472 tested supplied remote interleavings,
#2186 maximized seven-mark proposal scores and fourreject compared
amplitude splits of issued peaks. Here use fixed detected peaks
and test a single balanced bipartition score without maximizing
over candidate sets. No caller or count inference.

## Coverage before acoustic scoring

Use namedaypool's frozen four highest peaks in all 257 component
seconds. Verify #2144 nearest-anchor matches (unique within 88
frames, globally unique 441-frame cut and no other mark within
441 frames in the same component). Require four such matches for
the clean subset. Classify them by matched catalogue multiplicities
4+0, 3+1, 2+2 or other. Check contributing clip multiplicities
separately. No assumption that multiple clips denote multiple names.
Count cells, components and dates by class and common dates. Proceed
only for a descriptive comparison if at least three dates contain
both clean 2+2 and 4+0, at least two of these contain clean 3+1,
and each class spans at least three components. Otherwise stop
after coverage. These are minimal descriptive support checks only.

## Frozen comparison conditional on support

Use identical native PCM assembly and peaks as namedaypool. Require
all four peak-centered [-88,353) raw cuts complete and nonconstant,
otherwise abstain. Compute each peak's lag as the first maximum
of absolute demeaned autocorrelation divided by zero lag over
89..220 frames. Control feature is natural log demeaned RMS on
the same windows. For each feature minimize summed absolute distance
to group medians across the three 2+2 partitions. Compare with
one median for all four marks. Score 1 minus the two-group cost
divided by the one-group cost, zero for constant feature. Offer
only for a unique minimum and score >=0.75 (fourfold or greater
residual reduction). No threshold search, fit or selection on marks.

Report issued, withheld, unavailable, exact partitions ignoring
label orientation, wrong balanced partitions and unsupported offers
by date, both on all seconds and clean ones. Tally offers on 4+0,
3+1 and 2+2 separately. A balanced candidate still requires the
correct partition for credit. Flag catalogue-versus-clip discrepancies.
Unknown or unmatched cases are unsupported rather than confirmed
single-source observations. Small reused support permits no new
generalization.
