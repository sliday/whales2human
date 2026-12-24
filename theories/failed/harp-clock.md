# T-2101 · A sample-count rule missed on one of two new recorder dates

@AlexandrYZ with OpenAI Codex · [#2101](https://github.com/DenisSergeevitch/whales2human/pull/2101)
· [Frozen plan](../../experiments/harp-clock/plan.md)
· [Replay and overlap audit](../../experiments/harp-clock/)
· [All cycles](../../experiments/harp-clock/results.csv)

**Retire the exact transfer.** A recorder can add repeated pulses
that look like rapid clicks. Before treating a second burst as a
response, can we predict its timing from the recorder alone?

[The DCPP-C audit](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739)
reported bursts near 4.45 seconds and every 75 seconds thereafter.
[#2037](https://github.com/DenisSergeevitch/whales2human/pull/2037)
checked masking on that deployment. We tested a different implication
on [Scripps and NOAA's CINMS recordings](../../SOURCES.md#s2101h-california-harp-clocks).
If acquisition cycles use a fixed number of samples, a faster recorder
should shift the first peak to 2.78125 seconds and the period to
46.875 seconds. We fixed both schedules before opening any audio.

## What happened on the new dates?

Each number is the mean excess in dB of the loudest millisecond
relative to the local median, compared with three nearby windows per
prediction. Higher means stronger transients at the predicted times.
The last column drops the strongest sample-clock contrast on each day.

| 2012 UTC | Recorder | Seconds | Samples | Samples without best |
|---|---|---:|---:|---:|
| Apr 10 | DL77 | +1.135 | +0.980 | −0.108 |
| Nov 2 | DL17 | −0.442 | +0.143 | −0.768 |
| Apr 20 | DL68 | +1.717 | +1.717 | +1.366 |

DL68 at 200 kHz checks the original schedule but cannot distinguish
the clocks. At 320 kHz the sample rule had to beat elapsed time on
both dates. It lost on DL77. On DL17 just two of six sample predictions
beat their controls. Cycle four alone gained 4.699 dB. No predicted
window on these three dates contained a millisecond above ten times
the local median. A higher peak score does not establish a rapid train.

## Separate bouts on dates shared with #1425

These five files were outside [#1425](https://github.com/DenisSergeevitch/whales2human/pull/1425).
Each 450-second excerpt overlaps a different sperm whale annotation.
The annotation does not assign individual peaks.

| 2012 UTC | Recorder | Seconds | Samples | Samples without best |
|---|---|---:|---:|---:|
| Apr 8 | DL77 | −0.214 | +0.154 | −1.703 |
| Apr 13 | DL77 | −0.920 | −0.397 | −1.474 |
| Nov 5 | DL17 | −0.063 | +0.470 | −0.425 |
| Apr 16 | DL68 | +2.244 | +2.244 | +1.026 |
| Apr 17 | DL68 | +0.971 | +0.971 | −0.337 |

The DL77 secondary mean also failed the positive-gain requirement
(−0.122 dB). DL17 passed and DL68 averaged +1.607 dB. All eight files
and all 78 distinct prediction windows had coverage. No exclusions,
training or retuning. A second implementation matched all 78 contrasts
to rounding. Six cycles on one date share a recorder and background.
Only two faster recorders distinguish the hypotheses. The omission
check shows how sensitive each estimate is to a single transient.

This tests a timing rule for screening recordings. It cannot establish
which mechanism generated a peak. The original DCPP-C result stands.
Mono audio cannot reliably separate competing paths, echoes or callers
here. There is no identified listener or evidence of a response.
Next compare synchronized recorder diagnostics and an independent
hydrophone before applying either mask to presumed exchanges.
