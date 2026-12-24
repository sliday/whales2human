# Plan: what does the hour bring?

Written on 2026-12-23. Owner @abarsegov, with a Claude Code agent. Follows the [shared hour](../../discoveries/shared-hour.md).

## Question

Whales that hunt at one place within an hour and a half are alike in course, depth and click pace. Can one of two plain causes explain the pace?

- **The depth.** Whales of an hour share a depth. If depth sets the pace of a whale, a shared depth makes a shared pace.
- **The clock.** Prey rises and sinks with the light. Then whales of other days would be alike at the same time of day.

## Seen before

[Development, 2018-2019](cause-development.txt): 676 whales with depth and pace. A deeper whale clicks faster, -0.31 (-0.48 to -0.15). With its own depth taken out the likeness of pace within 0.2 to 1.5 hours goes from +0.45 to +0.44. Whales three or more days apart at the same time of day: pace 0.00, depth +0.03.

In the test seasons, 2017-2018 and 2019-2020, the likeness of pace and of depth is known ([output](hour-test.txt)). The relation between a whale's depth and its pace, and the likeness by time of day, have not been looked at.

## Predictions for the two test seasons together

[`cause.py`](cause.py), unchanged, once, on [test-whales.csv](test-whales.csv).

1. **Deeper whales click faster.** The value is below 0 with its whole interval.
2. **Depth is not the reason.** At 0.2 to 1.5 hours the likeness of pace without the own depth is above 0 with its whole interval, and at least half of the likeness with it. If it falls below half, depth is the main reason.
3. **The clock is not the reason.** Whales three days or more apart at the same time of day: the upper end of the interval stays below +0.12 for pace and for depth, a third of the likeness within the hour. If the interval lies above 0 and reaches +0.12, the clock is a part of the reason.

Reported without a vote: same recording, 1.5 to 6 hours, three to ten days.

## What it cannot settle

What is left is the prey of the hour, the kind of company, or both. Nobody measured prey here, and we cannot tell whether a company stayed. Depth is known only within 2 km or so of the recorder and with some error. An error in depth leaves some of its effect in the pace, so rule 2 leans towards "not the reason". To see how much, we also compute what a shared depth accounts for if only 80, 60 or 40% of the spread in measured depth is true.

## Outcome, 2026-12-23

Scored once, on the two test seasons, with `cause.py` as frozen in 84fc9e65b. [Output](cause-test.txt). 999 whales with depth and pace on 107 station-days.

| Rule | Result | Verdict |
| --- | --- | --- |
| 1. Deeper whales click faster | -0.15 (-0.28 to -0.02) | **Held** |
| 2. Depth is not the reason | +0.45 (0.33 to 0.61) with depth, +0.50 (0.36 to 0.69) without | **Held** |
| 3. The clock is not the reason, depth | -0.03 (-0.08 to +0.01) | **Held** |
| 3. The clock is not the reason, pace | +0.065 (-0.001 to +0.138) | **Undecided.** The upper end is over our limit of +0.12, and the interval just includes 0 |

So a small part of the shared pace may come from the time of day. Even if only 40% of the spread in measured depth were true, a shared depth would account for +0.12 of the +0.45.
