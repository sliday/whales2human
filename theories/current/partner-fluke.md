# T01 · Does the other tagged whale's call start the listener swimming?

> **Update.** A [matched-rate design](../failed/partner-strokes.md), checked first on a documented response, scored 32 of these calls and found no excess stroking (p = 0.70). This question is retired for these tags.

**Short answer: inconclusive.** We could test only **5** calls whose pulse interval was consistent with the partner's while the listener rested near the surface. The plan required 15, and all three threshold crossings came from one listener on one day. In all 5, the caller was already swimming. The test cannot separate a cue from a departure both whales had already begun.

## Why this test

[T01](dive-intention.md) asks for a listener whose behaviour was recorded before the call. On four days in 2014 and 2015, two whales of one family wore tags at the same time. A call by one of them is recorded on both tags. The [voice marker audit](https://github.com/DenisSergeevitch/whales2human/pull/71) showed that the wearer label can credit the wrong whale. Here a call counts as the partner's only if its pulse interval on the listener's tag matches the caller's own voice.

The outcome is new to this repository: the **onset of fluke strokes**. A whale swims by beating its flukes up and down, and the tag records each beat as a rhythmic up-and-down acceleration. Earlier listener tests used depth, pitch, roll, heading or acceleration magnitude.

## What we compared

The [plan](../../experiments/partner-fluke-plan.md) was frozen in commit `3b07467` (kept on the fork under the tag `archive/partner-fluke-stacked`), before any stroke measure was computed near a call. One amendment, `757450f`, replaced the tag-release rule before scoring. The original rule cut every record at the start, because whales rest at the surface for longer than 10 minutes. The branch was later rebased onto #71: the amendment text calls the plan commit by its earlier hash, `c814e6c`.

- **Partner call.** A call by the other tagged whale, heard on the listener's tag, whose pulse interval is within 0.10 ms of the caller's voice.
- **Third-whale call.** A call heard on both tags and credited to neither wearer, whose voice matches neither.
- **Eligible.** The listener is no deeper than 30 m, its stroke level stays below the threshold from 30 s to 2 s before the end of the call (the frozen window; the last 2 s are not checked), and it is not descending.
- **Outcome.** The stroke level crosses the threshold within 30 s of the end of the call. The level is a centred 5 s RMS of band-passed acceleration, so a crossing marks when filtered stroking energy passes a per-tag threshold, up to about 2.5 s before or after the first physical fluke beat. It is not the exact onset of swimming.
- **Comparison.** The listener's own rate of starting to stroke at eligible moments within ±10 minutes on the same tag.

| | Partner calls | Third-whale calls |
| --- | ---: | ---: |
| Calls linked on both tags | 112 | 17 |
| Episodes (more than 30 s apart) | 34 | 9 |
| Abstained: listener deeper than 30 m | 21 | 1 |
| Abstained: listener already stroking | 8 | 7 |
| **Eligible** | **5** | **1** |
| Onsets within 30 s, observed / expected from the listener's own rate | **3 / 1.17** | 1 / 0.07 |

Three of the 5 eligible partner calls were followed by strokes, 9 to 14 s later. All three were heard by FORK on 31 March 2015 (sw090b). The listener's own nearby rate predicted 1.17 such onsets. If every call were as likely as the listener's baseline to precede strokes, 3 or more would happen with probability 0.074. The caller was already stroking in the 10 s before each of the 5 calls: PINCHY in four, TWEAK in one. The single eligible third-whale call was also followed by strokes. A 15 s or 60 s horizon and the 29 April 2014 day leave fewer than 15 eligible calls.

**Stricter window (review check).** In 13 of the 591 comparison moments, the level had already crossed the threshold in the 2 s before the moment. Requiring rest right up to the cue keeps the same 5 partner calls and the same 3 crossings, and lowers the expected count from 1.17 to 1.08 (p = 0.057). The verdict is unchanged: inconclusive, 5 of the 15 required calls. Every crossing comes from one listener on one day, so a departure both whales were already starting remains the strongest explanation.

**Caller labels.** "Partner" calls are those whose pulse interval lies within 0.10 ms of the caller's single-credit signature, by the method proposed in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). That is evidence about who called, not certainty: signatures of different whales can lie within 0.06 ms of each other.

| Day | Listener | Eligible partner calls | Onsets | Expected |
| --- | --- | ---: | ---: | ---: |
| 19 Mar 2015 | FORK (sw078a) | 1 | 0 | 0.39 |
| 31 Mar 2015 | FORK (sw090b) | 4 | 3 | 0.79 |
| 1 Apr 2015 | TBB, SAM | 0 | | |

## What we learned

**Most exchanges consistent with the partner's pulse interval between two tagged whales happened at depth.** On 1 April 2015, every partner call reached a listener at 45 m or deeper. On 31 March, all 14 calls heard by PINCHY arrived at 48 m or deeper. A "resting listener near the surface" is rarely present when the other tagged whale calls. This limits any surface-departure test of T01 on these tags, not just ours.

**The available examples point the wrong way for a clean test.** Every eligible partner call came from a caller already swimming. If the listener then started too, a shared departure explains the event as well as a cue does.

## Next test

1. Keep the frozen stroke rule. Allow listeners at any depth, but require the listener to be gliding rather than stroking, as during the descent glides that sperm whales use. Score on deployments not used here.
2. Require the caller to be still at the cue. Only that contrast separates "the call starts the listener" from "both whales were leaving".
3. Candidate data: unused two-tag days in the [S04](../../SOURCES.md#s04-may-recordings) archive, or new CETI multi-tag releases, with callers checked by voice from raw audio.

**What would change our minds.** On new days, a gliding or resting listener starting to stroke after calls from a still caller clearly more often than at nearby times, and more often than after third-whale calls.

[Plan](../../experiments/partner-fluke-plan.md) · [Replay](../../experiments/README.md#partner-call-and-fluke-strokes) · [Log](../../LOG.md) · [Sources](../../SOURCES.md)
