# Which one additional peak recovers more quiet-row marks?

@alitsvin with Codex. #2249 reordered unsuppressed peaks, #2254 chose
a member of the seven to inspect, and the local repairbound audit
used an ideal reviewer to replace an unmatched member. Here append
one candidate without removing any original selection. #2283 and
#2285 found quieter-row losses. Prior results on these reused windows
are known. This is a fixed review budget, not measured human behavior.

## One additional pick

Use all 1,510 Remote and 1,147 S04 eligible seconds of
[#2262](https://github.com/alitsvin/whales2human/blob/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-plan.md).
No change to the original k=1..12 picks or greedy height suppression.
Every second has 13 survivors and 1,448 / 1,135 have at least two
remaining alternatives. No use of labels, levels on supplied marks,
or worksheet counts in selection. Conditioning on 1..12 entries
remains a limitation. Clip flags do not change eligibility.

Replay the first channel ±20 ms reflect-padded context, fourth-order
Butterworth 3–20 kHz SOS forward/backward. Verify all 13 heights and
times. Compare the next height rank k+1 with highest peak amplitude
divided by RMS of that same filtered waveform in [-15,-5) ms relative
to each remaining survivor up to rank 13 inclusive (#2249 direct
summation, no threshold, zero score at zero RMS, earlier ties).
Identical choices count in both denominators. Do not select by rank
after inspecting performance.

## Scoring and failure

Match each peak within ±2 ms to the nearest target in that second,
one unit divided equally over exact distance ties as in #2283.
Suppression >10 ms prevents repeated credit for one mark. Primary
endpoint is total additional credit to the quieter row among 316
Remote and 257 S04 #2283 paired seconds with distinct internal
medians. Compare on the 107 / 131 externally ordered #2285 primary
seconds using that ordering separately. Record louder-row gains,
same picks and paired wins and losses. No row or pick implies identity.

Across all seconds report additional matches, unmatched extra picks,
coverage of every target before and after the addition even if other
picks remain, newly complete windows and exact sets with no excess.
Count all surplus unmatched picks separately. Report by file and
day group and after dropping each day. Require more quiet credit
with contrast on both internal panels, same direction on both
external subsets, no reduction in total added matches or newly
complete sets in either corpus, and positive internal quiet gains
after every date-group omission leaving >=20 paired seconds.
Remote includes filename proxies, S04 only two dates. No interpretation
of off-target picks as noise or unmarked intervals as empty audio.
