# Does blind weak retrieval concentrate at the early receiver lag?

Post hoc after seeing hydroblindweak's 29 May and zero June
agreements on below-cutoff queries. #2153 optimized short waveform
alignments for known strong links. #2322 checked raw spectral winners
and early local clocks on strong candidates. Here no score or
selection changes. Use all 638 frozen blind weak winners from #2154
files and flag the same below-cutoff subset separately.

## References

Use absolute peak centers, without correlation-based recentering.
Subtract #2149's 5, 6 or −304 ms in 48 kHz samples. Compare to the
#2322 full early local offset and early two-half drift (known to
agree at 1 ms resolution). For a finer independent clock check use
only the first 20 s of each file. Reproduce the original 8-sigma
detectors and pair A at [3,17) s with B at [2,18) s within 144
samples of the fixed offset. If at least three early matches span
at least 5 seconds, use their median signed residual as a constant
correction. Also take the median of pairwise residual slopes and
median intercept for a drift sensitivity, rounding extrapolations
to nearest sample. Otherwise report missing support for these two
views. Never fit a correction to test times. Check against the
already linked 8-sigma test centers, which are selected by the
fixed timing gate and cannot establish an unbiased distribution.

## Counts

Tabulate signed residual median, quartiles and median absolute
residual in samples for the original 29, early links and late
strong links by file and recorder. Recount all frozen winners
with each clock. Show gains and losses against fixed, the ±144
central count and a wide ±1440 (30 ms) count including its outer
annulus. Count the same central and wide bands after shifting by
−500, −250, +250 and +500 ms. Keep every query in these controls.
Show all, original below-cutoff and file omissions within dates.
Check the direction of central concentration versus each shifted
count and versus the annulus per unit width. No time-based
candidate choice. No event, identity or independent-date claim.
