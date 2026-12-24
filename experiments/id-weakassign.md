# A channel 2 alignment transfers, but often misses the ungrouped peak

Local [plan](id-weakassign-plan.md) · [Code](id_weakassign.py) · [Support](id-weakassign-support.csv) · [Offsets](id-weakassign-trace.csv) · [Contrasts](id-weakassign-contrasts.csv) · [Dates](id-weakassign-summary.csv)

Of [weakarray](id-weakarray.md)'s 89 transfer events near an
ungrouped peak, 83 had at least one shifted control also near
such a peak and outside every automatic SW track. Their average
absolute correlation on channels 1, 3 and 4 was 0.355 at the
chosen alignment versus 0.134 for controls. **Only 43/83** of
the aligned centers were within 1 ms of an ungrouped B peak
versus 37.6% averaging controls per query. The waveform result
cannot reliably identify which peak produced the agreement.

## Frozen cross-channel check

Use early unique matches within 5 ms to estimate each channel's
median delay from channel 2 within each receiver and linked
track pair. Every eligible block had at least four. On each
later target and control search ±10 ms on channel 2 only.
Carry that single alignment to the other three channels with
the frozen offsets. No later adjustment on those channels.
The initial tracks used all channels, so this tests internal
agreement with shared hardware and selection.

| Transfer | Queries | Target | Shifted | Difference | Pooled difference |
|---|---:|---:|---:|---:|---:|
| Chosen-track positives |694|0.4635|0.1556|+0.3079|+0.3729|
| Ungrouped peak |83|0.3551|0.1343|+0.2208|+0.1778|
| No nearby peak |7|0.3312|0.1097|+0.2215|+0.1645|
| Guarded positives |255|0.4662|0.1536|+0.3126|+0.3785|
| Guarded ungrouped |32|0.3560|0.1447|+0.2113|+0.1742|
| Guarded no peak |2|0.0891|0.1237|−0.0346|−0.0346|

Average within block, then file, then date. The 83 queries
spanned 35 blocks, nine files and four dates. The excess was
0.223, 0.204 and 0.235 on channels 1, 3 and 4 respectively.
Leaving out each date yielded 0.182–0.249 for ungrouped peaks
and 0.286–0.327 for the positive control. The [11.02,13)
guard left 0.178–0.239 for ungrouped peaks. The planned sign
checks passed. Just two guarded no-peak cases preclude a
corresponding claim below the channel 2 detection threshold.

The separate clock-screen files contributed 112 positives
(+0.234) and 20 ungrouped (+0.197). These comparisons do
not control amplitude, propagation, selection into a track
or interchannel dependence. No species or caller is verified.

## Replay

Use the [weakarray](id-weakarray.md) environment, #1600 FLACs,
automatic marks and #1622 peak tables. Credit University of New
Hampshire and JASCO [ADEON recordings](https://doi.org/10.25921/0ysj-0c90)
and Martin and Miksis-Olds [hourly detections](https://doi.org/10.6084/m9.figshare.16595684.v2).
Run `python3 -IB experiments/id_weakassign.py ../inputs` after
weakarray. An optional second argument specifies its support CSV.
All scored channel 2 target maxima matched the previous run
exactly. Among guarded queries, even the earliest shifted
B center was later than 9.52 seconds within the block, beyond
the original early search.
