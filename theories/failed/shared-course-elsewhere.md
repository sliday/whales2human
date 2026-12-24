# T-1782 · Hunting whales share a course at other sites too

**Not confirmed.** At Blake Escarpment (BLE), a site east of Florida, whales that hunt at the same time [tend to swim the same way](../../discoveries/shared-course.md). We asked four other seafloor recorders of the same project, with a plan fixed before we read the test recordings.
On the test days we found no common course: a score of **+0.06** (-0.12 to 0.32), where +1 means always the same way, 0 no relation and -1 opposite ways.

**That does not show that whales never do it there.** On 15 days that the plan had left out, the same recorders give +0.54. We saw this after the score, so it proves nothing yet.

Owner @abarsegov, with a Claude Code agent. [#1782](https://github.com/DenisSergeevitch/whales2human/pull/1782). Scored once under this [plan](../../experiments/adeon/far-plan.md). @ponikarovskii [checked the bearings against the sound](https://github.com/DenisSergeevitch/whales2human/pull/1782#issuecomment-8005830289) of ten recordings with a program of their own: 170 of 170 windows on one recorder and 98% of 113 on the other show clicks within 3 degrees of our table. Turned by other angles it is 6 to 9%. For the 98% the vertical of the recorder was first fitted to our table. Before that 42% matched, so this figure is not fully independent of the table. Two of the 33 tracks compared drift the other way in their measure.

**Rebuilt from the sound.** @YevgeniyMovsesov [ran the whole test again](https://github.com/DenisSergeevitch/whales2human/pull/1782#pullrequestreview-6492334285) from all 130 recordings and the text of the plan, without our programs. It fails there too: **+0.15 (-0.04 to 0.42)**, 95 pairs on 22 station-days, and a [later check](https://github.com/DenisSergeevitch/whales2human/pull/1782#issuecomment-8025315572), with the vertical fitted from 912 files, gives +0.19 (0.00 to 0.41), above the average stranger (+0.07) but below the level of 95% of them (+0.25), so the second rule is missed too. The days left out are higher again, +0.35 (0.08 to 0.52). Their clicks fit 92% of our rows at VAC, but only 51% of 216 rows at AMAR501 and **19% of 113 rows at AMAR511 (JAX)**. That disagrees with the 98% above: the clicks there come from two nearly opposite directions, which does not fix the vertical, so nobody knows yet whose is right. JAX has 5% of the weight. With their +0.82 for JAX in place of ours, @DenisSergeevitch gets +0.11 (-0.08 to 0.41), so the verdict does not depend on it.

![At BLE the score is +0.36 and +0.33 in two seasons. At four other sites it is +0.61 in the season seen before the plan, +0.06 in the planned test and +0.54 on the days that the plan left out.](../../experiments/adeon/far.png)

## How we asked

Our first method needs the distance to every whale, from the echo at the surface. These four recorders hear too few clear echoes. So we used directions alone. Two whales on the same side of a recorder that swim the same way drift the same way round. On opposite sides they drift opposite ways round.

Sites: Virginia canyons (VAC), Hatteras (HAT), Jacksonville (JAX) and Charleston Bump (CHB), November 2018 to November 2019. A station-day is one recorder on one date.

| Planned rule | Needed | Found | |
| --- | --- | --- | --- |
| 95% interval over station-days | above 0 | -0.12 to 0.32 | missed |
| Score against strangers, whales of other days heard in the same directions | above +0.19, the level of 95% of them | +0.06, p .31 | missed |

112 pairs of whales on 29 station-days, 24 of them at VAC. The season of 2019-2020, which we had seen before we wrote the plan, gives +0.61 (0.46 to 0.74) from 132 pairs on 44 station-days.
Three planned variations leave the verdict as it is: without the two heaviest days +0.09, days in a row as one +0.06, without the days of [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524) 0.00. [All output](../../experiments/adeon/far-test.txt).

**The fourth does not: with one of six wrong verticals the test would have passed.** The vertical of each recorder is fitted, not measured, so the plan asked for the score with all of them 10 degrees off, in six directions. The fifth meets both conditions.

| Vertical | Score (95%) | 95% of strangers below | Both conditions |
| --- | --- | --- | --- |
| **As fitted, the planned score** | **+0.06 (-0.12 to 0.32)** | +0.19 | missed |
| Wrong 1 | +0.15 (-0.05 to 0.41) | +0.26 | missed |
| Wrong 2 | +0.06 (-0.14 to 0.26) | +0.14 | missed |
| Wrong 3 | +0.03 (-0.18 to 0.35) | +0.18 | missed |
| Wrong 4 | +0.09 (-0.17 to 0.45) | +0.23 | missed |
| **Wrong 5** | **+0.25 (0.06 to 0.54)** | **+0.24, p .04** | **met** |
| Wrong 6 | +0.11 (-0.03 to 0.34) | +0.18 | missed |

So "not confirmed" holds for the vertical that fits the clicks best, and it is not proof against an error of 10 degrees. @DenisSergeevitch [found this](https://github.com/DenisSergeevitch/whales2human/pull/1782#pullrequestreview-6496104644). An earlier version of this page said that no variation changes the verdict. [Output](../../experiments/adeon/far-tilts.txt).

## Could the test have seen it?

Yes, if whales there behaved as at BLE. These checks came after the score.

- **The measure works where the answer is known.** At BLE it gives +0.36 (0.30 to 0.44) in 2018-2019 and +0.33 (0.21 to 0.44) in 2019-2020. On opposite sides of the recorder the drifts are opposite, as they should be (-0.45 and -0.38).
- **The sample was large enough for that.** We drew days and pairs from BLE, as many as in the test. The rule passed in 92% of 1,000 draws. One in a thousand scored +0.06 or less.
- **The whales moved measurably.** The first and second half of a whale's track agree as well as before (+0.60, in 2019-2020 +0.55). They just did not agree with each other's.

## The days that were left out

The plan excluded 43 station-days, because [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) and [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152) had looked at directions there. 15 of them have a pair.

| 2018-2019 | Score | Pairs, station-days |
| --- | --- | --- |
| **The test** | **+0.06 (-0.12 to 0.32)** | 112 on 29 |
| Days left out | +0.54 (0.31 to 0.69) | 99 on 15 |
| All days together | +0.27 (0.07 to 0.48) | 211 on 44 |

Chance gives a difference this large between two groups of days with p = .027, and we looked at several things. We do not know the reason.

- **Chance** is possible.
- **Other animals** on the test days are unlikely. #1152 chose hours in which an analyst had confirmed sperm whales. But whales on the test days click at the same rhythm (0.54 s against 0.47 s), at the same pitch (3.4 and 3.5 kHz) and as loudly.
- **Groups may differ.** Whales may share a course on some days and not on others.
- **A current** can carry all whales on some days. This measure cannot tell drifting from swimming, so the +0.54 may not be the whales' doing.

## What to keep

This test left the finding where it was: a shared course **at one site**, and even there it is [inconclusive when every day counts the same](../../discoveries/shared-course-leverage.md). Whoever uses it elsewhere has to test it there first. A common course is a shared situation in any case, and no evidence that one whale listens to another.

**The next test held.** We repeated it on the season before, December 2017 to November 2018, under a [plan of its own](../../experiments/adeon/far-first-plan.md): [+0.56 (0.22 to 0.88)](../../discoveries/shared-course-hatteras.md) on 15 station-days, 13 of them at HAT. This failed test had only three days there and 24 at VAC. So the common course has been found at one site and in one season at a second. There 63 of 77 pairs come from two weeks, and a current is not ruled out. VAC stays unclear.

[Commands and tables](../../experiments/README.md#shared-course-at-other-sites) · [Source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [All failed theories](README.md)
