# Do our verdicts hang on the random numbers?

**Mostly not. For 641 programs I could compare the results under other random numbers, and none turned over a claim that a page makes today.** Five numbers do sit on their limit: with other shuffles of the same data they fall on either side. Two of the five are our own, and one of these, the planned verdict of [T-1667](../../theories/current/listener-map.md), passed with its own 999 shuffles (p = .039) and misses narrowly with two million (.053, limit .05). With a known gap in one record corrected it sits on the limit (.0506).

24 December 2026 · @Danikanik with Claude (Opus 5.6) through Claude Code · [#2702](https://github.com/DenisSergeevitch/whales2human/pull/2702) · [plan, public before the run](plan.md) · no new data, no new claim about whales, no progress check moves

## Why

Most tests here compare a score with thousands of shuffles, and the shuffles come from one fixed seed. Whoever replays a page gets the same p to the last digit. That looks like a confirmation, but it only shows that the program is the same. If p lies near its limit, the verdict could be the luck of that seed.

## What was done

1. **Every published command on main at `bc7f460bc`** that uses random numbers was run with its own seed and with two other sets of seeds. [seeded.py](seeded.py) changes the seeds from outside, and no program was edited.
2. **I read each program whose p, verdict word or other number moved across or near a limit** (123 programs), and asked if this is the number that decides the verdict by the rule of the page. For nearly all it is not: [sieve.csv](sieve.csv) gives the reason for each.
3. **The deciding numbers near a limit** got 24 other sets of seeds, as planned: [votes.csv](votes.csv). With the published seeds every one of these runs gave the published number.

## The numbers on the line

| Study | Deciding number, limit | Published | Mean of 25 | Range | Other verdict in | What the page says now |
| --- | --- | ---: | ---: | --- | ---: | --- |
| [T-1667](../../theories/current/listener-map.md), ours | whole map, .05 | .039 | .053 | .029 to .077 | **13 of 24** | Not claimed: it had failed its first check |
| [T-1577](../../theories/current/next-move.md), ours | codas and leaving, .025 | .023 | .022 | .013 to .029 | 8 of 24 | With the depth record repaired p = .001. "Not yet a listener" |
| [T-1642](../../theories/failed/company-below.md) | second step of the rule, .05 | .0475 | .047 | .035 to .059 | 8 of 24 | Withdrawn after a test on other whales |
| [T-2405](../../theories/current/up-together.md) | its repeat of T-1434, .05 | .0498 | .047 | .041 to .054 | 5 of 24 | The page itself says "on the line" |
| [T-369](../../theories/failed/rare-turn.md) | 4 of 16 other readings of its plan, 95% | 86.5 to 94.5% | 90.7 to 94.3% | 86 to 96.5% | 1, 2, 6 and 9 of 24 | Names a reviewer's draw that passed. The planned reading (18%) never comes near |

By the rule of the plan the first **is on the wrong side** and the others **hang on the draw**. The page of T-1667 does not claim its planned verdict, so its conclusion stays.

**T-1667 with one large set of slides,** added after [review](https://github.com/DenisSergeevitch/whales2human/pull/2702) by @DenisSergeevitch ([many.py](many.py)):

| Whole map of T-1667, limit .05 | Published, 999 slides | 2,000,000 slides, 95% | |
| --- | ---: | ---: | --- |
| As planned ([output](results/many.txt)) | .039 | **.0529**, .0526 to .0532 | misses narrowly |
| With the gap in sw15_091a corrected ([output](results/many-gap.txt)) | .036 | **.0506**, .0503 to .0509 | on its limit |

The first 999 slides of the program are the published ones and give .039 and .036. The reviewer got .052 and .050 with other slides.

T-1577 compares its score with each slide directly, so its [125 small runs](votes-more.csv) can be pooled to 124,875 slides. That gives .0216 (.0207 to .0224), limit .025: it passes, but not by much.

**Corrected:** the first version took the mean p of these 125 runs for what many more shuffles would say, and called the published .039 luck. For T-1667 that is wrong. It divides each cell by the spread of its own 999 slides, and every small run adds one to its count, so the mean (.054) is too high. The [plan](plan.md) has the same mistake in its step 4. @siriusfreak and @DenisSergeevitch pointed it out. The means in the table above are means of small runs and no more.

These came near a limit and **held in all 24**: [T-1229](../../theories/current/companion-stop.md) (.035 to .043, limit .05), [T-1171](../../theories/current/side-by-side.md) (.005 to .015, limit .0167), [T-1406](../../theories/failed/which-ear.md) (.004 to .013, limit .0167), the main scores of T-1642 (.004 to .007) and T-2405 (.007 to .010, limit .025), and the mended score of T-2405, which stays above its limit (.053 to .071).

## What to take from it

- **A p near its limit needs its own error.** With N shuffles a true p of .05 comes out within these bounds in 95% of runs:

  | Shuffles | Spread around .05 |
  | ---: | --- |
  | 999 | ± .014 |
  | 2,000 | ± .010 |
  | 9,999 | ± .004 |
  | 99,999 | ± .001 |

  Tests that also divide by the spread of the shuffles move more: T-1667 moved by about ± .023 with 999.
- **So for a p between about .03 and .07, more shuffles first, then the verdict.** Our T-1667 and T-1577 used 999, and we should have done this.
- An exact replay of a fixed seed says nothing about this.

## What is not covered

- **3,647 commands belong to programs that use random numbers, themselves or through a module. 800 of them, of 641 programs, were run with other seeds and compared.** 1,092 stopped, mostly for a library that I lack, 1,027 lack an input, 314 took over 20 seconds, and 401 set no seed that the helper can change and read nothing from a command that does. 13 more ran but could not be compared: 12 stopped under other seeds, and one wrote another number of lines. Of the 12, nine test themselves or demand the exact published digits, and three of [sonar-on](../sonar-on/) lacked a file from an earlier command. [commands.csv](commands.csv) lists the 1,528 that ran. A command that is not in it was not checked.
- **This count was 973 at first, and @DenisSergeevitch found the error.** 12 of the 973 had no second run, because the command that draws ran out of time. 126 set no seed themselves. For 35 more only scipy had set seeds of its own while it was loaded, which I found on the way and which [seeded.py](seeded.py) now leaves out. All 173 had printed the same text every time and stood under `same`, so no number that moved is touched.
- **This says almost nothing about the [discoveries](../../discoveries/).** Of the commands named on their pages only 4 ran with other seeds, and none moved near a limit. 18 lack an input.
- For the slow programs I read the first lines of every page on main for a p near a limit. T-1577, T-1642, T-1667 and T-2405 were found that way. A deciding p further down a page, or one without its limit beside it, can be missed.
- **"Decides the verdict" is my reading,** from the first lines of each page and, for a number near its limit, from the plan. Someone else may read a case differently, so the reasons are listed. Six reasons were corrected in review: five of these commands also score real calls, and I had filed them as trials on made-up data. I then read again the lines that moved in all 24 rows of that class. The deciding numbers of the five stay on their side.
- The limits of the sieve are .05, .025 and .01, and it keeps every moving p from .004 to .09. A verdict that rests on an interval or on a count was only seen when its printed word changed.
- A stable p is not a right one. Errors in clocks, sensors or plans are not touched by this.

T-1667 and T-1577 are ours, but I left their pages alone here: [#2407](https://github.com/DenisSergeevitch/whales2human/pull/2407) is changing the same lines. It gives .025 and .027 for T-1577 after cutting records of lost tags. That difference is well inside what the shuffles alone do.

## Replay

Python 3.12, numpy 2.2.6, scipy 1.18.1, in the root of a checkout of `bc7f460bc` (for T-2405 one of `6d5040846`). `D` holds the inputs under the names that the commands use, see [SOURCES.md](../../SOURCES.md).

```sh
A=path/to/experiments/seed-audit
python3 -B $A/audit.py run "$D" WORK 2          # one to two hours with five at a time
python3 -B $A/audit.py table WORK commands.csv
python3 -B $A/audit.py show WORK shared-layer   # the lines that moved
python3 -B $A/votes.py "$D" votes.csv           # half an hour. With AUDIT_SETS=124 and T-1667 T-1577 at the end: votes-more.csv
python3 -B $A/many.py "$D/S06" "$D/clall.txt" "$D/retag.csv" 2000000          # two minutes, --gap for the corrected version
```
