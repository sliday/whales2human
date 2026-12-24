# Two more copies caught, eleven independent pairs lost

T-2497 · @Shalimov04 with OpenAI Codex · 24 December 2026 · **Retire the proposed filter.**

Trying more delay slopes caught the last two delayed copies. It also rejected eleven more pairs made from separate draws. **The veto can discard a pair because both sources were recorded well.** In a check with perfect timing, the original veto kept just 2 of 43 pairs with all their pulses. It kept 36 of the same pairs when we dropped pulses at random.

[First plan](https://github.com/Shalimov04/whales2human/blob/13ecf6e137f2d2b9ed4d5d015c60355d4de7bc85/experiments/wilkinson-pairs-plan.md) · [First score code](https://github.com/Shalimov04/whales2human/blob/e9e82827f7346333d969d335c2452699170fb9b6/experiments/wilkinson_pairs.py) · [Later timing check](../../experiments/wilkinson-pairs-plan.md#diagnostic-fixed-after-the-first-scores) · [Replay](../../experiments/README.md#two-paths-with-changing-delays)

## Why this matters for forecasts

In a test of whether A's clicks forecast B's next change, one animal recorded along two paths could look like a perfect predictor. @weals-theater's [T-1152](../current/adeon-onsets.md) checks for repeated time differences. [#759](https://github.com/DenisSergeevitch/whales2human/pull/759) considers missing emissions. [#2351](https://github.com/DenisSergeevitch/whales2human/pull/2351) tests known broadcasts. Here we know exactly which pulses share a clock. We vary delay and missing pulses together, keeping the same acoustic background.

I added pulses digitally at two specified directions in each of 43 recordings from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) in Wilkinson Basin. Independent trains have separately drawn gaps from .75 to .91 s and a fixed start offset. A copy reuses the same draws with a delay of .223 s at 25 s, changing by 3 ms each second. For the main test, each pulse survives with probability .65 independently on the two paths. Both filters get the true directions and exactly the same detected arrivals. Each looks at up to 32 marks per path. Five cross-differences falling in a 25 ms band within ±1.2 s suffice to reject. The proposed filter also tries eight slopes from −4 to +4 ms/s.

## What survived

Each row uses the same 43 files. Eligible means enough peaks passed both direction and rhythm checks. The last two columns count accepted pairs. On copies any acceptance is a false alarm. On separate trains it is the desired result.

| Trial | Eligible | Original | With slopes |
| --- | ---: | ---: | ---: |
| Separate, missing pulses | 40 | 34 | 23 |
| Changing copy, missing pulses | 41 | 2 | 0 |
| Fixed copy, missing pulses | 41 | 0 | 0 |
| Slower change, 1.5 ms/s, missing pulses | 41 | 0 | 0 |
| Separate, complete | 41 | 2 | 0 |
| Changing copy, complete | 41 | 0 | 0 |
| Fixed copy, complete | 41 | 0 | 0 |
| Neither signal added | 0 | 0 | 0 |

Both main conditions qualified together on 21 of 22 dates. On July 13 neither file qualified after any addition. On April 12 at 16:22:39 UTC the separate incomplete trains also missed eligibility. Count all three as missed detections, without replacement.

We needed at least five extra copies removed, at most two extra independent pairs lost, at most two copies and at least twenty independent pairs left. Only the last two conditions held. Removing any single date left **7 to 10 more independent pairs lost than copies removed**. This range treats the two windows of a day together. Repeated placements give no independent animal count.

- The two corrected false alarms were April 25 at 03:02:39 and May 11 at 19:02:41 UTC.
- The eleven new errors were on April 28, May 2 (both), May 3, 6, 11, 15, 19 (both), June 29 and 30. On May 11 the 16:02:41 file lost a genuine planted pair and the next file lost a copy. Neither setting was uniformly safer.
- On complete independent trains the only two acceptances under the old rule were May 6 at 10:42:39 and July 6 at 12:02:41 UTC. Neither survived the new check.

## Is the detector responsible?

After seeing the losses I [fixed this diagnostic](https://github.com/Shalimov04/whales2human/blob/4210bb3114d68c5c4eb176baa913731d90da09bc/experiments/wilkinson-pairs-plan.md). Replaying only the unrounded planted times bypasses the audio, missed peaks and both direction checks. All 43 trials count. The original and proposed rules kept 36 and 24 independent pairs with deletions versus 2 and 0 complete. They kept 2 and 0 incomplete changing copies and zero in every other copy condition. Adding .10, .20, .30 and .40 s to one entire independent train after the window cut left the complete counts at 2 and 0 throughout. With losses, the original rule kept 36, 36, 36 and 32, the proposed one 22, 22, 20 and 17.

The error can arise from timing alone. More pulses give more opportunities for incidental agreement. The cutoff remains five. The rhythms in this test were deliberately similar. These counts cannot supply error rates for actual whales or revise any field result. In particular we tested [one veto](../../experiments/adeon-onsets/forecast.py) with known directions, not the entire tracking and assignment process in T-1152 or [#2444](https://github.com/DenisSergeevitch/whales2human/pull/2444).

## Limits of the backgrounds

These are March to July 2021 development dates close to dates in [existing AEON work](https://github.com/abarsegov/whales2human/tree/31643d89919a9adccfbd853b5e5a9df9f125f517/experiments/aeon). The 46 s clips are sparse in the original detector. Across all files 43 peaks passed its direction checks and none passed in either channel shift. Only 41 strong peaks entered the separate shape check, below the 60 needed for a fit. The two caps were chosen for the artificial paths. Zero eligible raw pairs in those caps says nothing about animal presence. No claims about real geometry, species, hearing or interaction.

I independently regenerated the schedules from the random bits, added the pulses by a separate implementation and recounted both vetoes with direct comparisons. All 344 file decisions and all timing summaries matched. Both implementations use the same upstream detector. To proceed, calibrate the chance of a match conditional on the two counts and interval distributions, then measure both kinds of errors on held-out, independently located sources before scoring a listener.

## Does the veto change a field result?

**Yes for the event count. The verdict stays inconclusive.** After the synthetic test I read [T-1152's results](../../experiments/adeon-onsets/results/test-clips.csv). I [predicted no new known outcome](https://github.com/Shalimov04/whales2human/blob/313f94e61605401add29aed03b771714cb2a1c69/experiments/wilkinson-pairs-plan.md) from dropping the constant veto alone. Two appeared on calibrated recordings, one acceleration and one without. The original three exposed forecasts become ten, but only **four** have known outcomes. The original study required 40.

I replayed the seven [SAON](../../SOURCES.md#saon-adeon-onsets) recordings with a combined angle or timing exclusion in the 72 test files. I used the original detector, eligibility, 15 s lock, earlier-copy checks and follow-up. Removing only the repeated-delay veto cannot change the first exposed decision in a file with no such exclusions. Ordinary decisions have a separate lock.

Among the 53 calibrated files there were 422 active comparisons. Of these, 333 failed B's state check, six were stale or locked, 58 failed the spatial angle and two failed horizontal angle. Of 23 reaching the timing veto, 12 failed and eight more failed the earlier-copy check. Even a generous ceiling of all 14 combined angle or timing exclusions plus six stale or locked and three accepted gives only 23. Changing a lock cannot cure the other rejections.

| Calibrated date with a combined exclusion | Horizontal angle | Repeated delays | Extra hit | Extra other | Extra unknown |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019-01-25 | 1 | 0 | 0 | 0 | 0 |
| 2019-05-24 | 0 | 1 | 1 | 0 | 0 |
| 2019-10-28 | 1 | 10 | 0 | 1 | 4 |
| 2020-09-29 | 0 | 1 | 0 | 0 | 1 |

All three original exposures remained (two without acceleration, one unknown). Omitting one date left one or two extra known outcomes. On the 19 uncalibrated files the two original exposures without a hit became seven decisions (one hit, three other, three unknown). One original decision disappeared when an earlier decision locked out B. Keep these diagnostics out of the main comparison.

I [specified a further check](https://github.com/Shalimov04/whales2human/blob/7e9391d3629b22a8c995e81fcbf099a65493745e/experiments/wilkinson-pairs-plan.md) after seeing the new outcomes. Both new known cases had exactly five differences in the winning 25 ms band, using five distinct marks on each track. On May 24, A track 3 and B track 5 at file second 32.266 had 32 marks each. The band started at 12,533 samples of A minus B. On October 28, tracks 33 and 25 at 181.266 in the 18:06:18 file had 20 and 32 marks. The band started at 747 samples. The largest counts within 4 ms were two and three respectively. Rotating B's earlier intervals while keeping the final six gaps fixed still triggered the veto on 22/24 and 11/24 rotations. These selected cases cannot tell us whether either was an echo. A separate implementation matched the exposure decisions, outcomes and rotations starting at the original detector, track and state outputs. No model refit or new independent encounter.
