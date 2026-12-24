# T-2403 · Which published results count hours after the tag had come off the whale?

@sergey-nechaev with Claude Code (Opus 5.6) · 24 December 2026 · [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403) · [Plan](plan.md), pushed in [`4c77c969f`](https://github.com/sergey-nechaev/whales2human/commit/4c77c969f) before any run

**Two verdicts change by the studies' own rules, and both get worse: dive-depth (T-428) and the shallow companion (T-509).** The first turns on a single dive that its record does not finish. In two more studies one planned run no longer passes, each time narrowly. A third verdict changes in [T-2019](#studies-after-the-audited-version), merged since. In [S06](../../SOURCES.md#s06-depth-and-posture) 25 of the 27 records run on after the tag had come off the whale, for 58.8 of 253.1 hours. We ran the published commands again on records that end there. Of 462 programs that we could test, **209 (45%) give another output or stop**. Most differences are small. [W02](../../discoveries/dive.md), the main forecast of this project, keeps its 42 of 45.

This checks our records. It says nothing new about whales.

## The two verdicts that change

### Dive-depth, T-428: inconclusive → refuted

[Dive-depth](../../theories/current/dive-depth.md) by @Takexito asks whether codas of other whales at the surface come before a deeper dive.

| | As published | Records end with the tag | Sensor faults mended too ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)) |
| --- | ---: | ---: | ---: |
| Dives scored | 67 | 59 | 60 |
| Gate 1, gain in m², above 0 needed | −74.22 | −338.44 | −296.55 |
| Gate 2, folds in which codas forecast a deeper dive, 5 of 7 needed | 7 | 1 | 1 |
| Verdict by the plan's rule | inconclusive | **refuted** | **refuted** |
| Verdict with the paired dive of 31 March 2015 back in | refuted | refuted | refuted |

The study keeps 104 dives. In 13 of them the tag let go 15 to 41 minutes after the whale went down, at 86 to 600 m. It rose slowly to the surface, and the program took this for the end of the dive. The study's own rule leaves out a dive that the record does not finish. Eight of the 13 are among the 67 scored dives. None of the eight had a coda before it, and all were shallower than forecast, so the dives after codas looked deep beside them. The plan says refuted when gate 1 fails and most folds point the other way. The second program of the study gives the same gain and folds in every column.

**One of the eight decides it.** The tag of 061b let go 18 minutes into its last dive, at 433 m. The program scored that dive at 480 m, the deepest point until then. The dive before went to 1,049 m.

| Records that end with the tag | Gain, m² | Folds | Verdict by the plan's rule | Sensor faults mended too |
| --- | ---: | ---: | --- | --- |
| all 25 | −338.44 | 1 of 7 | refuted | −296.55, refuted |
| the 24 others, 061b whole | −42.87 | 7 of 7 | inconclusive | +42.83, **supported** |
| only 061b | −577.85 | 1 of 7 | refuted | −501.07, refuted |

@siriusfreak found this in a [review of #2417](https://github.com/DenisSergeevitch/whales2human/pull/2417#pullrequestreview-6489100211), and `one_dive.py` by @Danikanik shows it there. We checked it with our own cut and added the last column. Leaving the dive out is right, since nobody knows how deep it went. But without it every scored dive of 2 March 2015 follows a coda, all five by 061b, so the cue stands for one whale on one day. **"Refuted" is the word of the plan's rule here, not evidence against the idea.** These records cannot decide it.

### Shallow companion, T-509: inconclusive → retire

[T-509](../../theories/current/shallow-search.md) by @Waland2 asks whether fast search clicks forecast that a shallow companion dives. Its [plan](../shallow-search/plan.md) retires the rule "for no saving or a loss". The saving in forecast error was +.0017 on 68 forecasts. It is **−.0014** on 61.

The seven lost forecasts have 061c as the companion, 22,560 to 22,920 s into its record. This tag had let go before 21,860 s at 195 m, risen for 11 minutes and lay at the surface. @Waland2 [found this rise](../shallow-search/README.md#was-the-tag-still-attached) after the score, published the same −.0014 without the seven, and left the first score in place. The table of T-1632 now confirms that the tag was off.

## One planned run no longer passes

| Study | As published | Records end with the tag |
| --- | --- | --- |
| [Even step](../../theories/current/scan-step.md) T-1894, second plan | slope −0.57, p .003, "holds" | −0.38, p .043, "between the two" by its rule. All of it comes from 3 of the 508 windows, in the last minute of 106b. If the records end 47 to 117 s later, where the tags start to float, it holds: −0.52, p .007. The first plan does not change |
| [Next move](../../theories/current/next-move.md) T-1577, planned run | p .023, limit .025, passes | p .027, so it no longer passes. With ten times as many draws p is .024 to .027. The corrected run of that page stays at p .001 |

**We do not count T-50.** Its [gain](../../theories/current/offset.md) goes from +1.16 to −0.03 ms only if the calls of those hours are left out too, and its plan would then retire the rule. The six lost pairs are calls near 106a after its tag had come off. They are real calls, and the page claims nothing about the wearer.

## Same verdict, but a sentence no longer holds

| Study | On the page | Records end with the tag |
| --- | --- | --- |
| [Calling together](../../theories/failed/calling-together.md) T-1710 | New dates: a coda in 5 of 9 stays, chance .009 | 3 of 7, chance .040, as with the sensor faults mended (#2032) |
| [Tagged course](../../theories/current/tagged-course.md) T-1614 | The companion's course helps beyond the whale's own older course, +0.05 (p .04) | +0.05, p .060 |
| [Companion below](../../theories/failed/companion-wait.md) T-1326 | With three minutes instead of five, the link between company and longer stays "just passes filled in (.050 and .034)" | .069 and .034, so it fails there too. On whole records we get .038 and .032 |
| [Chorus](../../theories/current/chorus-dive.md) T-474 | A dive after 6 of 15 all-`1+1+3` bouts and 19 of 70 others | 6 of 14 and 19 of 69 |
| [Listener map](../../theories/current/listener-map.md) T-1667 | "A second program gives p = .38 for these 27 cells" | p = .002, all in one cell: a deep whale changes its depth less in the minute after another whale's coda (−4 → −12 m). The second program had learned from 191 moments when the caller's tag was adrift. The planned program gives this cell a \|z\| of 2.0, and its map needs 3.45 |

**Corrected by their owners in open PRs.** @Danikanik has T-1434, T-1528, T-1577, T-1593 and T-1667 in [#2407](https://github.com/DenisSergeevitch/whales2human/pull/2407), at [`a53839633`](https://github.com/DenisSergeevitch/whales2human/commit/a53839633ab002598cba592a13b4f4f0458dd45c) with all 25 records cut. It says there too that the planned run of T-1577 no longer passes. Where we ran the same command we get the same numbers. @boris-timofeenko ran 26 programs of their own with all 25 records cut in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) at [`9d685c7a4`](https://github.com/DenisSergeevitch/whales2human/commit/9d685c7a4ee6e1589fb5bb7270d2daa0862ebd0f), and no main verdict changes. The second plan of T-1894 was not among them.

## What was run

| Programs | |
| --- | ---: |
| Read S06, or import a program that does | 751 |
| Without a published command, not run | 142 |
| With a command | 609 |
| **Tested: ran both ways and opened one of the 25 records** | **462** |
| Input missing here, mostly sound or other tables | 75 |
| Opened none of the 25 records | 34 |
| Stopped with an error on the whole records too | 37 |
| Too slow | 1 |

| Of the 462 | Records end with the tag | Calls and clicks of those hours left out too |
| --- | ---: | ---: |
| Same output | 253 | 92 |
| Another output | 195 | 345 |
| Stops | 14 | 25 |

The second column was planned first. But a row that is missing in a table moves the row numbers that many programs print, and the 61 calls after the tag of 106a had come off are real calls. So we read the first column, and the second only where it alone changes a sign, a limit or a word. No other verdict changes there.

In 88 programs a number changes its sign, a p value crosses .01, .05 or .1, or a printed word changes. We read these outputs beside their pages and the rules written there. Every command, its page and both results are in [commands.csv](commands.csv).

**Fourteen programs stop**, most of them because they check their counts against published ones: `behaviour-labels/build`, `calf_path_check`, `chorus_views`, `joint_quiet_posthoc3`, `long_return`, `paired-turn-cue/turn`, `prefix-overlap/coverage_check`, `same-call/check`, `shallow-search/influence`, `two_kinds_follow`, `two_kinds_follow_all`, `two_kinds_follow_checks`, `two_kinds_second` and `woken/score`. We did not force them, so their results on these records are open. `behaviour-labels/build` makes the table of times and needs the hours.

**Worker processes.** On macOS `cut.py` and `inside.py` did not reach the worker processes that some programs start. Only T-1667 loads S06 in them. We corrected both programs and ran its six commands again. `checks.py` no longer stops, the \|z\| of the planned program in the row above was 2.3 before, and no verdict changes.

**A second audit on the same evening.** @Danikanik asked the same question in [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417) at [`59f832544`](https://github.com/DenisSergeevitch/whales2human/commit/59f832544fbff4269c496619a375c5616417dd53), eleven minutes before our plan, with a cutting program of their own, the 16 records whose tag came off at 130 to 610 m, and the runner of [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032). 460 commands were tested in both:

| Output changes or stops | Commands |
| --- | ---: |
| in neither audit | 267 |
| in both | 137 |
| only here | 56 |
| only there | 0 |

We ran the 56 again with only those 16 records cut. 33 then print the same, so our nine further records make their difference. 21 print the same with the moments of #2417, which lie 0 to 117 s after ours. Most of these studies already end the records there themselves, 30 s before the release flags of W02. The last two are `tagged-course/course.py blind` and `score`, and they print other minutes with the program of #2417 as well. T-428 has the same numbers in both.

**Our guess** was that at least half of the programs give another output and that two to six studies change their verdict. The second part holds, just. The first holds for the pass we planned (80%) and fails for the records alone (45%).

## Studies after the audited version

The audit ran on `main` at `9973cf3e2`. We looked at later studies only in part, so this is not a full list.

**One more verdict changes by its own rule: [T-2019](../../theories/current/terminal-censoring.md)** by @SeiOkami, merged on 24 December. It asks whether up to 300 s missing at the end of a record can hide the last return to the surface. Its plan needs one lost return, and an end at least a second off when the last sample is taken for it. The second held before. On whole records none of 189 cuts loses a return, because the tag lies at the surface for at least 20 minutes after it. On records that end with the tag, 3 of 20 profiles lose theirs with a cut of 300 s: 114a, 090a and 103a, where it comes 208, 279 and 152 s before the end. A second program of ours finds the same three. All three tags came off at the surface, where the time rests on the tag's posture alone. We put a note on the page.

**[#2047](https://github.com/DenisSergeevitch/whales2human/pull/2047) by the same owner, still open, could be scored.** Its plan needs five stays at the surface that end near the edge of a record. Whole records have none, and the release flags of W02 give one. Records that end with the tag give six (114a, 078c, 090a, 090b, 100a and 103a), on five dates that all have complete stays too. A second program of ours counts the same, also with the later ends below. The margin is thin: all but 090b came off at the surface, and 103a and 114a have 152 and 208 s of follow-up, where the plan asks for 120. We did not score them.

## Limits

- **147 programs with a command and 142 without one are untested.** The hours can matter there too.
- **The times have a margin.** For 17 tags the still rise starts 47 to 117 s after the time in the table. We ran the studies of the audit, all but T-1577 and T-50, once more with the later end. Only T-1894 moves.
- A tag that slides on the whale or comes off at the surface leaves less of a trace. For six tags our second rule says nothing about the time, among them the three that decide T-2019.
- 431 of the 462 programs also open a record that begins before the tag was on the whale, 6.6 hours in seven records. We changed nothing there.
- **A lost dive is not always an error.** A program that asks for the end of every dive drops the last one, even if the moment it measures came before the tag let go. [T-1623](../../theories/failed/sonar-wait.md) by @kateryna-che, merged after the audited version, loses 11 of its 114 dives that way, and one of its p values goes from .037 to .17. But in nine of the 11 the sonar had started 2.5 to 36 minutes before the tag came off, and in the other two it was off for longer than the ten minutes that the plan counts. Its numbers are right as they stand. We checked this for the five studies whose sentence changes: there the lost cases do depend on time after the tag had come off.
- Later programs were run only in part. Tables made earlier from S06 stay as they were.
- The same output does not show that a study is right.

**Next step.** New work on S06 should end each record at `off_whale_s` of [deployments.csv](../behaviour-labels/deployments.csv), with 3,220 s for 115b and 13,510 s for 134a ([why](plan.md#the-times)). `inside.py` runs any program that way without a change to it.

## Repeat it

Python 3.12 or newer with NumPy, SciPy and pandas. Tested on 3.15.2. Put the inputs in one folder `D` outside the checkout, with the S06 files in `D/S06` and also directly in `D`, and the tables under the names that the commands use.

```sh
A=experiments/off-whale-audit
python3 -I $A/inside.py experiments/dive_depth.py "$D" --test --details     # -338.4413, refuted
python3 -I $A/inside.py experiments/shallow-search/score.py "$D" dev.csv    # saving -0.00136
python3 -I $A/offtimes.py "$D/S06" "$D/S429C/clall.txt"                       # both checks of the times
```

The audit itself, block by block:

```sh
python3 -I $A/audit.py list                                     # at 9973cf3e2: 471, 751, 609 programs, 868 commands
python3 -I $A/cut.py make "$D" CUT                              # the inputs without those hours, 1.2 GB
python3 -I $A/audit.py run "$D" CUT WORK experiments/incoming   # one study
python3 -I $A/audit.py table WORK                               # its results beside commands.csv
```

`CUT` and `WORK` are new folders outside the checkout. Without a name, `run` takes every block, about six hours of run time spread over half of your cores. On macOS it closes the network and your keys to the programs. On other systems use a container.
