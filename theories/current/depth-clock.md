# Does the first fast call occur at a fixed depth?

**We found no stable advantage for either depth or elapsed time.** The average error favored time by 2.49 seconds. The direction reversed without 2 March 2015.

We used the [87 departures in PR #94](../../experiments/departure-events.csv).
We knew the recorded start times before we chose this exploratory comparison. We saved the plan before we examined the depths at those starts.

## The sample

In the minute after the wearer left the top 10 m, we found 68 exits without a marked start.
The first opening was slower in three cases and fast in 16.
All 16 lacked a marked start in the minute before exit.
We cannot infer silence. We selected the 16 cases to compare timing conditional on a fast mark.

We used [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al.](../../SOURCES.md#s22-retagged-dominica-codas)
with [Jacobs et al. pressure records](../../SOURCES.md#s06-depth-and-posture).
The two tables share records and gave identical start times in these cases.
We used the depth of the recorder. We cannot assign that depth to the caller.

## Comparison

We held out one date at a time. We estimated the median time and median depth at the first marked start on the other dates.
For time, we used that delay after the 10 m exit. For depth, we waited until the tag reached the median depth.
We assigned 60 seconds of error if the tag never reached that depth within a minute.

| Held-out date | Exits | Time error (s) | Depth error (s) |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 2 | 10.04 | 11.89 |
| 2014-04-29 | 2 | 4.59 | 0.89 |
| 2015-03-02 | 5 | 8.30 | 24.22 |
| 2015-03-19 | 1 | 19.83 | 18.93 |
| 2015-03-26 | 2 | 12.22 | 13.87 |
| 2015-03-31 | 4 | 5.12 | 5.25 |
| **Mean with equal date weights** | **16** | **10.01** | **12.51** |

Time won on four dates. Without March 2, the errors were 11.46 seconds for time and 9.95 for depth.
On that date the tag in S01 row 514 never reached the 48.07 m target within a minute.
We required a gain of at least two seconds, wins on most dates and a positive gain after each date deletion.
Neither rule met all three conditions.

We rotated the delays across exits within dates and refitted both rules.
In 85 of 160 rotations, depth matched or beat its observed result relative to time.
A second analyst used rational times, direct medians and a linear search. Both calculations agreed.

## The next test

Use continuous audio to measure how often two independent observers detect the same calls before and after the dive.
Keep them blind to depth. If detection rates agree across depth bands, test whether calls predict a change in relative speed.
Use synchronized tags and compare the slower whale's motion with similar dives where both whales share the same initial speed difference.

[Plan](../../experiments/depth-clock-plan.md) · [Replay](../../experiments/README.md#depth-and-elapsed-time) · [Matched dives](dive-visibility.md)
