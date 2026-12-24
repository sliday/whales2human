# T-2118 · Which published results change with the three compass records repaired?

@sergey-nechaev with Claude Code (Opus 5.6) · 23 and 24 December 2026 · [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118) · [Plan](plan.md), pushed in [`47e980ed5`](https://github.com/sergey-nechaev/whales2human/commit/47e980ed5) before any run

**No further verdict changes for certain. Five depend on which sensor is wrong.** If it is the magnetometer, three change: T-921, T-936 and T-1428. If it is the accelerometer, two do: T-945 is open instead of retired, and T-1614 passes its own test, though it cannot claim that pass. [Tagged companions](#which-sensor-the-companions-say-the-accelerometer) point to the accelerometer.

Three tags of April 2014 have [a wrong sign on one sensor axis](../../discoveries/compass-repair.md), found and repaired by @abarsegov. 14 programs were run again there, and one verdict changed. Here are the other published commands that read these sensors: 231 programs could be tested, and **135 of them (58%) give another output**. For each of these, [decisions.csv](decisions.csv) has the deciding values and the study's limit, as published and after each repair.

This checks our records. It says nothing new about whales.

## Five verdicts hang on the sensor

The repair works in two ways. Either the magnetometer has the wrong sign, or the accelerometer has it and the whale must be mirrored. [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) could not decide between them.

| Study and its own rule | As published | Magnetometer wrong | Accelerometer wrong |
| --- | --- | --- | --- |
| [First gap on other tags](../../theories/current/motion-context.md), T-921. Retire if the cue loses to any control. The closest one is the whale's own history | error 0.28% lower than with history, open | **1.85% higher, retire** | 0.24% lower, open |
| [Does it matter which pause came first?](../../theories/current/motion-transfer-test.md), T-936. Retire if the first gap loses to history, the second or third gap, or their mean | wins all four, open | **loses to three of four, retire** | wins all four, open |
| [Who bends first?](../../theories/current/who-bends-first.md), T-1428, second score. "They line up first" if p ≤ .05 | p .13, not shown | **p .037, shown** | p .087, not shown |
| [Does knowing the first gap help on other wearers?](../../theories/failed/wearer-transfer.md) T-945. Retire if the first gap loses to any control. The closest one is the average of the three gaps | error 0.25% higher than with the average, retired | 2.9% higher, retired | **0.47% lower, open** |
| [Do whales tagged on one day share a course?](../../theories/current/tagged-course.md), T-1614. Held if the score is above 95% of re-paired strangers | +.185 of +.278 needed, inconclusive | +.250 of +.293, inconclusive | **+.485 of +.309, held** ⚠️ |

⚠️ **T-1614 cannot claim this pass.** We blame the accelerometer because then the three tags share a course with their companions. That shared course is what T-1614 tests, so the pass is built in. Its second score, a forecast from the companion's course, passes the same way (+.134 of +.087 needed) and falls under the same warning. The page of T-1614 already shows both repairs and calls the answer open.

**T-945 is open again, not confirmed.** The gain is tiny. It comes from 46 windows on six dates, three of them won, and it turns negative when one date is left out. To advance, the plan asks for at least 1% over every control.

T-921, T-936 and T-945 forecast acceleration. Heading is only part of the history that the cue must beat, and two of the six test dates come from the faulty tags. In all three, the gain is a fraction of the spread between dates.

For T-1428 the value is from the corrected scorer. The planned scorer gives .29, .11 and .21, so none passes there. The same page says that the last minute stood out in seven stays that ended apart, p .002. That becomes .024 or **.44**. The main result, a median of 4.3 s between the bends, does not use the compass.

**One claim had been withdrawn already.** The second test of [T-1838](../../theories/current/left-roll.md), a side of its own for each whale, has p .001 as published and .087 with the accelerometer wrong, where .025 is allowed. The authors found this themselves and withdrew it. Their main result, rolls by the left side, stays (62% or 63%, p .0001).

**A recount by another hand.** [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2118#pullrequestreview-6486185013) worked from the text alone, without our programs. The second score of T-1428 comes out at p .12 as published, .035 with the magnetometer wrong and .081 with the accelerometer wrong, on the same sides of .05 as above. Three settings are not in the plan of that study and had to be chosen. The four outcomes of T-921 do not move under either repair, so its gain changes through the history alone. T-936 was not recounted.

We do not edit these pages. Their owners are told.

## Which sensor? The companions say the accelerometer

Added on 24 December, after the audit. The idea, the first program and its result are by @ponikarovskii, [in this PR](https://github.com/DenisSergeevitch/whales2human/pull/2118#issuecomment-8004345442). Whales tagged on one day swim the same way more often than strangers do ([T-1614](../../theories/current/tagged-course.md)). The two repairs are mirror images of each other, so only the right one should keep this.

Score below 100 m: +1 the same way, 0 no relation, −1 opposite ways.

| Faulty tag and its companion | Minutes | Magnetometer wrong | Accelerometer wrong | Shared dives in which the accelerometer is ahead |
| --- | ---: | ---: | ---: | ---: |
| 106b with 106a | 112 | +0.25 | **+0.68** | 5 of 5 |
| 114b with 114a | 176 | −0.06 | **+0.54** | 9 of 10 |
| 119b with 119a | 329 | −0.31 | **+0.63** | 10 of 11 |

After the accelerometer repair the companion scores above 98 to 100% of strangers from other dates, after the other repair above 19 to 67% ([output](../compass-repair/companions.txt)). On the six pairs of sound tags, mirroring one whale on purpose never helps. Four of them lose about 0.5 to 0.7, two little or nothing.

I ran that program again with the same output and then tried to break the result [with other code](companions_check.py) ([output](companions-check.txt)):

- **No single dive carries it.** Leave out any one, and the accelerometer still leads by 0.36 or more.
- **The moment matters.** Shift one of the two records by 20 minutes or more, and at most 3% of the shifts score as high.
- **The clocks of 106 and 114 are rough**, since these pairs share no call and only the attachment times are known. With either clock wrong by up to an hour the accelerometer still leads. With two hours it no longer does for 106b.
- **The depth limit hardly matters**, from 20 to 400 m.

**What speaks against it**

- It is exploratory. The table of T-1614 was known before the test was made.
- At the surface it is weaker, and 114b leans the other way (+0.61 against +0.73). So does 119b between 6 and 100 m, in 24 minutes.
- The way 119b sits on the whale points to the magnetometer (#1613). With the accelerometer wrong this tag was put on back to front.

**What it means for the five**

- **T-921, T-936 and T-945** hang on 106b and 114b only. There the companions and the way the tags sit agree on the accelerometer. So T-921 and T-936 stay open, and T-945 should be open too.
- **The second score of T-1428** hangs on 119b only, where the two clues disagree. It stays "not shown" if the companion is right.
- **T-1614** stays inconclusive, for its pass is built in. It needs new dates with two tags, or a clue to the sensor that does not use a shared course.

## Same verdict, but a number to know

| Study | As published | Repaired, magnetometer / accelerometer |
| --- | --- | --- |
| [Heard call](../../theories/current/heard-call.md) T-429, after minus before the call, whole dates | p .038 | .055 / .055. The page had already withdrawn this claim |
| [Turn reversal](../../theories/failed/turn-reversal.md), development dates. Needs +2% | +0.76% | −5.7% / −5.7% |
| [Caller's own turn](../../theories/current/caller-own-turn.md), later dates. Inconclusive from .05 to .20 | +2.83, p .126 | +1.79, p .137 / the same |
| Caller's own turn, gain of its cue on the development dates | +0.13 | −0.56 / −0.56. The plan keeps the cue even then, and asks to report it |
| [Unanswered turn](../../theories/failed/unanswered-turn.md), extra turn after an unanswered call | +2.1° | +0.6° / +0.6°, still fails |
| [Does the higher-frequency recording switch sides?](../../theories/current/paired-turns.md) T-293, exploratory. Switches after turns of 30° or more, and of 10° or less | 12 of 31, 11 of 26 | 18 of 31, 2 of 12 / 22 of 40, 7 of 18. "No observed excess with larger turns" does not hold here |
| [Does B turn back towards A's heading?](../../theories/failed/coda-1235.md) T-1235. Needs +.002 and a win on every date | −.0018 | +.0068 / +.0037, enough. Still retired, for it wins on none or one of three dates |
| [Vertical travel over the next 30° of turning](../../theories/failed/coda-1431.md) T-1431. The same rule | +.00199, just short | +.0032 / +.0038, enough. Still retired, for B's own history wins on every date |
| [Where does a manoeuvre lead?](../../theories/failed/coda-1189.md) T-1189. Needs 5 overshoots after a gap | 5 | 1 / 1, still inconclusive |
| [Exchanges missing at the surface](../../theories/current/deaf-surface.md) T-1487, turning before a call by its second program, not used for the verdict. Limit p .017 | p .008 | .036 / .036 |
| [Search clicks on two tags](../../theories/current/shared-search.md) T-610 | the forecast from the caller loses to "no turn" in all 1,024 assignments | the same / the same |

**All deciding values.** [decisions.csv](decisions.csv) holds 215 values of 75 studies: what was measured, the limit, the three values, the published verdict and what a repair does to it. "No further verdict changes" is said of these studies only. A checker that only confirms its scorer has a row with the number of cases on which the two disagree, which is 0. Where the last column says "same" and gives a reason, one value crosses its limit but the study's whole rule still gives the same answer.

**A trap for the next rerun.** Some programs repair a tag themselves. Repaired once more, they are wrong again. I ran two of them with their own repair taken out:

- [behaviour-labels](../behaviour-labels/README.md) turns the magnetometer strokes of 114b. Its two methods then agree at .89 for `drift_rest` (published .97) and .95 for `level_at_surface` (published .88).
- [scan-step](../../theories/current/scan-step.md), T-1894, turns the magnetometer of all three for its second plan. With either sensor to blame the slope is −.55, p .007 (published −.57, p .003), so it still holds by its rule.

## What was run

| Commands | First list | Added on 24 December |
| --- | ---: | ---: |
| All | 264, of 176 programs | 300, of 230 programs |
| **Tested** | **171**, of 115 programs | **136**, of 118 programs |
| – same output | 42 | 74 |
| – output differs | 129, of 82 programs | 62, of 55 programs |
| No array of the three tags that a repair changes | 67 | 105 |
| Input missing or error | 15 | 57 |
| Repair the files themselves | 8 | – |
| Stop at a built-in check of published numbers | 2 | 2 |
| Longer than ten minutes | 1 | – |

Together 307 commands of 231 programs were tested, and 191 commands of 135 programs differ. 17 of these programs change only if the accelerometer is wrong. [commands.csv](commands.csv) has the result of each command.

**Check of the method.** [replays.csv](../compass-repair/replays.csv) has 14 programs that are also here. All their published numbers come out, on the original files and on both repairs.

**Guesses.** More than half of the programs would differ: yes, 58%. At most two more verdicts would change: with the accelerometer wrong two do, or three with the withdrawn claim of T-1838, and with the magnetometer wrong three do. So the second guess holds at best in one of the two cases.

## Not as planned

- **Two verdicts were missing from the count.** Until 24 December this page said that with the accelerometer wrong no verdict changes. By the plan's own definition T-1614 changes. @DenisSergeevitch [found it](https://github.com/DenisSergeevitch/whales2human/pull/2118#pullrequestreview-6488431395). T-945 I found while I filled the table that they asked for.
- **Some programs had got the wrong input from me.** T-945 stood in the list as "input missing", because my runner had passed a folder where the program wants a table. Others had lacked a file from an earlier step, or a public table that I had not downloaded. With the right inputs 28 commands of the first list are tested that had stood as "not tested". Three that had stood as "same output" differ (0504, 0605, 0612).
- **My first list was too short.** It held the programs that read S06 depth and name a compass array. It missed programs that read the compass but no depth, that get their reader from another program or as an argument, whose command stands only in a table or a plan, or that read only roll or acceleration. The last kind changes if the accelerometer is wrong. I added them on 24 December, after the review and with all rules as before.
- The plan says that pitch, roll and acceleration stay as published. That is true for the magnetometer. If the accelerometer is wrong, `repair.py` also mirrors acceleration and roll. My first runs left roll as published. The check against `replays.csv` showed it, and I ran all 114 of those commands again. The values in `decisions.csv` are from one more run of all differing programs on 24 December.
- I compared the printed totals of each differing study with the rule on its page or in its plan. Most of these forecasts had failed by a wide margin. I did not read every line of every case table.

## Limits

- No new recordings. A verdict that stays is not a confirmation.
- Not covered: 72 commands whose inputs I lack, mostly sound and tables from papers, tables made earlier from a heading, programs without a published command, and `sw16_133b`, whose compass cannot be repaired.
- Depth faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927)) stay in all runs. [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) treats them.

## Repeat it

[`repaired.py`](repaired.py) runs any published program with the repaired compass and changes neither the program nor the files. `mag` and `acc` name the sensor to blame. `mixed` follows the way each tag sits: accelerometer for 106b and 114b, magnetometer for 119b. See the [commands](../README.md#compass-audit).
