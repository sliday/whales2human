# A partner's call did not make the listener swim more

**Retired for these tags.** We first checked a listener-response design on a documented response, then applied it unchanged to calls between two tagged whales. When a call was consistent with the other tagged whale's pulse interval, the listener's stroking over the next 30 s was no higher than at moments of the same tag in the same situation: **32 calls, −0.02 per call, p = 0.70**. On the documented response the same design had detected the effect in every random subset of 10 cues.

## Why the earlier tests could not decide

[#76](https://github.com/DenisSergeevitch/whales2human/pull/76) scored only 5 partner calls, because it required a resting listener near the surface. [#89](https://github.com/DenisSergeevitch/whales2human/pull/89) showed that this kind of design keeps only 1 of 31 known sonar and killer-whale exposures, so it could not even be checked on a documented response. The [plan](../../experiments/matched-rate-plan.md) replaces the requirement with **matching**. Each cue is compared with moments of the same animal in the same situation: for the Norwegian whales, behavioural state and recent foraging; for the Dominica tags, depth band, recent stroking and vertical direction.

## Stage 1 · The design sees a known response

| [Norway sonar and killer-whale data](../../SOURCES.md#s23-norway-sonar-states) | Scored | Buzz minutes, observed / expected | p |
| --- | ---: | ---: | ---: |
| Exposures | 13 of 31 | 4 / 19.2 | **0.0006** |
| Controls (ship approach, noise playback) | 4 of 4 | 3 / 3.9 | 0.49 |

18 exposures abstained, as the plan requires them to be counted. 16 are the 2005 sonar runs, whose tags have no unexposed minutes. The other two: sw08_152a minute 276 has only 4 matching reference minutes, and sw09_142a minute 563 has none even after relaxing the stratum to state alone. 13 + 18 = 31. In random subsets the design reached p < 0.05 in 60 % of draws with 5 exposures and in 100 % with 10.

## Stage 2 · Partner calls on two-tag days

Days, voice rules and stroke detection are as in #76. Strokes are the rhythmic up-and-down acceleration of fluke beats.

| | Calls scored | Stroking in next 30 s, observed vs matched | Excess per call | p |
| --- | ---: | --- | ---: | ---: |
| **Partner** (other tagged whale) | 32 | 0.518 vs 0.539 | **−0.021** | **0.70** |
| Third whale (untagged, heard on both tags) | 9 | | +0.232 | 0.004 |

**Partner calls by day:**

| Day | Calls | Summed excess (X) |
| --- | ---: | ---: |
| 19 Mar 2015 | 3 | +0.38 |
| 31 Mar 2015 | 18 | +0.54 |
| 1 Apr 2015 | 11 | −1.59 |

1 April 2015 (11 of the 32 partner calls) is one of the six dates already scored in F04, so it is a reanalysis, not fresh evidence.

Without 31 March: 14 calls, p = 0.93. The caller was already stroking before 31 of the 32 calls. Two partner calls abstained, because fewer than 20 matched moments existed.

**Verdict under the frozen rule: fail.** Partner p ≥ 0.05, and the Stage 1 calibration showed the design reaching p < 0.05 with 10 cues, fewer than the 32 scored. A second implementation written only from the plan reproduced both stages.

## What it does and does not show

- In these data, no increase was detected in how much the listener swam over the 30 s after a call from the other tagged family member, beyond what its depth and movement already predicted. The test is one-sided. On 1 April the calls were 0.145 per call below their matched moments. Stage 2 could have seen an average excess above about 0.064 per call (p < 0.05; the matched null has a standard deviation of about 0.040 per call over these 32 calls). The Stage 1 calibration measures a different response.
- The calibration used a different response: foraging, in one-minute bins, after loud sounds. A subtler coda effect on swimming could be smaller than the one this design detected.
- Calls from **untagged** whales were followed by more stroking than expected (exploratory). The pattern is 9 calls on one day and two listeners. Two of them fall within about 2 s of a partner call. It could reflect approaching whales rather than a message. It needs its own plan and new days.
- Three days, six tags and one social unit. Not a statement about the species.

**Next test.** Freeze the matched design and the third-whale contrast, and score them on two-tag days not used here. [S04](../../SOURCES.md#s04-may-recordings) tag audio or new CETI releases, with voices measured from raw audio.

[Plan](../../experiments/matched-rate-plan.md) · [Replay](../../experiments/README.md#matched-rate-test) · [Earlier test](../current/partner-fluke.md) · [Positive control](positive-control.md) · [Log](../../LOG.md)
