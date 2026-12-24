# Post hoc equal-distance cross-window check

After seeing trailing-to-trailing rank 56.66% on transfer versus
51.49% on interior, ask whether one recorder's center also picks out
the other recorder's trailing cut. Same observations, offsets, flags
and spectra as the [primary comparison](id-pulsebackground-plan.md).
This is a diagnostic on selected candidates. No echo or direction
of propagation can be inferred.

In each direction use a center query and search all other-recorder
cuts at one common offset from their respective centers, first −8 ms,
then +8 ms. Compare with center to center. Each flank is equally far
in nominal time from its own mark. Same nominal distance cannot rule
out unequal timing residuals, peak widths, selection on a loud center
or different adjacent arrivals. Keep both panels separate and use
all paired rows, then summarize only unflagged queries with the full
competition set. Keep primary weights and date omissions.

Report rank and nearest-time competitor wins as before, computing
proximity on the candidate receiver. To remove an additive spectral
profile shared throughout the block, for query i and alternative j
score the sign of (center_i − center_j) dot (flank_i − flank_j)
across receivers. Positive means that joint assignment wins over
swapping the two flank labels in squared distance. Half ties at
absolute dot ≤1e−9. Average over all other j. This contrast cancels
fixed receiver and window profiles and treats both assignments at
equal nominal offsets. It cannot remove changing SNR or serial
dependence. The centered log bands already remove scalar amplitude.

Only describe a reproducible trailing preference if rank and swap
score at +8 ms both exceed 0.5 and their −8 ms counterparts in both
directions in both panels, after each date omission on full data and
on the unflagged aggregate. Show nearest and all failures separately.
No additional displacement or waveform selection.
