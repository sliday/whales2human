# T-2032 · Which published results read a sensor fault as depth?

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) · [Plan](plan.md), pushed in [`fc2643f18`](https://github.com/sergey-nechaev/whales2human/commit/fc2643f18) before any run · Corrected on 24 December in [#2556](https://github.com/DenisSergeevitch/whales2human/pull/2556)

**We found one study whose verdict changes, dive-depth (T-428). We do not read it as support for the effect.** The depth records of [S06](../../SOURCES.md#s06-depth-and-posture) hold 33 sensor faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927)). We ran the published commands twice, with the faults and with a straight line in their place. Of 382 programs that we could test, **136 (36%) give another output**. Our guess was at most one in five, so it failed. Most differences are small.

This checks our records. It says nothing new about whales.

## The verdict that changes

[Dive-depth](../../theories/current/dive-depth.md) asks whether surface codas precede a deeper dive. Its first gate needs a gain above 0.

| | As recorded | Mended | Mended, and ended when the tag came off |
| --- | ---: | ---: | ---: |
| Dives scored | 67 | 68 | 60 |
| Gate 1, gain in m² | −74.22 | +44.24 | −296.55 |
| Gate 2, folds in which codas forecast a deeper dive, 5 of 7 needed | 7 | 7 | 1 |
| Printed verdict | inconclusive | supported | refuted |
| Gain on later dates, m² | +339.84 | +284.02 | −67.15 |
| Gate 1 with the paired dive of 31 March 2015 back in | −2,112.81, refuted | −2,355.94, refuted | −232.05, refuted |

One dive of 114a decides this. The frozen rule drops it for a spike of 0.2 s at the surface. The page already says that the sign of the effect is not identified: one paired dive reverses it, and with mended depth it still does. So we read the change as a sign of how little the score can carry. The owner has known about this dive since our [comment on #428](https://github.com/DenisSergeevitch/whales2human/pull/428). The page keeps its status and has a dated note now.

**"Supported" also counts dives that no whale finished.** We added the last column on 24 December, after the scores were known. In 13 of the 105 dives that the study keeps, the tag came off 15 to 41 minutes into the dive. Its slow rise was read as the end of the dive. The study's own rule leaves out a dive that the record does not finish. The 8 such dives among the 68 had no coda before them, and all were shallower than forecast. So the dives after codas looked deep beside them. Without these 8 the program prints "refuted", with the faults mended or not. The audit of those hours is [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403). Its `inside.py` and `mended.py` together give this column.

**One of the 8 decides that too.** Added in [#2556](https://github.com/DenisSergeevitch/whales2human/pull/2556). The tag left 061b in the middle of its last dive, after 18 minutes and at 433 m. With only this dive kept, the gain is −42.87 with 7 of 7 folds, "inconclusive", or +42.83 with 7 of 7 and "supported" once the faults are mended. @siriusfreak found this in a [review of #2417](https://github.com/DenisSergeevitch/whales2human/pull/2417#pullrequestreview-6489100211), and `one_dive.py` there shows it. So the printed word hangs on one dive of 114a and one of 061b. These records settle the sign neither way.

Two others got the same numbers here and for T-1528 below. [@egbred](https://github.com/DenisSergeevitch/whales2human/pull/2032#issuecomment-8005301941) mended the depth with their own code and ran the published programs. [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2032#pullrequestreview-6486137658) wrote their own programs from the plans alone.

## Same verdict, but a sentence no longer holds

| Study | On the page | Mended |
| --- | --- | --- |
| [One depth in one dive?](../../theories/failed/same-depth.md) T-1528 | Nearer by 2.9%, p .16. "Every version leans the same way" | Nearer by 0.1%, p .48. Five of the twelve versions lean the other way, by 0.1 to 1.2% and in metres by 1.1 m. Half the distance would be found in 62% of tries, not 89% |
| [Depthreach](../../theories/failed/depthreach.md) T-732 | The cue raised the development error by 0.51% | It lowers it by 0.44%. The rule needs 2% |
| [Hydrotime](../../theories/failed/hydrotime.md) T-760 | H1 loses on later dates, −0.0032 | It gains, +0.0080, but still loses on development dates, −0.0122 |
| [Last minute, new pair](../../theories/failed/last-minute-new-pair.md) T-1452 | Four shared stays, left apart each time | Two. Still no verdict |
| [Calling together](../../theories/failed/calling-together.md) T-1710 | New dates: a coda in 5 of 9 stays, chance .009 | 3 of 7, chance .040. Without 106 it is .097, not .018 |

T-1528 has a larger test on other tags, [T-1566](../../theories/current/same-depth-again.md), which does not read S06 depth.

By a program that matched the numbers, 50 of the 87 pages behind these commands print one that moves. Some are missed, and a short number can match by chance. In [commands.csv](commands.csv) each command has its result, its page and up to three of these numbers, published → mended.

## What was run

| Programs | |
| --- | ---: |
| Read S06 depth, or import a program that does | 698 |
| Without a published command, not run | 134 |
| With a command | 564 |
| **Tested: ran both ways, on a record with a fault or on a table made from one** | **382** |
| Input missing, mostly sound or other tables | 90 |
| Stopped with an error | 57 |
| Did not open S06 depth | 34 |
| Too slow | 1 |

The 564 programs have 818 commands: 363 same, 173 differ, 282 not tested.

**Two rounds.** At first every command ran alone, so a check that reads the output of its scorer found no file. @egbred [noticed this](https://github.com/DenisSergeevitch/whales2human/pull/2032#issuecomment-8005301941). On 24 December [`audit.py`](audit.py) ran the blocks of our pages, all but one, each in its own order, with one output folder and with its redirections. That tested 54 commands more, of 43 programs. 12 of them give another output, and no verdict changes. It repeats 477 of the 482 results of the first round and contradicts none. The other five keep their first result: four need longer than two minutes, and one is in the block that we left out, because its scorer `injected_response.py` starts many processes. The column `first` names the commands that must run before.

Another program, [`mended.py`](mended.py), had repeated the 482 tested commands of the first round with the same fault rule and agreed on each.

**Worker processes.** Three programs of [T-1667](../../theories/current/listener-map.md) start worker processes that load the depth again. The first round reached them. On macOS `mended.py`, and with it the second round, did not until 24 December. We ran their six commands again: they differ as before, and the four that the first round finished in two minutes print the same numbers as then. Two cells of `commands.csv` were wrong and are empty now. No other tested program loads S06 in a worker.

One program refuses the mended data. `prefix-overlap/coverage_check.py` expects sw134a to be attached from second 0. That start came from a fault. Mended, the tag is attached from second 310, and 6 of 133 calls fall before it. The other results of that program stay the same.

## Not as planned

- We looked for changed signs, p values that cross a limit and changed words in every output that differs. We read the page and its written rule for every study whose totals moved by more than about 2%, and for part of the others. The plan promised to read every page.
- Thirteen programs needed more than two minutes. They got 25. One still did not end, `injected_response.py`.
- The first pass had wrong paths for some inputs, and one source ([S58B](../../SOURCES.md)) was added later. Those commands ran again.
- The first round ran every command alone. The second, after the review of @egbred, is described above. Its program is a cleaned version of the first one with the order added. It finds the same 818 commands.
- Numbers that agree to nine digits count as equal. Two programs changed only later digits of a file, and so did two equal runs. They count as the same. `after-tagging/checks.py` prints three random lines. Its other lines moved a little and no verdict did.

## Limits

- **282 commands are untested.** A fault can matter there too.
- A straight line is not the true depth. For a dive that contains a fault, the mended number is a better guess and not a measurement.
- The rule for a fault was made on these same files. It finds jumps. It does not find slow drift.
- Tables made earlier from S06 stay as they were.
- The same output does not show that a study is right.

**Next step.** New work on S06 depth should mend `p` first or leave out the stretches listed in #1927. `mended.py` runs any program that way without a change to it. It matters for work that is on its way: @ponikarovskii [counted](https://github.com/DenisSergeevitch/whales2human/pull/2032#issuecomment-8005831780) 87 open PRs with a program that reads `p` from such files, 80 of them without a word about faults (a word search, 23 December).

## Open pull requests

Two word searches looked for programs that seem to read S06 depth.

- 23 December, 21:50 UTC: 107 of the PRs open then, up to #2408. We used the heads of 24 December, 01:12 UTC. By that time 20 of them were merged.
- 24 December, 02:10 UTC: 25 more, among the 654 PRs open then, up to #2511, and the 105 merged since 21:22 UTC. We used the heads of that minute, too.

Our own [#1871](https://github.com/DenisSergeevitch/whales2human/pull/1871), [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927), [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118) and [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403) are left out. Nine of the 132 open no S06 file. We ran the programs of the others as recorded and mended. **[open-prs.csv](open-prs.csv) has the PR, the commit, the command and the result.** Newer PRs are not covered.

| | PRs |
| --- | ---: |
| Same output | 79 |
| Other numbers, listed below | 38 |
| Not run, they need the sound of S04 or S07: [#837](https://github.com/DenisSergeevitch/whales2human/pull/837), [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474), [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534), [#2015](https://github.com/DenisSergeevitch/whales2human/pull/2015), [#2480](https://github.com/DenisSergeevitch/whales2human/pull/2480) | 5 |
| Not run, it needs S06 as one ZIP file and a second source: [#1816](https://github.com/DenisSergeevitch/whales2human/pull/1816) | 1 |

**Two printed verdicts change.** In [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931), and its page already says so. And in [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417), which scores dive-depth again. In the other 36 the deciding number stays on its side of the limit, or the page sets none.

| PR | What moves, as recorded → mended | What decides, and its limit |
| --- | --- | --- |
| [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) | Nine sounds before a turn: p .045 → .009, limit .03 | The program prints "something is heard" instead of "nothing shown". @Danikanik found this with cut and mended records (p .014). It fails both checks of the plan, so the page claims nothing |
| [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417) | Scores dive-depth (T-428) again. As published, and with the last dive of 061b kept: "inconclusive" → "supported" | The change described [above](#the-verdict-that-changes). With every record ended when the tag came off, it prints "refuted" both ways |
| [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) | Gains of two dates, in the fifth digit | Gain −0.76 mbit/s, must be above 0. Same |
| [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Departures left out, 78 → 77 | A fast call before 1 of 87 departures, half are needed. Same |
| [#1461](https://github.com/DenisSergeevitch/whales2human/pull/1461) | Complete dives of one tag, 5 → 4 | 7 pairs on one date, 20 on four are needed. Same |
| [#1576](https://github.com/DenisSergeevitch/whales2human/pull/1576) | 6 of the 154 checks of its self-test fail. They pin what the faults do, such as 188 minutes added to 134a | Fast trips 19 of 20 away, slower 2 of 25. Later dates 9 of 9 and 2 of 5. Same |
| [#1606](https://github.com/DenisSergeevitch/whales2human/pull/1606) | 19 → 18 rests | No call in the last minute, p .0012 → .0028. In the four minutes before, 3 rests with a call, p .0056 → 2 rests, p .0053. Limit .05 |
| [#1623](https://github.com/DenisSergeevitch/whales2human/pull/1623) | Dives in the recount, 139 → 138 | p .61 and .44. Same |
| [#1634](https://github.com/DenisSergeevitch/whales2human/pull/1634) | Descents left out | 1 of 3 and 5 of 9 come back, four starts on each side are needed. Same |
| [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) | Moments left out | Error .10838 with the cue and .10844 without, it must save .001. Same |
| [#1640](https://github.com/DenisSergeevitch/whales2human/pull/1640) | 1,807 → 1,809 decisions | Error with the cue .01409, without it .01406 → .01409 and .01405. It must save .001 |
| [#1724](https://github.com/DenisSergeevitch/whales2human/pull/1724) | Departures counted on the earlier dates, 21 → 20 | 2 hits in 86 alerts, gain below 0. Same |
| [#1800](https://github.com/DenisSergeevitch/whales2human/pull/1800) | One count of two unstable cases, and values in its table of windows | Both losses in 4 of 8 cases, most are needed. Same |
| [#1869](https://github.com/DenisSergeevitch/whales2human/pull/1869) | Sperm whales on their right side, p .272 → .275 | The prediction is about killer whales. Same |
| [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895) | Held-out score of 12 versions of its model: 86 to 95%, one 58% → 86 to 94%, one 62% | Its main score reads a table made earlier, which stays as it was |
| [#1918](https://github.com/DenisSergeevitch/whales2human/pull/1918) | Contrast +.000135 → +.000141 | 7 reversals, 10 are needed. Same |
| [#1928](https://github.com/DenisSergeevitch/whales2human/pull/1928) | 468 → 464 of 2,133 calls get another phase | Any such call decides |
| [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) | 24 of 150 → 24 of 144 dives, 3 of 112 → 3 of 110 | `5R1` makes 55% of 333 calls on the way down and 0 of 91 on the way up. Same. No limit set |
| [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) | Deepest point after the tag came off: 8 → 6 m and 291 → 6 m | 25 end times. Same |
| [#1955](https://github.com/DenisSergeevitch/whales2human/pull/1955) | First and last deep second of three records | All errors. Same |
| [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) | 23 of 305 → 23 of 263 in the row with dives of any length | This is what the PR corrects. Its rows for longer dives have 23 of 263 both ways |
| [#2021](https://github.com/DenisSergeevitch/whales2human/pull/2021) | 117 → 113 pairs | No pair qualifies on both sides. Same |
| [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) | One count of the clock table, 6 → 4 | Who goes first is read from photographs, 63.7%. Same |
| [#2034](https://github.com/DenisSergeevitch/whales2human/pull/2034) | 169 → 171 moments in one comparison | 0 of 41 against 37 of 311. Same |
| [#2042](https://github.com/DenisSergeevitch/whales2human/pull/2042) | Contrast +.0107 → +.0098 | Above 0 on 7 dates, 8 are needed. Same. On its page |
| [#2044](https://github.com/DenisSergeevitch/whales2human/pull/2044) | One check: 163 → 162 cases, gain .0006 → .0021 | Gain .0004 over all cases. Same |
| [#2065](https://github.com/DenisSergeevitch/whales2human/pull/2065) | T +.0528 (.0165 to .0892) → +.0530 (.0169 to .0890) | No limit set |
| [#2074](https://github.com/DenisSergeevitch/whales2human/pull/2074) | Product of neighbouring ranks +.056, p .0044 → +.051, p .0054 | Limit .05. On its page |
| [#2100](https://github.com/DenisSergeevitch/whales2human/pull/2100) | Six values in two output files | Error 1.42 s with the cue and 1.31 s without, it must fall. Same |
| [#2139](https://github.com/DenisSergeevitch/whales2human/pull/2139) | Off Dominica 142 → 136 rests, p .0003 to .0025 → .0003 to .0023 | Tags of the Azores, p .081, limit .05. Same |
| [#2348](https://github.com/DenisSergeevitch/whales2human/pull/2348) | The cue raises the error by 4.30% → 4.09% | It must lower it |
| [#2407](https://github.com/DenisSergeevitch/whales2human/pull/2407) | T-1577 with more draws: a coda in the last minute adds +.2115 → +.2129 bits, p .0210 → .0218 | Limit .025 |
| [#2428](https://github.com/DenisSergeevitch/whales2human/pull/2428) | Its tool lists the faults of S06. In mended files it does not see them, and one of its nine self-tests fails | It is about the faults. No limit |
| [#2437](https://github.com/DenisSergeevitch/whales2human/pull/2437) | One depth, 6.47 → 7.12 m | 1 matched moment, 20 are needed. Same |
| [#2447](https://github.com/DenisSergeevitch/whales2human/pull/2447) | 078a: 84 → 85 shallow minutes, and 3.26% → 3.64% of deals leave its rests without a call. All tags together p 9.3e-07 → 1.0e-06 | No call in any rest. Same. No limit set |
| [#2477](https://github.com/DenisSergeevitch/whales2human/pull/2477) | T-1434 dealt again: p .2200 → .2102, side check .0276 → .0262 | Limit .05. If a dealt dive must end before the next one, .2276 → .2284 and .0968 → .0988 |
| [#2495](https://github.com/DenisSergeevitch/whales2human/pull/2495) | Edges of three chance ranges, in the last digit | Its rule prints "YES" and "NO". Same |
| [#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508) | After tagging (T-1546): planned p .0008 → .0004. Another whale's codas (T-1577): p .036 → .040 | Limit .05. The PR asks whether a second run prints the same |

"Same" means the same printed line in both runs. A PR that has moved on since then needs a new run.

**This replaces our first list, which was wrong in places.** For some PRs we had run one command of several, or had not looked into workers and output files. [#1634](https://github.com/DenisSergeevitch/whales2human/pull/1634), [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895), [#2044](https://github.com/DenisSergeevitch/whales2human/pull/2044) and [#2100](https://github.com/DenisSergeevitch/whales2human/pull/2100) stood there as "same output" and do change. [#94](https://github.com/DenisSergeevitch/whales2human/pull/94), [#112](https://github.com/DenisSergeevitch/whales2human/pull/112), [#1078](https://github.com/DenisSergeevitch/whales2human/pull/1078), [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931), [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023), [#2065](https://github.com/DenisSergeevitch/whales2human/pull/2065), [#2109](https://github.com/DenisSergeevitch/whales2human/pull/2109) and [#2274](https://github.com/DenisSergeevitch/whales2human/pull/2274) stood as untested and could be run. The first list had no commits and no commands, as [@DenisSergeevitch noted](https://github.com/DenisSergeevitch/whales2human/pull/2032#pullrequestreview-6489064144). The second list, merged with [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032), gave the wrong date for its search, ended at #2408 without saying so, and marked 35 commands as ours that the PRs print themselves.

## Repeat it

Python 3.12 or newer with NumPy, SciPy and pandas. Tested on 3.15.2. Put the inputs in one folder `D` outside the checkout, with the S06 files in `D/S06` and also directly in `D`.

```sh
python3 -I experiments/fault-audit/mended.py compare experiments/dive_depth_check.py "$D"
python3 -I experiments/fault-audit/mended.py compare experiments/same-depth/same_depth.py "$D/S06"
python3 -I experiments/fault-audit/mended.py table "$D" dive_depth
```

The first two print the lines that differ: a gain of −74.220200 against +44.236636, and p 0.1562 against 0.4844. The third compares the commands of one study with `commands.csv`. Without a name it runs all of them, which takes about two hours of processor time. The fault rule is that of #1927 at commit [`e8e3a6c6`](https://github.com/DenisSergeevitch/whales2human/blob/e8e3a6c6069eace7d259f5986d154d45c8c85a7e/experiments/pressure-faults/faults.py).

The audit itself, block by block:

```sh
python3 -I experiments/fault-audit/audit.py list                              # at 4ba6d7d26: 423, 698, 564 programs, 818 commands
python3 -I experiments/fault-audit/audit.py run "$D" WORK experiments/incoming  # one study, half a minute
python3 -I experiments/fault-audit/audit.py table WORK                        # its results beside commands.csv
```

A row of `open-prs.csv`, here one of #1606:

```sh
A=$PWD/experiments/fault-audit
git fetch origin refs/pull/1606/head && git worktree add ../pr1606 a4c3353ff390f1860129d29a90b5bdad52d3c105 && cd ../pr1606
python3 -I "$A/mended.py" compare experiments/deaf-minute/deaf_minute.py "$D/S06" "$D/retag.csv"
```

`$O` in a row is an empty folder for output. `source` is `page` for a command as the PR prints it and `ours` for one that we put together from its usage text. `note` names special folders. This runs the code of a PR, so read it first or use a container.

`WORK` is a new folder outside the checkout. Without a name, `run` takes every block, about three hours of processor time. On macOS it closes the network and your keys to the programs. On other systems use a container.
