# Can an impulse retrieve its simultaneous counterpart without timestamps?

[HydroMoth](https://doi.org/10.5281/zenodo.17282717) extension of
[#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149).
[#1608](https://github.com/DenisSergeevitch/whales2human/pull/1608)
and [reciprocal matching](id-mutual-plan.md) tested separated track
summaries. Here rank individual simultaneous transients across devices.
No source, identity or biological click truth. The reference links
come from timing alone.

Keep #2149's preprocessing, detection and fixed +5, +6 and −304 ms
offsets. Calibration uses seconds 3–17 of the first WAVs only. Replay
the known first windows at seconds 23–52. Primary held-out windows
are the next full 55 s WAVs at UTC 09:27, 09:56 May 12 and 12:57
June 13, 2024. Same seconds 23–52, no re-alignment or retries.
Hold all three next files unopened until the plan is fixed.

Each 48 kHz peak in that interval with a counterpart within 3 ms
after correction becomes a query. Use every second-recorder peak in
the same interval extended by one second either side, requiring at
least three candidates. Do not select candidates using the query
time. Report anchor and target coverage. Rank by cosine distance
of #2149 lag profiles, absolute strongest lag difference, absolute
log RMS difference, or cosine distance between Hann-windowed FFT
magnitudes at 3–20 kHz. Same 10 ms demeaned windows for all. No
ordering, clock, rhythm or neighboring features in ranking.

Score top one with fractional credit for ties. For rejection use
best-versus-second gap divided by second distance (zero if tied).
Remove the temporal counterpart and rerank. Per method pool only
first calibration masked trials across windows. Require >=10 and
freeze the upper 95th percentile (higher order statistic) of gap
ratios. Accept only strictly above it on intact and masked lists.
If calibration is insufficient report ranking alone.

Report every window separately and equal window means within date.
Require >=10 targets per held-out window, profile top one higher
than each comparator per window, >=90% precision and >=25% correct
per query with <=10% masked issues on each held-out date. Separate
replays from held-out tests. No tuning. Two dates share hardware.

## Diagnostic after observing perfect June spectral ranking

Keep all next-window candidate lists, clock links and thresholds fixed.
Move both feature windows 30 ms earlier than the detected marks to
test whether the local background can retrieve the same links.
This comparison does not select a replacement metric.
