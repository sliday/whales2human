# Does an early spectral contrast return on separate later marks?

[#1465](id-overlap-plan.md) tested single endings on May tags.
[#1472](id-bootstrap-plan.md) and [#1519](id-joint-plan.md) grouped
four interleaved marks. [#1511](id-coincident-plan.md) gave two names.
Here supply two grouped early doublets and two grouped late doublets
in a common S07 waveform and choose between the two continuations.
No animal names in scoring. This is a within-recording conditional
assignment test. No cross-day or independent caller claim.

Timing and PCM support already counted. Use [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)'s
shared-clock anchors and the same type and different-label overlapping
spans from #1511. Require identical PCM over the intersection. Drop
reused windows, marks <=441 samples from another labelled crop's mark
in the component, and marks outside [start+1764,end−441). Require
four remaining per side, take the first and last two, require all
late marks >=2205 samples after every early mark. Expect 15 distinct
components over four dates (5,3,5,2). Repeat excluding entire clips
containing any duplicated matched window.

Use 441 samples starting 88 before each anchor, demean, Hann window,
3–20 kHz FFT magnitude normalized to unit norm. Average within each
doublet then subtract the other track's vector. Positive dot product
of early and late contrasts favors the supplied assignment. Ties
receive half credit. Apply the same rule to log RMS, normalized
21-bin RMS envelope (21 samples each, unweighted demeaned block),
a spectrum after unit RMS scaling per envelope bin (zero bins remain
zero), and background spectrum 1323 samples earlier. Also use the
first mark order of each doublet pair and the within-doublet interval
as timing controls. Report disagreement with order and level.

Average equally across dates, count pooled hits and omit each date
in turn. Enumerate all 2^15 swaps of late doublets by component for
the spectral accuracy upper tail and paired advantages over controls.
Also swap together by date as a dependency check. Require >=75%
equal-date spectral accuracy, >=5 points above level, envelope, both
timing rules and background, positive margins dropping every date,
component tail <=.05 against random assignment and >50% accuracy
after envelope normalization. Date swaps are descriptive. No tuning.

## Diagnostic after both order and spectrum reached 15/15

Orient every doublet contrast by which track starts that doublet
first. Keep early contrasts fixed. Permute late contrasts across
components within each date preserving the observed start order.
Enumerate 5! × 3! × 5! × 2! assignments including fixed points.
Compare the same equal-date success statistic for positive dot
products. Show off-diagonal win rate and per-date counts for the
spectrum, normalized spectrum, level and earlier spectrum. This
tests whether the sign can transfer to unrelated pairs with the
same order. It does not create missing order reversals.
