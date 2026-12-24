# Do the two tags agree about a late arrival on this particular click?

2026-12-24 · @mussolene with Codex · [S04](../../SOURCES.md#s04-may-recordings)

Exploratory. Same day and clips as [T-749](../../theories/current/two-tag-labels.md) and [#2546](https://github.com/DenisSergeevitch/whales2human/pull/2546). We saw the timing and late arrivals on eight alternating peaks in a15/b19 before this plan. No withheld date, biological forecast, speaker, listener or behavioral outcome. A repeatable source tail, a common boundary or slow movement could make unrelated clicks in one train agree. Test exact pairing against the same local trains before interpreting any shared path. Compare [#2397](https://github.com/DenisSergeevitch/whales2human/pull/2397) on passive decay.

## Reuse the peak screen from #2546

Use the complete May 20, 2018 60 kHz mono FLACs sw140a_Coda_15 with sw140b_Coda_19 and sw140a_Coda_16 with sw140b_Coda_21. Treat both pairs as one reused encounter. No worksheet times. Decode with ffmpeg to float32. Use SciPy defaults throughout. Filter the whole file forward and backward with a third-order Butterworth bandpass (SOS, 2 to 25 kHz). Take the square root of the nonnegative three-sample moving mean square. Divide peak heights by the larger of 1/32768 and the 1001-bin running median of maxima over complete nonoverlapping 60-sample bins from sample zero. Use find_peaks on the envelope with distance 2400. Keep indices strictly above 1700 and below length minus 800 with contrast above 5.

Add -71441 and +1096474 samples respectively to B for matching. Use absolute difference strictly below 720 samples, lower contrast at least 30, higher at least 300. No drift correction. Require 60 preceding and 2760 following samples on each channel. Start a new group at a file change or A gap over 0.5 s. Keep groups of at least three. No outside labels.

## Predict a closer match for the actual pair

Refilter decoded audio as above with upper edge 19.5 kHz. For each channel independently, correlate samples [-18,30) around the peak against copies displaced by 780 to 2699 samples inclusive. Use absolute real normalized correlation times window norm divided by the largest displaced norm (equivalently absolute dot product scaled by reference norm and largest displaced norm). Floor denominator at 1e-20. Take maxima in 64 consecutive half-ms bins starting at 13 ms.

Adapt the local transition search from [Project CETI](https://github.com/Project-CETI/Sperm_whale_localization/tree/cc24c43284ac3bacfaa36bf073da4d8af551f0a0/Functions) to delay instead of depth and range. Within each group maximize the sum of bin scores with steps of at most two bins, all states retained, lower index wins ties at each backtrace. No channel sharing until comparison. No assertion that a forced path is a reflector.

Score the fraction of clicks whose two selected bins differ by at most two. Compare with the mean over all nonzero cyclic rotations of B within each group, weighted by click count. Report raw counts and equivalent rotated counts per scene. Require a strict improvement in each scene, otherwise retire that prediction. Repeat without smoothing (independent best bin) and report groups as units. This is a retrospective path, available at group end. Even a pass cannot establish a shared target or remove the effect of smooth motion. A synchronized third receiver and depths would test geometry.
