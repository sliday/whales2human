# Do rapid joins keep their stereo separation?

T02 · @ZabelinK with OpenAI Codex · exploratory audit of [#914](stereo-caller-label.md) by @egbred · [Shared rhythm](shared-rhythm.md)

**Yes for most whole calls on this tag. The opening question stays open.** In 37 cases a call credited to the wearer began within a second of an outside call's start. The difference between the two microphone delays survived a change in frequency balance in at least **29** cases. That clears the planned timing comparison. Just **22** also passed the stricter first-click check, short of the required 24. A tighter comparison designed after seeing these counts gives a more favorable result that depends on one excerpt.

As [#914](stereo-caller-label.md) found, **35 of the 37 joins overlap in time**. For those pairs, distinct delays mainly weigh against double annotation, an echo or a single train split in two. The excess of close starts is the one already reported in #737. Here we ask how much of the acoustic separation survives a change in frequency balance.

The two microphones can receive the same click at slightly different times. A difference between calls may reflect a different bearing, a changed sound path, movement of the tag, or which click the detector found. Changing the weight given to different frequencies can move the peak delay even if the relative phase at every frequency stays fixed. These checks test the label. They cannot count animals, show who heard the opening or identify a reply.

## One deployment

Use sw061b on 2 March 2015. The [plan](../../experiments/stereo-bands-plan.md) followed the original analyses and preceded these scores. Use the events from [#914's definition](../../experiments/stereo-caller-label-plan.md#effects-rescored-on-the-stereo-subset-only) of [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) and [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) by @Takexito. Each eligible target must have a recent completed call of the same role. Count a join if a cue of the other role starts in the preceding second, including simultaneous starts. J737 has the wearer as target. J548 reverses roles and uses the recording and local whale label for the target's history. Each observed join has one cue. There are 55 pairs with 110 distinct rows. The labels come from the table.

* Match [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag et al. to [S07](../../SOURCES.md#s07-wham-clips) WhAM clips by Paradise et al., DSWP and Project CETI. Follow [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) by @egbred, [#787](https://github.com/DenisSergeevitch/whales2human/pull/787) by @Waland2 and [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) by @weals-theater. All 218 inferred matches are unique by duration to 2.5 frames. All 71 predicted intersections of mapped clips have identical stereo samples across the shared interval within one frame of the predicted offset. Unmatched clip 1390 is entirely inside 1366.
* Use the original detector and M1 estimator. Of 1,310 marks decoded up to the first missing gap on each row, 16 fail the 3 ms other-row screen, 13 clip, one is weak and eight fail the lag quality rule. There are 1,272 accepted marks, 214 calls with at least three. They include seven extra credits for repeated peak centers within rows. No accepted 120-frame cuts from different mapped rows share frames, with centers at least 364 frames apart on overlapping clips. The filter uses a wider context. None of the five rows with duplicate credits belongs to these observed pairs. The rotation still uses their original measurements. Exact decimal centering changes four search centers by one frame, with no change in detected peaks.
* Repeat with the 10 ms screen. Retain 1,239 marks and 210 measured calls. No fresh encounter is available. The overlap and precision checks cannot independently validate caller identity.

## What survives a change in the spectrum?

Use a 1 ms cut. Apply the same six power gains to both channels within that cut. The band boundaries are 5, 10, 15, 20 and 30 kHz. For the primary test each gain ranges independently from ½ to 2, about ±3 dB. Keep detections and original acceptance fixed. Each click may have a different weighting. Bound the winning signed delay across that **continuous range**. Whole-call medians of accepted clicks must stay more than 4 µs apart. The first clicks and the medians of at least three remaining clicks per call must also stay separated in that same direction for the opening check. Each opener must stay closer to its own remainder under the [planned distance bounds](../../experiments/stereo-bands-checks.md).

| Other-row screen | Power range | J737 whole / 37 | J737 opening / 37 | J548 whole / 18 | J548 opening / 18 |
| --- | --- | ---: | ---: | ---: | ---: |
| 3 ms | unchanged | 31 | 22 | 14 | 8 |
| 3 ms | ±1 dB | 30 | 22 | 14 | 8 |
| 3 ms | ½ to 2 | 29 | 22 | 13 | 7 |
| 3 ms | ¼ to 4 | 27 | 16 | 9 | 7 |
| 10 ms | unchanged | 29 | 20 | 12 | 6 |
| 10 ms | ±1 dB | 28 | 20 | 12 | 6 |
| 10 ms | ½ to 2 | 27 | 20 | 10 | 5 |
| 10 ms | ¼ to 4 | 26 | 15 | 8 | 5 |

At 3 ms the nominal J737 breakdown is 31 separated, three near, two intermediate and one missing. J548 gives 14, two, two and zero. Near means at most 2 µs and intermediate means over 2 through 4 µs. The primary bounds protect all but two and one of the respective nominal separations. **Each of these three can actually disappear.** One weighting per pair suffices even with every accepted click in that pair still clearing the quality rule. The wider ranges include unresolved cases where no switch was found.

Eight J737 and three J548 pairs lack enough opening measurements at 3 ms. In the exposed example 42→43, the first click of 43 stays much closer to the remainder of 42 than to its own. The first marks of 140→141 stay close but just two further clicks qualify on 141. At 10 ms the joining first marks of both cases drop out.

**One common weighting, added after the initial scores.** Requiring all 658 accepted marks in these pairs to stay above the .7 correlation cutoff gives sharp minima of 29 J737 and 14 J548. Require all 1,272 accepted marks to keep passing and the J737 minimum rises to 30. A single mark on line 106, outside every observed pair, blocks the second loss. Even the best common correlation floor compatible with both J737 losses lies between .691636 and .691645. This is a constraint on one shared analysis filter. There is no reason an actual spectral change in a call must preserve measurements on unrelated calls. [Examples and independent bounds](../../experiments/stereo-bands-checks.md#one-common-weighting-and-all-accepted-clicks).

## Timing comparison

Move all cues in an activity cluster together by one uniform circular shift. Keep target times fixed. Use independent shifts between clusters. Compute the distribution exactly by [sweeping the intervals](../../experiments/stereo-bands-checks.md#what-the-rotation-comparison-guarantees). At every shift the unrestricted count is at least as large as any count requiring acoustic separation. Compare that upper distribution with the observed lower count K. A tail above .05 leaves the comparison unresolved. The cutoff is the smallest K yielding an upper tail at most .05.

| J737, 3 ms and ½ to 2 | K | Upper mean | Cutoff | Upper tail at K |
| --- | ---: | ---: | ---: | ---: |
| Whole, unrestricted | 29 | 15.301 | 24 | .004471 |
| Opening, unrestricted | 22 | 15.301 | 24 | .079969 |
| Opening, sufficient clicks required | 22 | 12.472 | 20 | .016011 |
| Opening, possible lag assignment required | 22 | 10.365 | 17 | .002883 |

Only the first two comparisons were in the original plan. J548 has just 18 hits even before screening, below its unrestricted cutoff of 22. Its seven protected openings also fall short under both extensions. In J737 the whole-call surplus is at least 13.69 over the conditional rotation mean. At 10 ms, 27 whole and 20 openings again give opposite verdicts under the unrestricted comparison.

The [extension](../../experiments/stereo-bands-rotation.md) removes rotated matches that could never pass. Even these bounds allow choices of delay that might be impossible together. The narrower tails are exploratory and condition on the original measurements remaining available after a shift.

**Concentration.** Omitting REC suffix 124 leaves 18 protected whole calls, exactly the new cutoff, with upper tail .03849. Its 12 openings miss even the tightest cutoff of 13. At 10 ms just 16 whole calls remain against 18 needed. The following further checks were prompted by this narrow margin.

* Withhold the credit for 110→111, whose cue is incomplete. With the full roster J737 still has 28 protected whole calls. After omitting 124 it has 17 and the upper tail is .06211.
* Also removing 110 from the rotated roster gives .05498 after that omission. Removing all three incomplete participants instead gives .04953 with the same 17 observed. The possible rotated matches change. An incomplete row does not by itself prove a wrong attribution.
* Omit both 124 and 3872, the excerpts with the most protected and most raw joins respectively. Only nine protected whole calls remain against 12 needed. Histories and cluster clocks stay fixed in every deletion.

A common activity burst could align two sources without either responding. Shifting one stream destroys that alignment too. This test has no own-cycle baseline and does not recreate a hazard forecast. Collect a new stereo deployment with independently located callers and continuous coverage. Freeze the opening rule, quality domain and excerpt checks there before counting. [Replay](../../experiments/README.md#stereo-separation-under-frequency-reweighting). No discovery change.
