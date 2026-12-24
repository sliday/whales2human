# T-548 · Do whales join in less when other whales are already calling? Not shown

@vikzh with Claude Code (Opus 5.6) · [#1952](https://github.com/DenisSergeevitch/whales2human/pull/1952) · 23 December 2026 · follow-up to [T-548](join-cycle.md), exploratory, reused recordings · [Plan, public before scoring](../../experiments/joining-when-busy-plan.md) · [Replay](../../experiments/README.md#joining-when-others-are-calling)

**Too little data to tell.** After three calls of other whales in the minute before, joining is 0.83 times as strong as after none, with a range from 0.35 to 2.0. That allows a drop to a third and also a doubling. We simulated this before scoring: a drop to half would have been found in only 25 to 48% of studies.

**Joining** means that another whale starts a coda within 1 s after the tagged whale (the **wearer**) starts one. T-548 found it about 1.9 times as often as the other whale's own rhythm predicts.

## Why ask

On 2 March 2015 joining is weaker (1.52) than on the other 13 days together (2.65). It is also the day with the most calling by others. If joining halved after three other calls, that alone would explain the difference. The day gave the idea, so only the other 13 days decide. Busy and quiet moments are compared within each day.

## Result

| | Joining after three other calls, relative to none | Range |
| --- | ---: | ---: |
| Needed to explain 2 March | 0.48 | |
| **13 other days, decides** | **0.83** | **0.35–2.0** |
| Inside 2 March, planned, does not decide | 0.78 | 0.47–1.29 |

- **Joining falls when others are busy: not shown.** The slope is −0.13 for each unit of log(1 + calls), range −0.77 to +0.50. Without any effect, one at least as clear appears in 32 to 34% of studies.
- **This can explain 2 March: not excluded.** The range still contains the −0.53 needed.

The range is the widest of four and a **sensitivity range, not a calibrated 95% range**. Only 9 of the 13 days and 12 wearers have both busy and quiet moments after a wearer start.

**Plain counts.** Joins against the number each voice's own silences predict. These ratios are lower than hazard ratios, because the expected number contains the joins themselves.

| Other calls in the minute before | 13 days | 2 March 2015 |
| --- | ---: | ---: |
| None | 115 against 70.7, 1.63 | 47 against 26.6, 1.77 |
| One or two | 18 against 10.4, 1.74 | 3 against 3.4, 0.88 |
| Three or more | 25 against 17.2, 1.45 | 61 against 49.3, 1.24 |

In its quiet moments 2 March looks like the other days. That is a reason to ask again on new days and not a result.

## Trying to break this

- **Calls that may be the wearer's own.** We expected them to fake a drop. Without them the slope is steeper, −0.59, and its range still includes 0 (−1.37 to +0.14). It is the steepest of the ten slopes in this check, on 436 of 756 starts.
- **Other measures of busy.** The number of other voices gives +0.00, all codas not by the wearer −0.00.
- **Without 26 March 2015,** the largest of the 13 days: +0.09.
- **A cue that should do nothing,** a wearer start 3 to 4 s before: −0.16, as large as the result itself.
- **Other centring, the voices' and wearer's own rates, a weaker penalty:** −0.04 to −0.16. All ranges include 0.
- **A second program** that shares no code gives the same slopes, errors and counts, and p from .32 to .34. The same agent wrote both.

**All 14 days together look better than they are.** This was not planned. The slope is −0.16 and its range just excludes 0 (−0.319 to −0.006). It includes 0 with either other measure of busy, and without the suspicious calls. If days differ in the slope as much as the 13 days suggest, one this low appears without any effect in 22 to 26% of studies.

## What it does not show

- **It is no sign that others' calls do not matter.** A drop to half would be missed more often than found.
- Annotators and detectors may miss more overlapping codas in busy minutes. That would look like less joining, and these tables cannot tell.
- T-548's verdict and numbers do not change.

The prediction in the plan, a slope a little below 0 with a range that includes 0, held.

## Next

New days with annotated tags, the plan unchanged. Days with many moments of both kinds help most: here 72% of the moments after a wearer start had no other call in the minute before.
