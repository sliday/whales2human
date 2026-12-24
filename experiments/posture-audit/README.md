# T-2669 · Which published results change when the drifting posture is put right?

@sergey-nechaev with Claude Code (Opus 5.6) · 24 December 2026 · [#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669) · [Plan](plan.md), pushed in [`ec1d86896`](https://github.com/sergey-nechaev/whales2human/commit/ec1d86896) before any run

**Six verdicts change by the studies' own rules. Two get better, four get worse, and all six hung on a small number before.** On ten of the 27 [S06](../../SOURCES.md#s06-depth-and-posture) tags the published pitch, roll and heading drift during dives although the tag sat still ([#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647)). We ran the published commands again with the posture put right on 14 tags: these ten, 133b, and 090b, 090c and 115a, whose nose is off by 20° or more. Of 496 programs that we could test, **449 (91%) print another output**. In a typical one 45% of the printed numbers move by more than 1% and 25% by more than 5%. The one strong lead that rests on these angles, the [even step](../../theories/current/scan-step.md) of T-1894, holds in both of its plans. The programs that we found only later change no verdict.

This checks our records. It says nothing new about whales.

## The verdicts that change

| Study | What its rule asks | As published | Posture put right | Verdict |
| --- | --- | ---: | ---: | --- |
| [April training](../../theories/failed/april-training.md) T-588, @TeaOwl | average saving above 0 after leaving out any one later date | −0.377 | +1.048 | failed → **passes** |
| [Stroke replay](../../theories/failed/stroke-replay.md) [#1800](https://github.com/DenisSergeevitch/whales2human/pull/1800), @ormeilu | both signals weaken in more than half of the stable late crossings, at least five of them | 4 of 8 | 3 of 5 | failed by one case → **the majority rule passes** |
| [Stroke pause](../../theories/current/stroke-pause.md) T-426, @Takexito | mean gain from the coda above 0, else it fails | +.0000687 | −.0002027 | inconclusive → **fails** |
| [Motion context](../../theories/current/motion-context.md) T-921, @weals-theater | the first gap beats the whale's own history on the alternate tags too | +.00027 | −.00240 | first gap "open" → **retired** |
| [Which pause](../../theories/current/motion-transfer-test.md) T-936, @weals-theater | the same against every control: history; that of T-921 | +.00147; +.00027 | −.00039; −.00240 | first gap "open" → **retired** |
| [Expected turn](../../theories/current/expected-turn.md) T-642, @ormeilu | any saving on the three later dates | +0.119% | −0.057% | passed → **fails the later check** |

- **T-588.** The other parts of its rule hold too: a gain on 3 of 3 later dates (2 before, 2 asked), and +1.110 over the mean of the reassigned labels (+1.197 before, 1.0 asked). The date that spoiled the average, 1 April 2015, goes from −1.015 to +1.334. Its tag 091a is one of the ten that drift. With labels made by hand the forecast still loses, −3.76.
- **#1800.** It passes by the least its plan allows, five stable cases. One of the five was already overdue when the coda ended, line 741, as the page says of the same case among its eight. Without it 3 of 4 are left, too few for a verdict. The comparison with matched moments stays unsupported.
- **T-426.** Late strokes follow 12 of 97 codas instead of 15 of 95. The gain is above 0 on none of six dates instead of three. The first two verdicts and this one read nothing but the pitch.
- **T-921 and T-936.** The posture enters as part of the whale's own history. With the pitch alone put right the two gains over history are −.00322 and −.00162, with the heading alone −.00154 and +.00011. So neither verdict hangs on the heading, whose repair has weaker support. The published roll beside the new nose gives −.00368, a loss as well. The [compass audit](../compass-audit/README.md) found both small too. With its better repair they stay above zero, with the other they do not.
- **T-642** measures how far the body turns between two moments. That depends on how the tag itself turned, so it does not matter which roll the repair picks. With the published roll the saving is −0.080%. The page already traced the saving to gaps in the record of calls. One of its earlier tags, 114b with 17 of 780 cases, keeps the wrong sign of its compass.

## Two kinds of run, and where they disagree

A program that reads roll, `Aw` or `Mw` beside the pitch or the heading ran twice. The **whole** run turns all five together, and it decides. The **mixed** run puts the new pitch and heading beside the published roll. Three such angles describe no body, and a turn worked out from them comes out wrong. But we made that rule only after T-429 had changed its verdict in the mixed run. So here is every number that the two runs put on different sides of its limit:

| Study | Its rule asks | As published | Mixed | Whole | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| [Stillness](../../theories/current/stillness.md) T-429, @lazarevtill, first prediction | p at most .025, also without the largest date, and .05 with linked dates as one | .0040, .0088, .0095 | .0214, .0420, .0627 | .0040, .0088, .0095 | held → **inconclusive in the mixed run only** |
| The same, third prediction | the same | .0037, .0072, .0329 | .0372, .0737, .0810 | .0037, .0072, .0329 | held → **retired in the mixed run only** |
| [Lull timing](../../theories/failed/lull-timing.md) T-931, @Waland2 | at least .002 saved on the later dates too, else it is retired | +.0022 | −.0120 | +.0027 | inconclusive → **retired in the mixed run only** |
| [Weighted dates](../../theories/current/date-weights.md) T-2251, ours | p above .05: not supported | .0215 | .0550 | .0120 | inconclusive → **not supported in the mixed run only** |
| [Turn path](../../theories/current/turn-path.md#does-the-april-clock-matter) T-429, @weals-theater | a gain above 0 under the second clock of 091a | −.0000053 | −.0025 | +.0000031 | by the letter, and in the whole run only |
| [Coda clock](../../theories/current/coda-clock.md) [#488](https://github.com/DenisSergeevitch/whales2human/pull/488), @weals-theater | nothing: the best gain found after the score | −.0037 | +.0120 | −.0033 | none hangs on it |

T-921, T-936 and T-642 change in both runs. The second program of T-429 agrees with the first, .0076, .0404 and .0076. The average of T-931 over all start points falls below .002 on the earlier dates in the mixed run only, +.0022, +.0017 and +.0022, and loses on the later ones in all three. The page of T-429 already calls that prediction inconclusive on files with the compass repaired, where p is .016, and .030 without the largest date. [decisions.csv](decisions.csv) has both runs for every deciding number that was read beside the roll. Programs that read roll, `Aw` or `Mw` and neither pitch nor heading get nothing new in the mixed run. We ran 45 such commands that way too, and each printed what it had printed before.

## By the letter only

Five more numbers cross the limit of their own rule, by next to nothing, in a side question or in one condition of several.

- [Later motion](../../theories/failed/later-motion.md) T-276, @TeaOwl, retires its transfer for a saving of zero or less. The saving goes from −.0099 to +.0000026.
- The [clock check](../../theories/failed/listener-clock.md) [#169](https://github.com/DenisSergeevitch/whales2human/pull/169) (F05), @Waland2, goes from −.00002 to +.00029 in one release and stays below zero in the other. Still none of nine fast openings comes before a deeper move.
- [Turn path](../../theories/current/turn-path.md#does-the-april-clock-matter) T-429, @weals-theater, asks for a gain above zero under both possible clocks of 091a. Under the second one it goes from −.0000053 to +.0000031.
- [Weighted dates](../../theories/current/date-weights.md) T-2251 is ours. Its hint that vertical speed follows a coda would now pass its rule, p .0125 → .0030 where .01 is asked. Without the mean and drift of each exchange 0.1% is left, as before. The main question stays inconclusive, p .0215 → .0120.
- Check C6 of the [thirty](../../theories/failed/thirty-checks.md) in T-429, @lazarevtill, a slower descent after a heard coda, goes from p .0275 to .0008. Its first condition, .0017 for thirty tests, would now hold. The others still fail: .0518 with one date left out where .05 is asked, 4 of 11 dates that point the stated way where 6 are needed, and the slowing had begun before the coda. The page also shows that this p comes from how its null was built.

## Same verdict, but a sentence no longer holds

| Study | On the page | Posture put right |
| --- | --- | --- |
| [Spectral glide](../../theories/failed/spectral-glide.md) T-644 | It "raised average error slightly", "Repeating the other whale's last turn beat both models", "All four criteria failed" | The error falls by 0.195%, 2% asked. Both models beat repeating, .516 and .515 against .555. Three criteria fail |
| [Rare turn](../../theories/failed/rare-turn.md) T-369 | "No row passes all four criteria" | Two rows of the table made after the score do, with 95.0% and 96.0% of placebo runs, 95 asked. The planned row does not |
| [Minimal vowels](../../theories/current/minimal-vowels.md) [#1312](https://github.com/DenisSergeevitch/whales2human/pull/1312) | "Two disjoint pairs, both from Fork in one recording" | A third one on 31 March 2015, rows 2001 and 2016, 14.4° apart in pitch where 15 are allowed. The planned screen still fails |
| [Search return](../../theories/failed/search-return.md) T-496 | "All four fits predicted *less* turning", and the histories "cut prediction error by 0.018%" | Two of the four do, and the error grows by 0.029%. 0.5% less was asked |
| [Course again](../../theories/current/course-again.md) T-2421 | "Only 100a/b is free of it: +.25, p = .042" | +.18, p = .074. The planned score goes from +.19 (p .007) to +.17 (p .014), half an hour from +.45 (.004) to +.44 (.018) |
| [Vertical travel](../../theories/failed/coda-1431.md) T-1431 | "B's own history won on every date" | Not on 19 March 2015, .568 against .547 |
| [Coda 1482](../../theories/failed/coda-1482.md) T-1482 | The update "lost to shared history twice" | Once. Its mean gain goes from −.00475 to +.00170, .002 asked |
| [Tilt and pressure](../../theories/failed/tilt-side.md) T-940 | "A 1.11% improvement" on the first tags | A loss of 0.62% |
| [Surface opening](../../theories/current/surface-opening.md) [#1590](https://github.com/DenisSergeevitch/whales2human/pull/1590) | Later gain "positive but tiny", +.0020 | −.0039. The rule abstains in both |
| [Earlier state](../../theories/failed/earlier-state.md) [#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810) | "Movement added .000366" | It takes away .0025 |
| [Turn path](../../theories/current/turn-path.md#can-ordinary-motion-predict-the-slowdown) T-429 | "The 10% cut did not improve the calibrated forecast" | It does by .0001 of .169, and still fails |
| [Off-beat](../../theories/failed/offbeat.md) T-186 | Saved .40 and 8.52 ms, 10 asked in each | .61 and 10.29 |
| [Righting](../../theories/failed/righting.md) T-666 | "That 13.26% reduction depended on the model" | None is left, −0.21%. It forecasts the roll itself, so this is open |
| [Motion links](../../theories/failed/motion-links.md) T-966 | "The training median beat all 16 forecasts" | 15 of 16. The other one is about roll, so this is open |
| [Slowing](../../theories/failed/buzz-braking.md) T-300 | In April "pitch sign agreed with travel" in 100 of 136 blocks. "Nine April blanks" had opposite pitch | 108 of 136, and five blanks. The new pitch of 115a follows its depth better |
| [Vertical persistence](../../theories/failed/vertical-persistence.md), [#2034](https://github.com/DenisSergeevitch/whales2human/pull/2034) | "0/17 on each side" | 0 of 19 with a recent coda, 1 of 19 without |

Some small gains turn round far from their limits. The [turn reversal](../../theories/failed/turn-reversal.md) of T-103 goes from +0.76% to −0.43% where 2% are asked, the [hydrocue](../../theories/failed/hydrocue.md) of T-756 from +0.61% to −0.78% and on later dates from +0.14% to −1.27%, also of 2%, and the [five-second pulse](../../theories/failed/pulse-turn-5s.md) from −0.04% to +0.30% of 5%. The extra turn after an [unanswered call](../../theories/failed/unanswered-turn.md), #1943, goes from +2.1° to −1.3°, and both intervals hold zero. All four had failed and still do.

## How close the others are

[decisions.csv](decisions.csv) gives 341 deciding numbers of 245 studies, before and after, with the limit where the study has one and the room left to it on both sides. We picked them by hand from the rule of each study, with both outputs in front of us. Of the 304 with a limit, 13 cross it, and all of them stand above. These come closer by more than half without crossing:

| Study | Number | Limit | As published | Posture put right |
| --- | --- | ---: | ---: | ---: |
| [Previous cue](../../theories/current/previous-cue.md) T-835 | specific part of the call just heard, turning and activity: tail, turning | at most 0.05 | 0.414 | 0.196 |
| [Fifth rank](../../theories/failed/fifth-rank.md) T-1044 | error saved, earlier and later dates: earlier dates | at least 2 | 1.15 | 1.73 |
| [Heading audit](../../theories/failed/heading-audit.md) T-662 | switched forecasts that began steeply: share | at least 0.5 | 0.2105 | 0.3939 |
| [Intervening](../../theories/failed/intervening.md) T-800 | error saved, earlier and later dates: earlier dates | at least 2 | −3.31 | 0.57 |
| [Azores beat](../../theories/current/azores-beat.md) T-1904 | pitch excess over the controls, lowest after a deletion: excess | at least 0.05 | 0.1403 | 0.0884 |
| [Azores beat](../../theories/current/azores-beat.md) T-1904 | pitch excess over the controls, lowest after a deletion: lowest after a deletion | at least 0 | 0.0953 | 0.037 |
| [Roll to look](../../theories/current/roll-to-look.md) T-1993 | turning up and down on a side against upright, p | at most 0.025 | 0.014 | 0.021 |
| [Quorum descent](../../theories/current/quorum-descent.md) T-1416 | log loss saved on the shallow cohort | at least 0.01 | −0.01106 | 0.00092 |
| [Coda 1482](../../theories/failed/coda-1482.md) T-1482 | gain over the forecast from both whales' histories | at least 0.002 | −0.00475 | 0.001703 |
| [Turn reversal placebo](../../theories/failed/turn-reversal-placebo.md) T-103 | reversals before the call | at least 10 | 16 | 12 |
| [Belly up](../../theories/failed/belly-up.md) T-1908 | right side up against left side up, two-sided p | at most 0.025 | 0.4326 | 0.0629 |
| [Date weights](../../theories/current/date-weights.md) T-2251 | by kind of coda, dates weighted, all 14 tags: largest of five measures, p | at most 0.01 | 0.0215 | 0.012 |
| [Thirty checks](../../theories/failed/thirty-checks.md) T-429 | C6, largest p with one date left out | at most 0.05 | 0.0957 | 0.0518 |
| [Swim rhythm](../../theories/failed/swim-rhythm.md) T-1335 | own calls in time with the stroke, first of two predictions, p | at most 0.05 | 0.015 | 0.035 |
| [Swim rhythm](../../theories/failed/swim-rhythm.md) T-1335 | the second, with the phase from before the call, p | at most 0.05 | 0.2627 | 0.1039 |

With so many limits, a small push will send some numbers across. So a number that crossed says that the result was weak, not that the new side is the right one.

## What this cannot clear

- **The heading of 106b and 114b.** A new pitch and heading leave theirs as published, with the drift. With the whole posture the heading turns too. The [wrong sign](../../discoveries/compass-repair.md) of T-1613 stays in both. 39 pages with a tested command use it, marked `old_heading` in [commands.csv](commands.csv): compass-repair, listener-days, caller-own-turn, course-again, deaf-surface, expected-turn, fourth-turn, frame-qc, head-hold, heard-call, last-ascent, late-click, left-roll, silence-course, stillness, tagged-course, coda-roll, cumulative-turn, dialect-turn, fifth-rank, heading-audit, hydrocue, incoming-rotation, intervening, lull-timing, matched-turn, prefix-overlap, pulse-turn-5s, rare-turn, recipient-turn, reversal, same-call, start-before-turn, three-click-pitch, turn-excess, turn-reversal-placebo, turn-reversal, turn-timing, which-ear. Most of them have values with the compass repaired in the [compass audit](../compass-audit/README.md). Nobody has repaired both faults together.
- **What rests on the roll itself**, such as which side a whale lies on. The roll of the repair failed its checks in #2647. [Left roll](../../theories/current/left-roll.md) T-1838, [belly up](../../theories/failed/belly-up.md) T-1908 and [roll to look](../../theories/current/roll-to-look.md) T-1993 keep their numbers here, and that is no proof.
- **115b**, where no repair works.
- **What we could not run**, below.

## What was run

All at `main` commit `bf37bffd4`. The [plan](plan.md) has the rules and every later change with its time. The list came from [choose.py](choose.py) and grew seven times, because programs reach the sensor files, and pages name their commands, in more ways than our first rule knew.

| List | Programs with a command | Commands |
| --- | ---: | ---: |
| First: names S06 and reads `pitch` or `head`, or imports such a program | 502 | 730 |
| Second: gets such a program by its path | 210 | 285 |
| Third: reads a table that already holds the angles | 37 | 40 |
| Fourth: reads only `roll`, `Aw` or `Mw` | 61 | 79 |
| Fifth: puts the path of such a program together from pieces | 9 | 12 |
| Sixth: the same with folder and file name kept apart | 17 | 30 |
| Seventh: a program of these lists that a page starts in a loop | 59 | 142 |
| Eighth: one that a page starts with `-m` or by a variable, or names in its text | 35 | 47 |
| Together | 879 | 1365 |

| Result | Lists 1–2 | Lists 3–5 | Lists 6–8 | Commands | Programs |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Tested, another output** | 495 | 79 | 37 | 611 | 449 |
| **Tested, same output** | 26 | 18 | 13 | 57 | 47 |
| Ran, its numbers are not on the page | 20 | 12 | 12 | 44 | 34 |
| Stops on its own check | 11 | 2 | 4 | 17 | 14 |
| Stops with an error | 42 | 0 | 3 | 45 | 32 |
| Input missing here | 193 | 13 | 14 | 220 | 154 |
| Reads no angle of the 14 tags | 190 | 1 | 43 | 234 | 138 |
| Random | 3 | 0 | 0 | 3 | 3 |
| Not run | 6 | 1 | 74 | 81 | 4 |
| Together | 986 | 126 | 200 | 1312 | 875 |

53 more commands are listed twice. A program stands in the first row that fits one of its commands. 65 chosen programs have no published command and are not run. [chosen.csv](chosen.csv) names them. Two more short programs stand inside a page and in no file, in `experiments/README.md` from line 38847 and in `experiments/stay-witness.md` from line 314. We did not run them.

**Lists 3 to 8 are a look after the fact.** The plan had each of the first two before its runs. Lists 3 to 5 were first pushed at 17:09 and 17:28 UTC, when we had read most results of the first two, and most commands of the third had run before its exact rule stood. Lists 6 to 8 came after we had read all the others. The eighth began with the [review](https://github.com/DenisSergeevitch/whales2human/pull/2669#pullrequestreview-6499776054), which found that we had skipped every command started with `python -m`. All six verdicts that change come from lists 1 and 2, where 279 of the 341 deciding numbers stand. The other 62 change none.

- **Tested** means that both runs finish and the raw one gives the numbers on the page. A program compared them first, and where it found too few we compared by hand. The column `numbers` says how. `moved_1pct` and `moved_5pct` give the share of printed numbers that move by more than 1% and 5%, for the 461 commands of the other lists than the third whose two outputs have the same count of numbers. Two runs that stop with the same error do not count, as the review of the plan asked.
- **375 of the 668 tested commands got the whole posture**: pitch, roll, heading, `Aw` and `Mw` from one turn of the tag. They read roll, `Aw` or `Mw` beside the angles, and a new nose with the old roll describes no body. The others got a new pitch and heading.
- **44 commands ran again** after the repair of 133b was corrected. They are marked `again`.
- **14 programs stop on a check of their own** with the new angles: `acoustic-compass/diagnostics`, `depth_shrink`, `hydrotime`, `listener_dive_check`, `mark-quality/replay_noise`, `minimal_vowel_check`, `pace-before-tilt/audit`, `replay_settling`, `stay_witness`, `turn-pause-resolution/check`, `turn-reversal-placebo/check`, `turn_screen_check`, `vowel-pairs/run`, `tools/test_s06`. Where only a comparison with published numbers stood in the way, the command ran once more without it, marked `-O` or `-S`. For the rest the result is open.

**Seven tables of this repository hold the old angles**, so a program that reads them gets the drift back whatever files it is given: `retag_context.csv` and `dialogue_motion.csv` in `galapagos-ocean/extensions/dominica/`, `quorum-descent-rows.tsv`, `ascent-061-minutes.csv`, `ascent-061c-motion.csv`, `who-bends-first/departures-061.csv` and `search-effort/motion.csv.gz`. [tables.py](tables.py) makes all seven again byte for byte, then with the posture put right. We did not change them in place.

**Our guess** was that more than half of the tested programs give another output and that at most four studies change their verdict. The first holds. The second is wrong: six do.

## Limits

- The repaired posture is a repair, not a second measurement. #2647 supports its nose well where the pressure sensor can check it and its heading weakly.
- **The new posture jumps where a repaired stay begins or ends**, because the published values remain between the stays. That is 45 places on the 14 tags, with a turn of 26 degrees in the middle case and 83 at most. A program that measures a change across such a place sees a turn that no whale made. We noticed this after the third review and ran the six changed verdicts again without the windows that cross a jump. All six stand: T-588 prints the same, #1800 keeps 3 of 5, T-426 keeps −.00020, T-921 gives −.0029, T-936 −.0008 and −.0029, T-642 −0.22%. We did not repeat the other programs this way.
- The same output does not show that a study is right. Other faults of S06 ([depth](../fault-audit/README.md), [hours off the whale](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/off-whale-audit/README.md), [compass](../compass-audit/README.md)) are left in on purpose, so that a change here has one cause.
- Studies merged after `bf37bffd4` are not covered.

**Next step.** New work on the pitch or heading of S06 can take them from `put_right` of [frame.py](../nose-axis/frame.py). [turned.py](turned.py) runs any program that way without a change to it. How to repeat: [Posture audit](../README.md#posture-audit).
