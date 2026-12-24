# Does a channel 2 waveform alignment agree on three other channels?

Local transfer of weakarray. #1615 and #1622 filtered ungrouped
peaks and scored them against automatic tracks. #2187 compared
delay groups in separate channel pairs. Here hold the alignment
selected on channel 2 fixed across both BLE receivers. Existing
tracks used all four channels, so the check is conditional rather
than an independent label. Of 89 transfer misses with any nearby
ungrouped channel 2 peak, 83 have at least one matching control
on four dates. The stricter time guard leaves 32. Require at least
15 with early correction support on three dates before scoring.

Freeze weakarray's 15-second blocks, [2,7) AMAR384 links and
[8,13) queries. For each linked track pair within block identify
unique one-to-one early marks within 80 samples of predicted
AMAR705 times. Require at least four, as in #1600. For each
array independently estimate the offset of channels 1,3,4 from 2
by the maximum absolute Pearson correlation at integer shifts
−8..8 samples around the respective early mark. Use the same
160-sample [-32,128) window at 16 kHz as weakarray. Freeze the
per-channel per-array median over these early pairs rounded to
the nearest sample (even ties). No late channel corrections.

Use the same fourth-order 2–7.2 kHz forward/backward Butterworth
on 1600-sample excerpts. Independently for target and each
control select the highest absolute channel 2 correlation over
±160 samples of the frozen prediction, earliest tie. For each
other channel shift the A and B waveform cuts by their frozen
respective offsets. Use the single chosen B alignment unchanged,
without another maximization. Average absolute correlations across
the three checks. Also count whether the resulting channel 2
center falls within 16 samples of an ungrouped B peak (#1615
tolerance). This is a timing diagnostic, never a selection rule.

Primary targets and controls need a channel 2 peak within 160
frames but no SW track mark on any B track within that window.
Use the same shifts ±250, ±500 ms, requiring at least one eligible
control. Repeat where neither side has a B peak or SW mark.
Use weakarray's positive tracks with all four shifts separately.
Separate transfer and clock screen and [11.02,13) guard.
Average within query then equally within block, file and date,
also show pooled rates and omissions. Require positive excess
on positive controls and primary held channels on each supported
date omission and under the time guard. Do not equate aggregate
agreement with assigning a particular peak to a caller.
