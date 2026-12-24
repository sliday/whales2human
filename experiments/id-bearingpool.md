# Does stereo delay select useful earlier codas?

**The planned rule failed.** On 111 codas in five activity clusters, choosing by interchannel delay reduced mean squared profile error by 1.21%. Choosing by received level reduced it by 3.39%. Omitting cluster 2 reversed the delay gain to a 2.08% loss. These are reconstruction errors on one recording day. They cannot establish who called.

[Plan 7966e496a](id-bearingpool-plan.md) · [Cluster losses and omissions](id-bearingpool.txt) · [Channel one](id-bearingpool-ch1.csv) · [Channel two](id-bearingpool-ch2.csv) · [Recount](id-bearingpool-check.txt)

## Why the task changed

[#1814](https://github.com/DenisSergeevitch/whales2human/pull/1814) found a gain when grouping clips by supplied identity. Its 2005 clips are mono and [#1535](id-outsiders.md) found nearly identical channels on the later clips. We cannot directly repeat that identity test with directions. Instead we ask whether stereo similarity picks a prior opening that helps reconstruct the final two clicks of a separate coda. Unlike [#1453](id-stereo.md) and [#1468](id-stream.md), we pool across complete codas. A delay is only one projection of arrival direction. Motion changes it, two sources can share it and channel effects can persist.

## Offline test

Reuse the [#914 join and delay estimator](stereo_caller_label.py) on sw061b, 2 March 2015. The tag and annotations cover the same events. Of 218 joined codas, 16 were short or incomplete, 30 failed isolation, five clipped and three failed delay checks (first failing screen). Of 164 usable, 111 had at least two usable predecessors in the same REC ending 20 ms to 10 s before onset. The target's last two clicks affect eligibility and scoring only. Annotated positions, the join using local Whale order and ending quality are supplied. No autonomous detection, independent source verification or recipient forecast.

Use the first two clicks to select the earlier opening and average the two openings equally. Compare with the last two clicks by summed squared difference across 30 coordinates, averaged within clusters and then equally across clusters (38, 9, 19, 4 and 41 targets, 30 s gap rule). Earlier openings recur. There is no independent test date.

| Selection | Channel 1 error | Reversed channels |
|---|---:|---:|
|Current opening alone|0.167998|0.173512|
|Nearest stereo delay|0.165969|0.166226|
|Nearest received level|0.162310|0.160163|
|Nearest opening profile|0.156677|0.167078|
|Most recent|0.217171|0.216661|
|Uniform prior, expected loss|0.213291|0.213766|
|Delay within 2 µs, else single|0.170032|0.170491|

Delay improved 50/111 individual targets. Of 41 decisions where level and delay selected different predecessors, only 13 improved over single with delay. Equal-cluster error on these 41 rose 21.66%. The selected earlier coda shared the annotated role on 94/111 delay choices and 98/111 level choices. Role can reflect level and groups all other animals together. The reverse channel is another view of the same clicks.

## Implementation and follow-ups

The [initial implementation](https://github.com/alitsvin/whales2human/blob/9ec82ff7f22648ab9bdfff15ecdba01a4fb47505/experiments/id_bearingpool.py) settled details absent from the plan. Filter each local cut from 6 ms before to 12 ms after annotation with a fourth-order 2–45 kHz Butterworth forward and backward. Find maximum summed absolute amplitude within ±2 ms. Use natural log of larger absolute channel value there. Apply #914 M1 on 120 samples around that peak. Reject correlation below .7, boundary estimates and raw absolute values ≥.999 in the 10 ms profile cut. Check other annotations within 12 ms of the annotated click. For each profile use unnormalized autocorrelation lags 240–599 at 120 kHz, maxima in consecutive groups of 12, subtract the mean and normalize to unit length. Average two profiles per opening or ending.

[Additional plans](id-bearingpool-control-plan.md) · [All variants](id-bearingpool-controls.txt). Widening filter context retained 111 and the same rounded losses. Also checking peak isolation retained 110 with delay error 0.169312 against 0.171143 alone. Dropping ending checks for previous codas only retained 111, with delay 0.163138 and level 0.159207.

Giving the prior 25% weight after seeing the primary result lowered channel one error to 0.148769 for delay, 0.145886 for level and 0.147222 for profile. Even uniform selection reached 0.160558. Shrinking toward zero gave 0.187750. Level also led on the reversed channel. This suggests testing lighter pooling on independently localized animals across days. It does not isolate a directional advantage or justify using these weights for identification.

## Replay

Follow [#1453 input setup](id-stereo.md#replay) and the [220-file manifest](stereo-caller-label.sha256). Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0, a2e5d6dd, clips 1204–1422 (1390 unused). Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), aab40e2b, retagged table. No input audio or table redistributed. Tested with Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1. From repository root compare stdout with the linked counts. The first command regenerates both CSVs. The last independently aggregates them using the standard library, sharing the waveform extraction.

~~~sh
python3 -IB experiments/id_bearingpool.py ../inputs
python3 -IB experiments/id_bearingpool.py ../inputs --controls
python3 -IB experiments/id_bearingpool_check.py
~~~
