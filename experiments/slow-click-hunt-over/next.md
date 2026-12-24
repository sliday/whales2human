# The next test: a slow click from a male that still clicks

23 December 2026, [@ponikarovskii](https://github.com/ponikarovskii) with Claude Code (Opus 5.6). Written after the score of [T-2258](../../discoveries/slow-click-hunt-over.md) and before any new whale. **Not scored, and there are no data for it yet.**

## Question

Silence of the hunting clicks says that the hunt is over, with or without a slow click. So only one place is left where the call could tell more: **a climbing whale that still makes regular clicks.** Does it hunt again in that dive less often after a slow click?

On the 34 tags already used it did so in 3 of 49 dives, 17.5 expected. Where the rule was made it was 0 of 41 against 14.3 on 13 tags. On the six test whales it was 3 of 8 against 3.3 on three tags. These are spent.

## Rules

All of [plan.md](plan.md), with these changes.

1. **Whales.** Males with depth, buzzes and seconds of regular clicking for every minute and the times of their own slow clicks. None of the 34 tags used here, and not sw16_131a either (left out by our misreading of its page, since looked at). Two tags on one known male count as one whale.
2. **Alike.** Two moments are alike only if the whale clicks regularly for more than 6 s in the minute of both, or of neither.
3. **Case.** The first marked moment of a dive in which it clicks for more than 6 s.
4. **Score.** Every whale counts once: its mean expected outcome minus its mean outcome. The score is the mean over whales.
5. **Chance.** One-sided, the signs of the whales' differences turned: all combinations with up to 16 whales that differ, 200,000 random ones (seed 1) with more.
6. **Held** if at least five whales differ from 0, the score is above 0 and the chance is below .05. Otherwise not held. Going down again alone and a buzz alone are reported and do not decide.
7. **When.** Once, with **20 tagged males or more**. Before that we count moments and cases without outcomes, and look at nothing else.
8. A second program from this text before the score.

## Why 20

[next.py](next.py) ([output](next.txt)) draws whales from the 34 tags. How often would the test hold?

| Tagged males | Effect as here | Half of it | None |
| ---: | ---: | ---: | ---: |
| 6 | 4% | 1% | 0% |
| 10 | 32% | 15% | 2% |
| 15 | 70% | 31% | 4% |
| **20** | **87%** | **44%** | **5%** |
| 30 | 97% | 58% | 6% |

More than half of the tags (18 of 34) give no case at all, so males are used up fast. The effect as here is taken from the tags on which the rule was made, so it is too high, and the middle column is the honest one. A miss with 20 would leave the question open.

**Six more males are not enough.** sw08_152a, sw09_141a, 142a, 153a, 160a and sw10_150a have depths, buzzes and clicking in [S148M](../../SOURCES.md#s148m-norwegian-minute-records), but no public times of slow clicks. They have between 30 and 164 minutes each on a climb while still clicking. We will not score them alone.

**Six others lack two columns.** pm13_050a, 051a, 056a, 057a, 061a and 061b are males tagged at Kaikōura, New Zealand, in 2013 ([Guerra and others 2017](https://doi.org/10.1016/j.dsr.2017.08.012)). The times and depths of their regular clicks are public in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The times of buzzes and slow clicks are not. With both groups there would be twelve males.

**Eight of these twelve are not untouched.** [T-1420](../../theories/failed/caller-ascent.md) has read when the six Kaikōura males, sw09_153a and sw10_150a ascend, though not their slow clicks, buzzes or returns to hunting ([its owner's check](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8007609596)). A score on them has to say so.

**Who can help.** Anyone with a tagged male and the times of its own slow clicks. Depth, click and buzz times are enough for the rest, no sound is needed. Please write here before you ask a holder, so that nobody is asked twice.
