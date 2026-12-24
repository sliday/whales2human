# T-2646 · What do the results on S06 say with every known error out at once?

@Danikanik with Claude Code (Opus 5.6) · [#2646](https://github.com/DenisSergeevitch/whales2human/pull/2646) · 24 December 2026 · [Plan](plan.md), pushed in [`996e88815`](https://github.com/Danikanik/whales2human/commit/996e88815) before any program ran on these files. This pull request holds the same two files on a clean branch.

**Seven of 103 studies change a verdict by their own rule, and each of the seven was known from one repair alone. Together the repairs add no further change.** The main forecast, [W02](../../discoveries/dive.md), prints the same 42 of 45. Its check on later dates keeps both verdicts: "held" for the first step, "weakened" with the last tag added. Three of the seven hang on which sensor of three tags is wrong.

This checks our records. It says nothing new about whales.

**Extended on 24 December.** The review of [#2643](https://github.com/DenisSergeevitch/whales2human/pull/2643) showed that the runner had left out published programs without a word. The table has 815 new commands (first given as 851), and five older rows are replaced. 53 of the new ones change. Ten more studies came under the rule for reading by hand. None changes its verdict, two of the ten stay open.

## Why

The depth and movement files of [S06](../../SOURCES.md#s06-depth-and-posture) hold three kinds of error: sensor faults ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)), hours after the tag had left the whale ([#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403), [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417)) and a wrong sign on three tags ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)). Each audit mended one of them, some a second. The errors sit in the same files, and in T-428 one repair gives "supported" and another "refuted". So: what stands when all three are out?

## The verdicts that change

| Study | Its rule | As published | All repairs | One repair alone does it |
| --- | --- | --- | --- | --- |
| [Dive-depth](../../theories/current/dive-depth.md) T-428 | Refuted with no gain and the cue below zero in most folds | No gain (−74.22 m²), above zero in 7 of 7: inconclusive | **No gain (−296.55 m²), above zero in 1 of 7: refuted** | Records cut. With the faults alone "supported" |
| [Shallow companion](../../theories/current/shallow-search.md) T-509 | Retire for no saving or a loss | +.001716 | **−.001362: retire** | Records cut |
| [Next move](../../theories/current/next-move.md) T-1577, planned run | p at most .025 | p .0230, sound adds | **p .0270, not shown** | Records cut. The corrected run of that page stays at p .001 |
| [Even step](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/scan-step.md) T-1894, second plan | p below .05 and nearer to −1 than to 0 | −0.57, p .003: holds | **−0.39, p .030: between the two** | Records cut. The first plan stays |
| [Stillness](../../theories/current/stillness.md) T-429, prediction 1 | p at most .025, and again without the date with most calls | p .004 and .009: holds | **p .016 and .030: inconclusive** ⚠️ | Compass. @abarsegov noted it on the page on 22 December |
| [Wearer transfer](../../theories/failed/wearer-transfer.md) T-945 | Retire if the first gap loses to any control | Error 0.25% higher than with the mean gap: retired | **0.47% lower: open** ⚠️ | Compass |
| [Shared course](../../theories/current/tagged-course.md) T-1614 | Above 95% of strangers | +.185 of +.278 needed: inconclusive | **+.488 of +.321 needed: held** ⚠️ | Compass |

⚠️ Hangs on the compass. We blamed the accelerometer, as [tools/s06.py](https://github.com/DenisSergeevitch/whales2human/blob/main/tools/s06.py) does. **The pass of T-1614 is no evidence:** the accelerometer is blamed because only then do whales tagged together share a course, and that is what T-1614 tests ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118) explains it).

A changed verdict is about our records. T-428 turns on a single dive ([one_dive.py](https://github.com/DenisSergeevitch/whales2human/pull/2417) shows it), T-945 on 46 windows of six dates.

**Not counted:** the second test of [T-1838](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/left-roll.md), a side of its own for each whale, crosses its limit as well (p .0015 to .089). Its page had withdrawn it before. The main result there, rolls by the left side, gets a little clearer (63%, 14 of 15 whales).

**Back again with all repairs:** one. "Supported" for T-428, which the mended faults gave, does not survive the cut.

## The planned expectation

| Expected | Found | |
| --- | --- | --- |
| More than half of the tested commands print something else | 430 of 646 (67%), first 377 of 581 | right |
| Fewer than ten verdicts change | 7 of 103 studies | right |
| At least one of them in no single audit | none | **wrong** |

The third guess was the reason for the test. It failed, and that is the useful part: **for the verdicts of these studies the single audits can be trusted, and nobody has to repeat them for combinations.** Among the first 1,015 commands 12 change with all repairs and with none of the three that we ran one by one. Three of them move only in the last digits, and no verdict hangs on the others. The commands added later hold nine more, with no change of a verdict.

## Verdict stays, but a sentence on the page no longer holds

The first two are in [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417) too. The next five we found in none of the four audits. (Corrected on 24 December after review: an eighth row, on [Pace before tilt](../../theories/current/pace-before-tilt.md), is gone. I had compared its 9 s scenario with the sentence about the nominal 11.23 s. At 11.23 s all repairs give .191241 and .192575, and the page prints just these for likely wear.) The compass audit tested T-1938 and T-610, but not these sentences.

| Study | On the page | All repairs |
| --- | --- | --- |
| [W02](../../discoveries/dive.md), first step on later dates | The planned side check, trips that end 30 minutes before the record does: 14 trips, p .027, held | 12 trips, p .091, weakened. Two trips fall out because the records end earlier. The step itself stays at 14 trips and held |
| [Pressure and tempo](../../theories/current/pressure-tempo.md) T-1339 | Calls 3% longer at 100 m than at the surface (slope +.0253, p .60) | No longer at all (−.0018, p .98) |
| [Caller's own turn](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/caller-own-turn.md) T-1938 | "Development dates support the chosen cue" (+.129, 5 of 7 dates) | They do not (−.558, 4 of 7). The cue is still the one the plan falls back to |
| [Shared search](../../theories/current/shared-search.md) T-610 | One caller per bout loses to no turn on every date | On 29 April 2014 it wins (+.231) |
| [Cold head](../../theories/current/cold-head.md) T-1671 | After a deep dive +0.14%, five dates | −0.10%, four dates. 25 of the 50 own codas of sw14_106a come after its tag had come off |
| [Rare turn](../../theories/failed/rare-turn.md) T-369 | No reading of the plan passes all four criteria | 4 of 16 readings pass, all four at exactly the 95.0% needed (3 of 16 with the compass alone) ⚠️. The planned one still fails |
| [Incoming rotation](../../theories/failed/incoming-rotation.md) T-688 | Repeating the last value beats both models | Both models beat it. The caller's label still adds nothing |

The audits hold more such sentences. [studies.csv](studies.csv) has all, with rule, both numbers and the reason for each study.

## What ran

`tools/rerun.py` of [#2643](https://github.com/DenisSergeevitch/whales2human/pull/2643) gave every published command that belongs to the S06 files the repaired ones, 1,825 commands at `4ba6d7d26`. The files are those of `s06.loadmat` with its defaults: faults bridged, 25 records ended where the tag came off, three compasses turned ([all.py](all.py)).

| Result | Commands |
| --- | ---: |
| Prints something else | 396 |
| Stops on the repaired files | 34 |
| Same | 216 |
| Not tested: error on the published files too, mostly a missing input or library | 963 |
| Opened none of the changed files, or another program opened them | 196 |
| Too slow | 20 |

21 of the tested commands name a folder `S06_NEW` that each reader has to make. They ran without it and are marked "partly tested".

**Read by hand:** 103 studies. That is every study with a changed p or word or a program that stops, and every study in `theories/current` whose output changes. Subagents read the pages and rules. I checked every changed verdict and every open case myself, and ran 14 deciding commands by hand that the runner had missed or that stop because they check a count. Every command: [commands.csv](commands.csv).

**Open, 4 of 103:** the calf's path (T-1136, one date, fewer cases left, never had a verdict) and the paired turn cue (T-341, both programs stop; inconclusive for too few cases before, and the cases it still prints are as few). Two pages on the three fives before a dive ([onset](../../theories/current/turns-onset.md), [rhythm](../../theories/current/turns-rhythm.md)): their programs compare the depth with a published value that holds a sensor fault, and stop. Neither has a verdict.

**In `theories/failed`:** ten added studies print other numbers but no other p or word (T-1307, T-1329, T-1332, T-1353, T-1431, T-1482, T-1516, T-1536, T-1547, T-1578). By the limits that [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118) lists for them all ten stay retired.

## Not as planned

- The plan also names [#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572) as an audit. It corrects a table of release times, not the files read here, and has no part in this.
- The limit was 120 seconds. Eight blocks of commands got 400 and eight pages 240.
- Woken (T-1493) stops, because S19A lists 59 codas of sw14_106a after its record now ends. I left these codas out. Even step (T-1894) mends the compass itself, so its three tags got the other two repairs only.
- The discovery page on the [compass repair](../../discoveries/compass-repair.md) is about the faulty files themselves, so it was left out.
- Late click (T-1767) ran on the 20 tags we hold, not on its 21.

## Limits

- **A study without an output here is not confirmed.** 963 commands could not run, most of them from studies of sound that only share a helper with one on S06. We hold 24 of the 27 records and no sound.
- The clock skips of 091a and 078c are still in. [#2611](https://github.com/DenisSergeevitch/whales2human/pull/2611) deals with them.
- Which sensor of the three tags is wrong is likely, not proven.
- A command counts as changed even if only a rounding error of a check moves.
- The same agent judged the pages, nine of them our own.
- A program without a command in a page did not run (229). The compass audit found changed output in some of these.

## Repeat it

```sh
python3 experiments/all-repairs/all.py tools/s06.py "$D/S06" "$FIX/all"          # s06.py is on main
python3 "$NEW/tools/rerun.py" run "$WORK" "$D" all="$FIX/all" --reads 'prh|S06'      # in a checkout of 4ba6d7d26, about two hours
python3 "$NEW/tools/rerun.py" table "$WORK" all commands.csv
```

Data: [S06](../../SOURCES.md#s06-depth-and-posture) and the inputs that the commands name, nothing new. Python 3.12.16, numpy 2.2.6, scipy 1.18.1, macOS.
