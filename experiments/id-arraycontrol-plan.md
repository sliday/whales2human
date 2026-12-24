# Does a nearby off-peak delay also carry the selected group?

After #2187's 80.375% balanced lag recovery and 49.413% mean shifted
score. That control moved late samples by at least 250 ms and retained
on-peak early references. [#1668](id-driftvoice-plan.md) included
earlier spectra on a different array. Here re-extract both early and
late delays just outside each selected impulse, including the second
side, in the same 15 s BLE excerpts. Test a local environmental or
instrumental explanation for apparent separation. The two July dates
were salient before planning. An earlier local 18-date pilot suggested
strong raw channel correlation can disappear after filtering. Exclude
that pilot entirely.

## Frozen marks, pre/post feature extraction

Use all 366 marks and 183 late targets on the five #2187 dates.
Every supplied center is >=480 samples from any other in its file,
>=470 from the half boundary and >=589 from file ends. At each center
and +/-160 samples (10 ms at 16 kHz), use #2187 normalized delay
correlation for channel pairs 1/2 and 3/4. The 144-sample spans at
all three locations are disjoint, including across selected marks.
This does not remove other arrivals or tails of the selected impulse.
Keep #2187 fourth-order zero-phase 2–7.5 kHz filter, integer lags
-8 to 8, 128-sample central cut, first maximum, no rejection.

Keep channel 1/2 on-peak group assignments fixed. Require exact replay
of #2187 primary lags, credit and level. For each offset separately
fit early group medians on 3/4, score late marks at that offset,
ties half, average recall over groups then dates. Repeat with channel
3 log RMS and as a diagnostic channel 1/2 lag. Also apply on-peak
early delay references to late side cuts and report shares with
correlation >=.6 on both pairs. Secondary quiet check: for each
offset exclude marks when channel 1 Hilbert envelope anywhere in
the 144-sample side span reaches the original per-second 12 dB
threshold, before refractory suppression. Refit early medians and
rescore peak and side on the identical subset. Require >=2 early
and >=2 late per group per side per date or report unsupported.

## Channel and date dependence

Report each date and instrument, equal-date means, omit each date,
combine July 3/4 as one block and separately omit both. Compare
zero-lag Pearson correlations of all six channel pairs in raw, <1 kHz
and working bands and maximum absolute working-band correlation
within +/-8 samples. Check exact raw duplicates. At the selected
event and side cuts report agreement of lag groups between pairs
by early-to-late classification only. Delays need not correspond
one-to-one across different baselines.

Call a substantial local alternative if either side reaches >=70%
balanced recovery and comes within 10 points of peak, on the full
panel or on July 3/4 together. Report these comparisons separately.
A peak-specific advantage requires >=10 points over each side on both
sets, positive after each date omission and excluding both July dates,
and both quiet sides supported and positive on both July dates.
Otherwise leave the mechanism unresolved. Reused equipment, nearby
episodes and filtered samples do not imply independent recordings or
validated biological sources. No threshold selection or new data.
