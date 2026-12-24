# Plan · A companion has just come up, or just gone down. How much does that help to say what this whale does next?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

A sperm whale hunts for half an hour to an hour at depth, comes up for about eight minutes, and goes down again. So its next move can be guessed from its own clock. Its companions keep similar hours, and it can hear them: a whale that hunts clicks nearly all the time, and falls silent on its way up.

**At the moment a companion has just come up, or just gone down, will this whale do the same within the next ten minutes? How many wrong forecasts are avoided by knowing the companion's move, beyond the whale's own past?**

The project has many yes or no tests of such links. This one asks for a size with a range, also if it is small. "Surely too small to matter" is as good an answer as a gain.

## What is known

- **Closest: [T-1577](../../theories/current/next-move.md).** It forecast every ten seconds when a whale leaves the surface or turns up from depth. One cue of the companion (it went under in the last two minutes) was chosen on four whales of the Gulf of California and tried on six Dominica dates: +.020 bits per departure, p .09. It gave no range, no upper limit and no plain unit. For turning up it found nothing to carry over and tested nothing.
- [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) (open) sized four other moves of whales at depth: depth, course, pace, speed. Not this one.
- [T-1667](../../theories/current/listener-map.md): departures and turns after a companion's *sounds* could not be tested on six dates. [T-1229](../../theories/current/companion-stop.md) and #2477, #2501 (open): a hunt ends 1 to 3 minutes sooner after a companion's has ended, unsettled. [T-2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) (open, ours): joint returns in the Gulf, unclear. [T-1565](../../theories/failed/together-again.md), [T-1384](../../theories/current/left-before-click.md): companions often leave together. These are the same whales as most of ours.

**What separates this test:** every forecast is made for a date that it was not trained on, the result is a size with a range, three seas are pooled, and one of them is new here.

## Data

| Sea | Whales on record together | Source | Used here before |
| --- | --- | --- | --- |
| Gulf of California, 27 March to 9 April 2007 | 8, by satellite within 10 km of each other | Irvine et al. 2019, [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Depth each second, GPS | often |
| Dominica, seven dates of 2014 and 2015 | 15 tags | Jacobs et al., [S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0. Depth | often |
| **Bahamas, 28 April to 2 May 2012 and 3 to 5 June 2013** | **2 pairs, tagged on the same day** | Joyce et al. 2018, [Dryad](https://doi.org/10.5061/dryad.14v89), [Zenodo copy](https://zenodo.org/records/4989990), CC0. List of dives sent by satellite, with gaps | **no** |

Control: adult male Cuvier's beaked whales, tags 54, 55, 56 and 67, 68, that [Cioffi et al. 2021](https://doi.org/10.1111/mms.12799) found diving in step for days. [Data](https://github.com/williamcioffi/zc_sync), commit 82a410c, GPL-3 repository, link only.

SHA-256 of every file: [inputs.sha256](inputs.sha256).

**Not used.** 2 March 2015 and 12 May 2016 off Dominica: the archive would not hand out the second tag of these dates to a program. Tags `061a`, `090c`, `115a/b` have no common clock. Norwegian minute tables: distances between the whales are mostly unknown and sonar was played.

**Seen before this plan.** The published results above. The number of cases below, by date, with its split into the two kinds. On 29 April 2012 there are 23 cases of the first kind and none of the second. Nobody has looked at how often a whale followed. The two Bahamas pairs were chosen because they are the only sperm whales in that table on record at the same time.

## Rules

1. **Deep dive.** A stretch at 10 m or deeper that passes 200 m. A whale is **down** from the first moment below 10 m to the return above 10 m, else **not down**. That includes short shallow dips. Bahamas: dives of the list with a depth of at least 200 m. Gulf: the commonest reading above 6 m counts as the surface. Whole minutes.
2. **Record.** Dominica: only seconds on the whale ([deployments.csv](../behaviour-labels/deployments.csv)), clocks of T-1229 and [T-2023](../../theories/current/dive-order.md), `078c` to second 16346, `091a` with its skip of 11.23 s. Gaps up to 10 minutes hold the last depth, longer ones are unknown. The time before the first change of state in a record (and after a gap in a list) is unknown.
3. **Companion.** Any other tagged whale of the same encounter. In the Gulf within 10 km at that minute, positions drawn straight between GPS fixes of at least 5 satellites, unknown if the fixes are more than 4 hours apart. Dominica and Bahamas tags of a date count as near without a check. The few good satellite positions put the Bahamas pairs 0.1 to 7 km apart.
4. **Case.** A companion changed state, and at the first whole minute after that this whale is still in the state the companion has left. Companion came up, this whale is down. Companion went down, this whale is not. A whale that went at the same moment is no case, since there is nothing left to forecast.
5. **Outcome.** It changes within the next 10 minutes: yes or no.
6. **Own forecast.** Logistic regression, one for whales that are down and one for the others, trained on every minute of the *other dates*. Down: time since it left over its usual dive time, with bends at .5, .7, .85, 1 and 1.2, its last dive over its usual, and where depth is known depth, rising (over .5 m/s in the last minute), sinking, rising times depth. Not down: the same with its usual rest and bends at .5, 1, 1.5, 2.5 and 4, its last rest and dive, below 10 m, sinking. "Usual" is the mean of its complete dives so far, with the mean of all whales counted twice. Rests over 30 minutes count as 30, dives over 120 as 120. Ridge 3 on standardised columns.
7. **Told forecast.** The own forecast plus one number on the log odds after "came up" and one after "went down", learned on the other dates (ridge 2).
8. **Dates.** UTC days in the Gulf and the Bahamas, whole deployments off Dominica. Each is left out in turn.
9. **Gain.** The part of the squared error of the own forecast that goes when it is told, in per cent, minus the same for **moved companions**: each companion's record moved by 30 to 120 minutes to either side, 999 times, own number learned anew. This keeps the day, its busy and quiet hours and the companion's habits, and breaks only the moment. A forecast is *wrong* if it gave the outcome less than half.
10. **Range.** 95%, whole dates drawn again 10,000 times. p: how often a moved companion does at least as well. Seed 20261224.

## Decision

| Verdict | When |
| --- | --- |
| **HELPS** | p ≤ .025, the whole range above zero, gain 5% or more |
| **HELPS, BUT LITTLE** | p ≤ .025, the whole range above zero and below 5% |
| **TOO SMALL TO MATTER** | the whole range below 5%, and not the line above |
| **UNDECIDED** | anything else |

**Why 5%.** In made-up seas where a whale answers every second move of its companion, the gain is about 5%, and about two wrong forecasts in a hundred are avoided. Less than that no observer would notice.

## Two explanations and what they predict

| | Gain | Same test with time turned round |
| --- | --- | --- |
| **It follows the companion** | yes | **much smaller** |
| **They are in step** (left together, or the same food) | yes | **a third of it or more** |
| Each keeps its own clock, or the group shares busy hours | none | none |

Turning time round asks if a companion's *later* move tells what this whale did ten minutes *before*. In 25 made-up seas ([output](mirror.txt)) of whales that answer half of the moves, the backward gain was 0 to 16% of the forward one. In 25 seas of whales always in step it was 30 to 52%. So if help is seen, we call the order *like following* when the backward gain is a fifth of the forward one or less, and *like being in step* when it is more. In seas that are in step in half of the dives the share is all over the place (below 0 to 79%), so with a small gain this row decides nothing.

## Counts

[617 hours of whales with a companion on record, 24 dates with cases, 27 whales, **840 cases after a companion came up and 343 after one went down**](counts.txt). 11 dates and 1,037 cases are from the Gulf, 7 dates and 73 cases from Dominica, 6 dates and 73 cases from the Bahamas. So the answer is mostly about the Gulf. There were two groups there, one in March and one in April.

## Would the test notice?

Made-up whales on the real dates, with the real coverage and distances. Each deals its own real cycles (a dive and the rest after it) anew. 200 rounds each, 99 moved copies ([output](simulation.txt)).

| Made-up sea | Help seen (p and range) | HELPS | LITTLE | TOO SMALL | UNDECIDED | Mean gain | Wrong fewer in 100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No link, cycles dealt | 1.5% | 0% | 2% | 98% | 0% | +0.1% | 0.0 |
| No link, order kept | 0% | 0% | 0% | 100% | 0% | 0.0% | 0.0 |
| No link, shared rests | **4.5%** | 0% | 2% | 86% | 11% | +1.1% | −0.2 |
| No link, shared long dives | 1.5% | 0% | 2% | 98% | 0% | +0.2% | 0.0 |
| Answers 1 move in 4 | **73%** | 0% | 59% | 24% | 16% | +2.2% | 0.8 |
| Answers 1 move in 3 | **91%** | 5% | 38% | 6% | 51% | +3.2% | 1.2 |
| Answers 1 move in 2 | **99%** | 44% | 5% | 0% | 51% | +4.8% | 2.2 |
| In step in 1 dive of 2 | 36% | 1% | 13% | 51% | 35% | +2.2% | 0.6 |
| In step always | **100%** | 100% | 0% | 0% | 0% | +23% | 6.2 |

*Answers:* a companion comes up and a whale that has done 30% of its usual dive turns up, or a companion goes down and a whale that has rested 3 minutes goes too, 1 to 5 minutes later. *In step:* a whale that goes down within 10 minutes of a companion comes up with it.

Three of the seas without a link are traps. "Order kept": every whale keeps its real order of dives and only begins at another one. "Shared rests": all rest for 30 to 60 minutes at common hours. "Shared long dives": long and short dives come at the same hours for all.

**Real whales known to be in step** ([output](beaked.txt), run before this plan was final): 368 cases on 28 days, gain **+59%** (43 to 77), 43 wrong forecasts fewer in a hundred. So the rule sees a strong link where one was published.

**Tried on made-up whales and dropped before any real score:** (a) a forecast of the state ten minutes ahead. A rest is shorter than ten minutes, so a whale that answers is often back in the old state. (b) The gain over all minutes. Companions move rarely, so even whales that always answer gained 1 to 2%, and the beaked whales showed nothing.

## Planned rows, all reported, no vote

Each kind of move alone. Moved by 10 to 30 minutes. Gulf: companion of another day at the same hour. Told three minutes later. Within 5 km. One more number for how sure the own forecast was. Each sea alone, and each left out. Trained on other encounters only. Without the first three hours of each record. Every date with 10 cases alike. Within 5 and within 15 minutes. Time turned round. The table of all dates, the cases left out, and the gain without any one date.

## What it cannot show

- **That a whale heard its companion.** No sound is used. Whales in step for any reason would give the same gain.
- Whales that leave within the same minute are not cases. If companions act together within seconds, this test does not count it. The number left out is printed.
- A dive is known to be deep only after two or three minutes. Both forecasts are told at once. "Told three minutes later" shows if it matters.
- The dates of one group follow each other, so 24 dates are fewer independent encounters: 11.

## Replay

    python -I experiments/companion-gain/companion_gain.py INPUTS --counts
    python -I experiments/companion-gain/companion_gain.py INPUTS --simulate 200
    python -I experiments/companion-gain/companion_gain.py INPUTS --mirror
    python -I experiments/companion-gain/companion_gain.py INPUTS --beaked
    python -I experiments/companion-gain/companion_gain.py INPUTS --score

## Note added after the score, 24 December 2026

Nothing above was changed. The program cut each depth record into minutes from its own first second, not from a whole minute of the common clock. So a "first whole minute after the move" could be up to 59 s early or late for this whale. [after.py](after.py) puts all whales on one clock. The verdict stays ([result](../../theories/failed/companion-gain.md#a-fault-in-our-program)).

## Second note added after the score, 24 December 2026

An independent review found that the text above does not lead to our counts without the program. What was missing, none of it changed:

- **The minute.** As scored, minute 0 of a depth record is its own first second. On the common clock ([after.py](after.py)) every record begins at its first second that is a multiple of 60 on the shared clock: UTC in the Gulf, seconds of the first tag of the date off Dominica. Dive lists of the Bahamas and of the beaked whales keep their times from a whole UTC minute, and the made-up seas are built on whole common minutes, so the fault does not touch them. As scored there are 840 cases after a companion came up and 343 after one went down, on the common clock 838 and 345.
- **Dominica clocks**, in seconds to add to the time of each tag, and the seconds of its own record that count as on the whale. For 119, 078, 090 and 091 the clocks come from sounds that both tags recorded ([T-1229](../../theories/current/companion-stop.md), [T-2023](../../theories/current/dive-order.md)). **For 106, 114 and 100 they are only the logged times at which the tags were put on** ([list](../calling-together/calling_together.py)), and no sound has checked them:

| Tag | Add | From | To | | Tag | Add | From | To |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 106a | 0 | 9925 | 30598 | | 078c | 2466.84 | 0 | 16346 |
| 106b | 12898 | 0 | 32117 | | 090a | 0 | 0 | 36851 |
| 114a | 0 | 3050 | 27988 | | 090b | 1449.72 | 0 | 32423 |
| 114b | 4286 | 0 | 23339 | | 091a | 0, and 11.23 after second 6432 | 0 | 31504 |
| 119a | 0 | 697 | 33363 | | 091b | 2011.47 | 5373 | 29500 |
| 119b | 1870.17 | 0 | 31572 | | 100a | 0 | 0 | 20510 |
| 078a | 0 | 0 | 35538 | | 100b | 2751 | 0 | 33917 |
| 078b | 1224.22 | 642 | 18930 | | | | | |

- **Draws.** The planned score used 999 moved copies and 10,000 redraws, as written. The rows without a vote used 199 and 4,000, so their p cannot be below .005.
- **What the simulations left out.** Every made-up sea that "answers" does so both when a companion comes up and when it goes down. The pooled score can miss whales that answer only one of the two. See the [result page](../../theories/failed/companion-gain.md#can-the-pooled-score-see-an-answer-to-departures-alone).

## Third note added after the score, 24 December 2026

Nothing above was changed. Raised by @DenisSergeevitch in review.

- **Rule 6 was not followed.** It trains the own forecast on every minute of the other dates. The program ([companion_gain.py](companion_gain.py), `Table.known`), our second program and the independent count used only the minutes at which a companion within reach is on record and its last move was seen: 37,031 of 69,238. Trained on every minute, with the same cases and the same moved companions ([every_minute.py](every_minute.py), [output](every_minute.txt)), the score is **+0.5% (−1.5 to +2.6), p .141**, not +1.2% (−1.0 to +3.5). Came up: −0.4% (−1.5 to +0.4). Went down: **+2.4% (−1.9 to +8.3)**, not +4.3%. The verdicts stay. The made-up seas, the beaked whales and the time turned round in this plan were run with the program's training.
- **Dates used before.** The table under "Data" says "often". In the project's [register](../../tools/encounters.csv), 1 and 10 April 2015 are dates already scored, and the other five Dominica dates were used for development. The Gulf whales were scored in T-1577, T-1565 and T-1669. So 1,110 of the 1,183 cases are exploratory. Only the 73 of the Bahamas are new.
