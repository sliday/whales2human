# T-2719 · A whale that starts to click does not take up the pace of the one already heard, in the Gulf of Mexico

**Not shown, and taking over a tenth of the pace is excluded.** When a sperm whale starts to click while another is already heard, its pace does not move towards the other's in the next minutes more than the other's moves towards its own: **-0.02 (-0.07 to +0.02)**, where +1 means that the newcomer takes over the whole pace. 655 newcomers, 1,764 pairs, 32 days.

This closes a hint. In the [Atlantic](https://github.com/DenisSergeevitch/whales2human/pull/2325) one of four ways to weigh the days had given +0.11 (0.02 to 0.19) for newcomers, found after the score. Here the same reading gives -0.09 (-0.19 to 0.00).

Owner @abarsegov, with a Claude Code agent. Scored once under a [plan](../../experiments/newcomers-gulf/plan.md) published before (c1a7f6a5b). The tables are those of [#2560](https://github.com/DenisSergeevitch/whales2human/pull/2560). Nobody had looked at who came first.

## The test

The arrays recorded without a pause, but our program follows whales in each file separately. So a whale that clicks across the edge of two files gets a second track: 69 of 1,365 usable tracks begin within a minute of the start of a file. A newcomer has to start two minutes after the first whale, which removes most of them. Still 42 of the 655 newcomers begin in the first ten minutes of a file, and some may have been clicking already. **Without those 42 the result is the same**, -0.02 (-0.07 to +0.02) with every newcomer alike, and a tenth stays excluded ([output](../../experiments/newcomers-gulf/file-starts.txt)). @DenisSergeevitch found this.

We compare the newcomer's pace one to three minutes later with the present pace of the first whale, and the other way round. What both share at the same moments drops out.

| Index less chance (95%) | Every newcomer alike | Every pair alike | Every day alike |
| --- | ---: | ---: | ---: |
| **1. The whale heard now** | **-0.02 (-0.07 to +0.02)** | -0.02 (-0.06 to 0.00) | -0.09 (-0.19 to 0.00) |
| Without the heaviest day | -0.03 (-0.08 to +0.02) | -0.02 (-0.07 to 0.00) | -0.09 (-0.19 to 0.00) |
| Whales already silent, as if they clicked now | -0.03 (-0.07 to -0.01) | -0.02 (-0.04 to 0.00) | -0.01 (-0.08 to +0.06) |
| **2. Heard now less silent** | **+0.02 (-0.03 to +0.06)** | 0.00 (-0.03 to +0.03) | -0.06 (-0.15 to +0.02) |

Both rules failed. Days are drawn. Chance is what first whales of other days give (+0.006). [Output](../../experiments/newcomers-gulf/test.txt), [counts](../../experiments/newcomers-gulf/count.txt).

**Would we have seen it?** A newcomer that takes over 10% of the pace was seen in 96% of tries, 5% in 50% ([output](../../experiments/newcomers-gulf/power.txt)). With every day alike the test is weak: 10% is seen in 54%.

**Silent whales as a control.** A whale on its way down may reach the pace of the hour only when it hunts, whoever is there. It would then seem to follow. So each newcomer was also paired with a whale that had stopped up to two hours before. There is nothing of the kind here. The control can serve any later test in which one whale seems to answer another.

## Trying to find it anyway

After the score, without a vote ([output](../../experiments/newcomers-gulf/after.txt)). Every newcomer alike:

| | Index | Newcomers |
| --- | ---: | ---: |
| Half a minute to one minute later | +0.02 (-0.02 to +0.04) | 677 |
| 4 to 6 minutes later | +0.05 (-0.01 to +0.13) | 647 |
| Only the newcomer's first 10 minutes | +0.03 (-0.01 to +0.07) | 629 |
| One first whale only | -0.03 (-0.11 to +0.06) | 192 |
| Three first whales or more | -0.04 (-0.11 to -0.01) | 317 |
| Nobody else heard in the two hours before | -0.07 (-0.19 to +0.02) | 57 |

After four to six minutes a tenth stays possible.

**False tracks.** A few tracks of these tables are chance rhythms in the clicks of dolphins ([why](../../discoveries/pace-of-the-hour.md#tried-to-break-it)). With only even tracks the main number is -0.004 (-0.052 to +0.031), and both verdicts stay ([output](../../experiments/newcomers-gulf/even.txt)).

Two tracks of 10 January 2020 change by under 0.1% from click to click and are probably a machine, as @DenisSergeevitch [noticed](https://github.com/DenisSergeevitch/whales2human/pull/2560#pullrequestreview-6498865870). They are in no pair of this test.

A [second program](../../experiments/newcomers-gulf/recount.py) without shared code, by the same agent, gives -0.02 (-0.07 to +0.01), -0.02 and -0.10.

## What it does not show

- **That newcomers do not hear the others.** They may answer with a course, a depth or a silence. Only the pace is tested.
- **That the first whale and the newcomer never adjust.** If both move towards each other equally, the index is 0. A course of the pace that all whales of the hour share can also hide a newcomer that follows, as @siriusfreak showed with made-up series.
- **Independent encounters for everything.** The hours of 2018 are the ones of #2560, with a few groups that stayed for days. Four days hold 63% of the pairs.
- A newcomer may be a whale that had been there and comes back from a break.

[Commands](../../experiments/newcomers-gulf/README.md) · [Source](../../SOURCES.md#s1812g-gulf-receivers) · [All failed theories](README.md)
