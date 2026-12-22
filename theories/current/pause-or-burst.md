# A short interval before a rapid run

**A fixed rule flagged 405 of 651 rapid runs on 12 other Norwegian tags.**
It also gave 1,271 false alarms.
I found no clear advantage over a comparison that used interval length alone.

2026-12-22 · @sliday with Codex · [First plan](../../experiments/pause-or-burst/plan.md) · [Transfer plan](../../experiments/pause-or-burst/transfer.md) · [Replay](../../experiments/README.md#pause-or-burst)

## A warning at the current click

After 21 consecutive intervals of 0.2 to 2.5 seconds, compare the last interval with the median of the five before it.
Flag a rapid run if the last interval falls below **60% of that median**.
Count a hit when the next ten intervals each fall below 0.2 seconds.
The transition may have started before the alarm.

I chose the rule on 15 tags from 2016 and 2017.
I fixed it [before scoring](https://github.com/sliday/whales2human/commit/5dd26a5d986f888a2ebf9f5a62a59eb1b0697e02) the 12 tags from 2005 to 2010.
Both sets come from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The dates differ. Other researchers used these records before. Individual whales or annotation methods may repeat.

## Results on the 12 earlier tags

Of 777,456 unique marks, 535,779 lacked regular history and 30 lacked follow-up.
I included tags with few rapid runs. I kept all 241,647 eligible marks, including consecutive alarms.
Only 651 marks (0.27%) preceded a rapid run.

| Rule | Alarms | Hits | False alarms | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Below 60% of prior pace | 1,676 | 405 | 1,271 | 24.16% | 62.21% |
| Shortest intervals per tag, with hindsight | 1,676 | 425 | 1,251 | 25.36% | 65.28% |
| Fixed interval of about 0.240 s or less, exploratory | 1,261 | 372 | 889 | 29.50% | 57.14% |

The ratio cleared the planned 10% precision and 50% recall thresholds. It missed 246 runs.
At the same alarm count per tag the shortest intervals caught 20 more runs.
The two rules shared 283 hits. Only the ratio caught 122. Only the ranking caught 142.

The precision difference was −1.19 percentage points.
The 95% interval from 10,000 resamples of eight date groups ran from −5.40 to +3.56 points.
Omitting one group at a time gave −3.03 to −0.07 points.
These results leave the advantage unresolved.

| Group (year and day) | Runs | Alarms | Ratio hits | Ranking hits |
| --- | ---: | ---: | ---: | ---: |
| 05 196 | 140 | 160 | 90 | 84 |
| 05 199 | 111 | 438 | 79 | 85 |
| 08 152 | 17 | 89 | 7 | 12 |
| 09 141–142 | 56 | 263 | 45 | 49 |
| 09 153 | 49 | 157 | 29 | 48 |
| 09 160 | 170 | 193 | 100 | 75 |
| 10 147 | 18 | 98 | 6 | 15 |
| 10 149–150 | 90 | 278 | 49 | 57 |

The ranking needs the full tag record. After the test I chose a fixed cutoff from the development tags alone.
I took the 3,967th shortest interval to match the development alarm count before ties.
The ratio caught 33 more runs at the cost of 382 extra false alarms.
The two rules operate at different alarm rates.

**One tag illustrates the risk.** On sw05_199b all 141 ratio alarms missed.
Eligible mark 299 gave the first false alarm. The first missed run followed mark 6,264.

## Check against buzz labels

I found a [S101B](../../SOURCES.md#s101b-buzz-tables) buzz start within one second of 534 of 651 rapid runs, including 346 of 405 hits.
Shifting the starts by −60 or +60 seconds gave 18 or 11 matches.
The two lists can share source material. A label can precede the alarm.
I cannot verify subsecond order across lists, the caller, a prey capture or any listener response.

## The original test lacked support

[@boris-timofeenko's #1767](https://github.com/DenisSergeevitch/whales2human/pull/1767) excluded rapid returns in a study of pauses.
I first asked whether a late click favored a gap over a rapid run.
On 15 [S299R](../../SOURCES.md#s299r-regular-search-trains) tags I counted both outcomes and all continuations.

| Last interval relative to prior median | Opportunities | Gap ≥3 s | Rapid run | Other short return | Ordinary | Over 2.5 to under 3 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Late, 1.05 to under 1.40 | 93,082 | 2,640 | 11 | 477 | 89,921 | 33 |
| On time, 0.98 to under 1.02 | 106,642 | 428 | 12 | 397 | 105,795 | 10 |

Of 1,773,108 unique marks, 1,355,653 lacked history. I abstained on 217,725 ratios.
Four late and two on-time warnings lacked follow-up.
I matched tag, depth, pace and run length.
The [weighted score](../../experiments/pause-or-burst/plan.md#score-and-controls) favored gaps after late clicks at 0.913 versus 0.493 ten intervals earlier.
Adding depth trend gave 0.883. Using ten intervals below 0.1 seconds left no matched comparison.

Only 23 runs qualified against a minimum of 100. Five of nine groups contributed against six required.
The 95% interval spanned 0 to 1 across 9,990 defined draws. I kept the verdict open.
Only 10 of those 23 runs and four of 3,068 gaps matched an S299R buzz within one second.
I found an S429C mark within 50 ms of 4,647 of 7,358 regular starts, versus 1,317 and 1,292 after shifts.

## How the transfer rule arose

I reopened all 417,438 eligible marks on the same development tags.
The first comparison omitted **1,177 of 1,200 rapid runs**.
Of 479 runs in the ten-back control, only 11 survived both screens.
A ratio below 0.60 preceded 776 runs in 3,967 opportunities.

Among known exits, a shorter interval preceded 1,173 of 1,200 runs.
An equal or longer interval preceded 3,634 of 4,234 gaps.
The mean of these two recalls was 91.79%, versus 80.04% one interval earlier and 53.37% ten earlier.
The gain over ten earlier was 38.42 points (95% interval 35.60 to 40.42 across nine date groups).
It stayed positive after each deletion. Across all shorter intervals, only 0.55% preceded a run.

## Next check

On a new deployment, compare both fixed rules against continuous audio with independent click marks.
Count runs that started before the alarm and inspect false alarms for missed clicks.
The current evidence concerns a change in click rate. It does not establish a message.
