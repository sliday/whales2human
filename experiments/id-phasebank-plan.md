# Does local waveform correlation retrieve a link in a full candidate list?

Exploratory after [#2151](https://github.com/DenisSergeevitch/whales2human/pull/2151)
and [#2154](https://github.com/DenisSergeevitch/whales2human/pull/2154)
reported strong June spectral retrieval but poor May agreement.
[#2153](https://github.com/DenisSergeevitch/whales2human/pull/2153)
optimized lag on time-selected neighborhoods centered using the
cross-device offset. [#1472](id-bootstrap-plan.md) tested within-file
grouping. Here center on each detected B candidate itself, regardless
of query time, with no supplied cross-device lag or link in ranking.
Only timing agreement is available. No caller or biological inference.

## Fixed scores and calibration

Use Jankauskaite et al. [HydroMoth](https://doi.org/10.5281/zenodo.17282717)
CC BY 4.0, same WAVs and [#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
detector, resampling, separate 0–20 and 20–55 s bandpasses. From
every A peak take 480 samples starting 96 before it. For each B peak
take the same window at all integer offsets −144 through +144 samples
inclusive relative to that peak. Demean and L2-normalize each cut,
zero correlation for a constant cut. Distance is one minus maximum
absolute dot product, clipped to [0,1]. Polarity is immaterial.
Control by replacing A phases at interior rFFT bins by independent
uniform [0,2π) phases, preserving magnitudes, DC and Nyquist, inverse
transform and normalize. One realization per query with NumPy
default_rng seeded by [2153, integer UTC HHMMSS, device, absolute
query sample]. Compare #2151 Hann magnitude cosine at 3–20 kHz.

Require at least three candidates to issue. Break top-one ties by
fractional credit and abstain on a tie. Use (second distance − best)
divided by second, zero if tied. Calibrate each method once on all 32
fixed-offset links in the three first files at 3–17 s vs 2–18 s,
dropping the time target. Use strict greater than the higher .95
quantile of masked gaps. Check spectrum cutoff against #2151.

## Evaluation

Score every A detection at 23–52 s against all B at 22–53 s before
timing labels. Use #2151 next files then all six #2154 windows,
reporting by file and date separately in each set. Apply +5,+6,
−304 ms offsets and separately each file's #2149 envelope offset
from the disjoint first block. A reference is the nearest B peak
within 3 ms, otherwise unlinked. Report linked top one, issues,
agreement among issued, recovery among links, issues among unlinked
and issues after removing each linked target and reranking. Use
thresholds unchanged. Verify spectrum decisions against parent tables.

Match coverage within file to the number of unmasked spectrum issues
by keeping highest gap ratios per method over all queries. Share
boundary ties equally. Report any shortfall of positive gaps.
Require >=10 linked and 10 unlinked per date in #2154, strictly more
agreements than spectrum at matched coverage on both dates and clock
readings, greater linked top one than phase scramble, and frozen
agreement >=90%, recovery >=25%, unlinked and masked issue rates
<=10% per date on both readings. Otherwise reject transfer. Zero
issues fail precision. Matched quotas are retrospective. Reused
devices, time disagreements and dependent peaks limit inference.
