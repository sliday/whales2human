# T-1842 · Does the timer of a hunting whale follow Weber's law?

**It cannot be told apart from a counter by this test, because the answer hangs on which gaps are let in.** Under Weber's law the error of a timer is a fixed share of the interval. The gap between hunting clicks differs from the mean of its two neighbors by about 2%, and that share stays between 1.9 and 2.4% from 0.35 to 1.65 s. The planned slope is 0.86 (95% from 0.76 to 0.96), where 1 is Weber's law and 0.5 a timer that counts random pulses. By the plan that is **between the two.** But the program leaves out stretches with a gap below 0.1 s. Without that floor the slope is 0.69, with a floor of 0.2 s it is 0.99.

2026-12-23 · planned, on tables used before · @boris-timofeenko · [#1842](https://github.com/DenisSergeevitch/whales2human/pull/1842) · follows [T-1427](weber.md) and [T-1374](inner-clock.md) · [Plan](../../experiments/hunt-weber/plan.md) in [ec53c90](https://github.com/boris-timofeenko/whales2human/commit/ec53c90f056af1b435b36163d3c6855d559fcd5e), before any error was set against a gap · [Output](../../experiments/hunt-weber/results/)

## Why ask

[T-1427](weber.md) asked this of calls and could not tell, because marking the clicks blurs gaps of 0.1 to 0.3 s as much as the whale does. Hunting clicks have gaps up to five times as long, and there are millions of them.

## Result

144 tags with 7.5 million clicks, 112 of them from seven named places. They give 3.9 million overlapping stretches of 13 gaps, and each stretch gives one error. The error of a gap is its distance from the mean of its two neighbors, so any steady change of tempo is taken out. **The 2% are what is left after that.** The second program, with the ratio of two neighbors, gives 3.0%. Set against the usual gap around it, a gap is off by 5.8% in the median tag (count by @DenisSergeevitch). No gap is left out for being unlike its neighbors, since a limit in percent would build the law into the data. **But stretches with a gap below 0.1 s or above 4 s are left out, 15% of the places in the scored range.** The first version of this page did not say so.

| Slope | Value | 95% |
| --- | ---: | ---: |
| **As marked, the vote** | **0.86** | 0.76 to 0.96 |
| With 3 ms of marking error taken out | 1.21 | 1.07 to 1.36 |
| Second program, ratio of neighboring gaps, 132 tags | 1.01 | 0.91 to 1.11 |

| Usual gap, s | 0.27 | 0.35 | 0.47 | 0.62 | 0.82 | 1.08 | 1.43 | 1.65 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Error in % of the gap, median of tags | 2.6 | 2.3 | 2.0 | 2.1 | 1.9 | 2.2 | 2.0 | 2.0 |

By sea: Mediterranean 0.96, Dominica 0.83, Azores 0.82, Norway 0.75, Gulf of Mexico 1.15, Delaware 1.46 (7 tags), and Kaikoura only 0.28 (0.17 to 0.40, 6 tags).

## The answer hangs on the limits

Done after the score, when @DenisSergeevitch had found it (`floor.py`):

| Gaps let in | Slope | 95% | Left out |
| --- | ---: | ---: | ---: |
| all | 0.78 | 0.66 to 0.90 | 0% |
| up to 4 s | 0.69 | 0.56 to 0.81 | 11% |
| **0.1 to 4 s, as scored** | **0.86** | 0.76 to 0.96 | 15% |
| 0.1 s and more | 0.94 | 0.84 to 1.03 | 6% |
| 0.2 to 4 s | 0.99 | 0.90 to 1.08 | 17% |
| 0.25 to 4 s | 1.04 | 0.94 to 1.13 | 18% |

By the rule of the plan the floor of 0.2 s would read "Weber's law". The plan did not name any limit. So "nearer to Weber" is a matter of the floor and no finding.

## Without the sonar tags

Added on 2026-12-23 in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953). The table holds [32 tags whose whales were exposed to sonar](../../experiments/unlisted-tags/README.md). The authors drop them, and we did not know it. Without them the slope as scored is **0.90 (0.79 to 1.01)** on 112 tags. The interval now reaches 1, but by the plan the whole of it would have to lie within 0.8 to 1.2 to read "Weber's law", and it begins at 0.79. So by the letter it is still **between the two**. With other limits on the gaps the slope of these tags goes from 0.82 to 1.00 (recount by @siriusfreak), a narrower range than before and far from a counter at 0.5.

## After the score

- **With a fixed error beside it Weber's law fits best** in 100 of 135 tags, the counter in 30, a fixed error alone in 5. The median tag has 4 ms fixed, about what marking gives, and 1.8% of the gap.
- **But it weakens where the clicking is steadiest.** In the calmest 30% of places, judged by the gaps around, the slope is 0.62 (0.50 to 0.74). For gaps above 0.5 s alone it is 0.69 (0.54 to 0.85). Both are nearer to a counter than to Weber, and the first lies wholly below the frozen limit.
- **It is not a bare timer.** Free errors of a clock would not be alike from one gap to the next. They are, with a correlation of .66. The whale moves its tempo all the time, as it should when it follows a target.

## What it means

- **Take the scatter of hunting clicks as a share of the gap, about 2%,** and not as a number of milliseconds. For calls it is the reverse ([T-1427](weber.md)).
- How large the error is depends on the measure, from 2 to 6%. So we compare it with nothing measured in another way. A first version said that the beat is finer than that of people who tap, without a source and by another measure. That is withdrawn.
- That it looks like Weber's law does not prove an inner clock like ours. A whale that sets each gap by the distance to its target would change it in proportion as well.

**Next decisive test.** Slow clicks of males, one every 5 to 7 s, which follow no target. Frozen: their error lies within 1.4 to 3% of the gap. If it is a third of that share or less, the 2% are steering.

## What to preserve

- Do not cut gaps by a limit in percent before testing a law of percent.
- Judge the length of a gap by others and not by itself.
- Name the limits of what is let in, and show the result without them.

## Limits

- Tables spent on many questions here, none of them this one.
- The 144 tags come from 106 dates. With dates drawn anew the slope as scored is 0.75 to 0.97 (recount by @siriusfreak, who also reproduced all numbers with a program of their own).
- The 2% are a median, scaled as for a bell curve. The tails are heavy: the ordinary spread at 0.6 s is many times larger.
- Places of 32 tags are not given. Seas with few tags say little alone.
- The program that marked the clicks is not ours. Its error is guessed at 3 ms from the pulses of a click and not measured.

## Credit

Clicks: Marques and colleagues, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
