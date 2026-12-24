# Does the gap after the seventh peak transfer to a stereo tag?

Exploratory external check by @alitsvin on sw061b, March 2, 2015.
[#2255](https://github.com/alitsvin/whales2human/blob/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak.md)
improved complete-set predictions between 2018 S04 and 2022–23 Remote.
[#2160](https://github.com/DenisSergeevitch/whales2human/pull/2160)
tested cross-channel matching and #2169 compared two eight-mark
partitions. A local #2167 transfer used these 71 marked windows with
supplied times. No known test of the next surviving peak here. The
stereo tag predates training and is a different device and rate.
No common file digests across 219 S07 and 60 training-panel audio files.
One tag-day only. Channels are paired views, with no identity, wearer,
listener or behavioral inference.

## Recover the original support

Rebuild [#914](stereo_caller_label.py) sw061b sequence, S19A lines
2–219 grouped in first-seen REC order, then numeric Whale and line,
matched to S07 1204–1422 except 1390. Crop starts 0.5 s before row
start and ends 0.5 s after start plus duration. Merge intersecting
crops transitively. Round tag-wide click times (TsTo then cumulative
positive ICIs through nClicks or 40 increments) to 120 kHz, keep times
more than 10 ms from every other mark. For each component choose the
earliest seven consecutive isolated marks spanning at most two seconds
inside one crop with 32 ms before and 8 ms after, lower clip on ties.
Use rounded tag samples minus rounded crop start. Activity clusters
split at >30 s gaps from maximum previous click reach.

Exclude any channel-one [-2,8) ms cut constant, clipped at absolute
.999 or exactly repeated among current or earlier selected cuts. No
retry. Of 148 components 74 had coverage, three clipped, 71 remained
in the local support table. For each keep only the original crop if
the first sample rounded down and last rounded up to 6000-sample
grid points plus 5400 samples each side inclusive fit. No padding
or replacement. Headers give 67 eligible (17 one-row and 50 two-row)
in five activity clusters. All four short cases lacked trailing
context. Keep both channels on the same samples. Flag any clipping
of picked cuts. No outcome-based exclusions.

## Frozen predictions

Repeat #2255 at native rate separately for each channel at context
end. Fourth-order Butterworth bandpass 3–20 kHz, SciPy SOS forward
and backward. Default find_peaks of absolute filtered pressure,
exclude outer 20 ms, descending height, earlier ties, greedy >10 ms
separation. First seven match all marks within 2 ms inclusive for a
complete set. Seventh height divided by median absolute filtered
pressure of entire context, zero for zero median. Gap is natural log
of seventh divided by eighth height, zero when eighth unavailable or
nonpositive. Count and label any short sets, with zero contrast if
fewer than seven. Known count and approximate endpoints are privileged.

Apply both #2255 original models trained on each source separately,
using that source's population scaling, coefficients and prevalence
without recalibration. Primary channel one Brier on all 67. Require
lower error with gap than contrast alone and prevalence for each
source overall and leaving out each activity cluster. Separately
report the #2255 post hoc gap-only model, fitting the same penalized
logistic objective to the pinned source features alone (summed log
loss plus half squared slope, free intercept). Device dependence
or annotation timing may hinder transfer.

Report each cluster, row count stratum and all omissions. Secondary
channel two repeats scores. For pairs with positive eighth heights
show Spearman correlation of log gaps, median absolute gap difference,
and counts both complete, neither and one side. Check distinct PCM
and verify the picks and Brier totals independently. A one-day
result cannot establish calibration on new deployments.
