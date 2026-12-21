# Do the clicks predict what another whale does next?

**We found no reliable improvement from click spacing in the two new forecasts.**
We tested the presumed recipient's next movement and the opening of its next call.
The strongest apparent gain came from a forecast that projected an ascent past the surface.

@sliday · 20 December 2026 · [Research log](../LOG.md) · [Data and credits](../SOURCES.md)

## Follow-up on 21 December

We found that 25 of 63 improvements in the [vertical gap](../theories/failed/vertical-gap.md) hid a worse forecast for the possible recipient.
On [one Gulf trio](../theories/failed/gulf-range.md), a fixed approach after possible feeding creaks missed our 5% target at all 21 clock settings.
Neither test establishes who moved toward whom.

The same March opening also reversed the [turn comparison](../theories/failed/coordinated-turns.md) when we removed it.
The possible recipient's negative turn scores began before its tag recorded the opening.

## One call changed the depth result

On 19 March 2015, a tag measured a depth of 1.01 m at click five and 0.93 m 20 seconds later.
The speed forecast put the wearer 6.41 m above the surface.
With a correction from all four gaps, we predicted 1.80 m above the surface.
That single improvement exceeded the total gain across 137 calls.

| Forecast | Speed alone | Speed plus a constant | Speed plus gap proportions |
| --- | ---: | ---: | ---: |
| Original, 137 openings | 7.469 | 7.647 | **6.101** |
| Omit this call and refit | **5.282** | 5.342 | 6.369 |
| Require agreement on the entire call | **5.337** | 5.398 | 6.466 |
| Limit forecasts at the surface | **4.748** | 5.034 | 5.086 |

We report mean squared error in m². Lower is better. We gave each of four dates equal weight.
We fitted corrections on the other dates. We chose the surface check after we saw the original scores.
See [the call, the counterfactual and all four partial matches](../theories/failed/speed-correction.md).

## The two new tests

Both use the fraction of time between clicks one and five that elapses before click three.
We chose that fraction after the earlier rhythm test. We saved each plan before we scored its prediction.

| Prediction | Evidence | Conclusion |
| --- | --- | --- |
| [Depth change over 20 seconds](../theories/failed/paired-motion.md) at click five | Both tags recorded the opening. On 137 calls, adding the fraction raised error from 8.590 to 9.668 m². | We retired this update. We counted 19 runs. Most adjacent forecasts overlapped. |
| [Change in the wearer's next opening](../theories/current/early-share.md) at its first click | With prior movement and pace, we gained 2.76% on 89 returns and 0.48% on 23 later returns. | We required 5%. Repeating the wearer's last fraction beat the update in both samples. |

We used the [S01 dialogues](../SOURCES.md#s01-dominica-dialogues), [S06 sensors](../SOURCES.md#s06-depth-and-posture)
and [S19A annotations](../SOURCES.md#s19a-retagged-deployment). S22 is another path to S19A.
We checked calculations in separate implementations. Several tests use the same recordings.
Two tags that record one call do not supply two independent events.

We also replayed [@vezmenov's first-gap test](../theories/failed/latest-gap.md) from [PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5).
On 213 development returns, repeating the wearer's last gap gave 17.68 ms mean absolute error against 34.92 ms with the update.
On 61 May returns, the corresponding errors were 19.49 and 44.62 ms.
This forecast starts at the other voice's second click. Our spacing forecast starts at the wearer's return.

We replayed [@DenisSamilton's acceleration test](../theories/failed/acceleration.md) from [PR #18](https://github.com/DenisSergeevitch/whales2human/pull/18).
On 64 fast openings, a fixed 25% increase in predicted acceleration helped 26 times and hurt 38 times.
That test measures acceleration. Our paired test measures a change in depth.

## Earlier results on this branch

| Question | Result |
| --- | --- |
| [Does a fast opening predict a dive?](../discoveries/dive.md#hold-earlier-movement-fixed) | Earlier speed and speed plus sound each scored 43/45. We found a fast mark before [1 of 87 departures](../theories/failed/fast-departure.md) and after 16. |
| [Does depth explain the timing?](../theories/current/depth-clock.md) | Omitting one date reversed the advantage of elapsed time over depth. At [matched depths](../theories/current/dive-visibility.md), we found 15 fast openings on descent and zero on ascent. Two missed ascents could change the decision. |
| [Does the first minute stand out?](../theories/failed/descent-phase.md) | We counted 14/81 versus 18/81 in minute two. A [current descent test](../theories/failed/caller-context.md) gave 11 hits and seven false alarms. |
| [Can we identify the caller?](../theories/failed/caller-identification.md) | We scored 66.94% between two known candidates. We scored 71/368 with a full roster. We could not verify a [partner reply](../theories/current/paired-voices.md). |
| [Does another call delay a return?](../theories/failed/late-return.md) | We found 15/79 delayed returns after a cue versus 105/381 otherwise. Doubling the odds after a cue worsened the forecast. |
| [Can spacing change at a steady beat?](../theories/failed/steady-beat.md) | No shift reached 10% in 327 comparable returns. In the strongest May example, a later call matched the return at least as well. |

## Limits and replay

We lack independent source locations and evidence that the presumed recipient heard the call.
These results cannot establish what a whale meant or validate a human reply.
The next test needs new dates, independent locations and both animals' movement before the first click.
Set the surface limit before scoring. Keep calls from one encounter together.

Use the [input and replay guide](README.md). The two new tests use [paired motion](README.md#paired-motion)
and [early share](README.md#early-share). We used the repository's [research method](../SOURCES.md#s12-autoresearch).
Codex combined the analyses and checked the results with three agents.
This branch includes the work from [PR #94](https://github.com/DenisSergeevitch/whales2human/pull/94) and separate follow-ups.
