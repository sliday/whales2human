# Does a distribution of pulse spacings generalize better than one peak?

Exploratory reuse after [#1430](id-refine.md) interpolated one averaged
peak and [#2114](https://github.com/DenisSergeevitch/whales2human/pull/2114)
scored the two names. Test 5560 versus 5561 at clip end on the same
S01/S07 #1754 rows. Freeze Jan 23 2005 references. Test Feb 3 and 17,
the later dates with both IDs. No localization, listener or behavior.

Use every matched click from [#1399](id_pulse.py). At 44.1 kHz subtract
the mean from 441 samples starting 88 samples before the anchor.
Divide absolute autocorrelation by zero-lag energy, zeros if silent.
Take the earliest maximum across lags 89 through 220 inclusive. For
interior peaks with neighboring values L and R and center M, add
0.5*(L-R)/(L-2*M+R) samples when denominator is negative. Otherwise
keep the integer. Use the same rule for the mean curve.

Keep [#1802](id-tailgate.md) cost, log(1 + lag distance in samples)
plus one minus centered cosine on each of #1754 autocorrelation and
cepstral profiles (flat gives cosine zero). Minimize median reference
cost per name. Replace absolute difference in mean-curve integer peaks
by 1-Wasserstein distance between empirical distributions of refined
per-click peaks (equal mass per click). Compare integer per-click
distributions, refined mean-curve peak and median refined per-click
peak as controls. Ties score half. A minority of reflected clicks
could move the distribution farther than the mean-curve peak.

Average accuracy equally over labels within day then over days. Report
hits per cell, each day alone, all clips, clean=1, type 1+1+3 and both
filters on training and test. Require five points gain over #1802
overall, positive on both days and in clean and same-type means, and
improvement over integer distributions overall. No threshold tuning.

2026-12-23 before scoring. Include [#1399](id_pulse.py)'s early
window starting 1411 samples before each click instead of 88 for
the refined lag distributions only. Keep both aligned cosine terms
fixed. Earlier sound can include other clicks. This diagnostic
cannot separate channel effects such as [#1510](id-response.md).
