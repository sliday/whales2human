# Other whales' calls were not followed by more stroking on new tags

**Retired.** [#106](https://github.com/DenisSergeevitch/whales2human/pull/106) found, as an exploratory side result, that calls from untagged whales were followed by more fluke stroking than the listener's matched situation predicted (9 calls on one day, p = 0.004). We froze that design and applied it to the **12 tags #106 did not use**. The wearer's own calls served as a decoy. **After 154 calls by other whales, the listener's stroking fraction over the next 30 s was no higher than in the same situation without a call:** 0.352 against 0.356, −0.003 per call, p = 0.57. The wearer's own calls showed nothing either (p = 0.38).

## Test

The [plan](../../experiments/other-voice-strokes-plan.md) was frozen in commit [`1f5d04d`](https://github.com/siriusfreak/whales2human/commit/1f5d04d), before any stroking was computed around calls on these tags. This rebuilt branch adds plan and result in one commit; the plan text is unchanged from `1f5d04d`.

- **Other-voice cue.** A non-focal coda whose pulse interval lies more than 0.10 ms from the wearer's voice ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)).
- **Decoy.** The wearer's own codas.
- **Outcome.** The fraction of the next 30 s spent stroking.
- **Comparison.** Moments of the same tag in the same depth band, recent stroking and vertical direction, away from any call, as in #106.

| | Calls scored | Stroking, observed vs matched | Per call | p |
| --- | ---: | --- | ---: | ---: |
| **Other whales** | 154 | 0.352 vs 0.356 | −0.003 | 0.57 |
| Wearer's own calls | 154 | 0.420 vs 0.414 | +0.006 | 0.38 |

Reference moments exclude anything within 30 s of a cue time (the end of an other-voice or own call), as planned. An earlier version measured that exclusion from every coda's onset instead. It is kept as a sensitivity analysis: 150 and 152 cues, p = 0.57 and 0.44. The two differ at boundary cases such as sw061b sample 81750, which is 310 ticks from a coda's onset but 300 from its end.

| Date | Other-voice cues | X |
| --- | ---: | ---: |
| 2014-04-16 | 9 | −0.108 |
| 2014-04-24 | 5 | −0.323 |
| 2014-04-29 | 10 | +0.524 |
| 2015-03-02 | 56 | +0.587 |
| 2015-03-26 | 33 | −1.879 |
| 2015-04-07 | 3 | −0.353 |
| 2015-04-10 | 20 | +0.719 |
| 2016-04-12 | 14 | +1.443 |
| 2016-05-12 | 4 | −1.126 |

- **Coverage.** 12 tags from 9 dates, 2014–2016. sw078b, sw114a and sw115b were excluded for lacking a voice signature.
- **Per tag.** 7 tags have at least 5 calls; the sum is positive on 3 of them.
- **Development dates alone.** Four of the nine dates (2015-04-07, 2015-04-10, 2016-04-12 and 2016-05-12; 41 of the 154 other-voice cues) are from the period already scored in F04, so they are a reanalysis, not fresh evidence. On the five development dates alone: 113 other-voice cues, −0.011 per cue, p = 0.69 (own calls: 125 cues, p = 0.70). On the four later dates: 41 cues, +0.017 per cue, p = 0.30. The own-call decoy on those later dates gives +0.074 per cue (p = 0.037, 29 cues); this split was added after the review and is not a test.
- **Without sw061b** (56 calls): p = 0.71. The planned seed (2) is used here too; an earlier version used seed 4.
- **Abstentions.** All were for fewer than 20 matched moments.
- **Verdict under the frozen rule: fail.** The #106 Stage 1 calibration showed that the design detects a known response in every 10-cue subset.
- **Independent check.** A second implementation written only from the plans gave 150 calls and p = 0.54 with onset-based exclusions. It returned the same verdict under its alternative readings of the episode and exclusion rules.

## What it means

- Taken with #106 (32 partner calls, p = 0.70), no excess stroking was detected over the next 30 s after either the other tagged whale's calls or untagged whales' calls, beyond the listener's depth and movement. A p value of 0.57 does not show a zero effect.
- The earlier signal was a small-sample exploratory result, and it did not survive a test on separate tags. Some whales recur across tags, so these are separate encounters, not separate animals.
- This retires this forecast only: the stroking fraction over 30 s after a call, against matched moments. Slower or rarer responses, other measures of swimming and other behaviours remain untested.

[Plan](../../experiments/other-voice-strokes-plan.md) · [Replay](../../experiments/README.md#other-voice-strokes) · [#106 result](https://github.com/DenisSergeevitch/whales2human/pull/106) · [Log](../../LOG.md)
