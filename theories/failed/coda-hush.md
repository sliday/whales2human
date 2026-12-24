# T-2256 · Does a hunting whale fall silent to listen when another whale makes a coda?

**No sign of a reaction in one listener in five or more. A rarer one is not excluded.** In the four seconds after another whale's coda, a towed array lost the clicks of a steadily clicking whale for 4 to 12 seconds in **71 of 451** cases (15.7%). At other moments of the same recordings it is 16.6%.
The difference is −0.9 points (95% −7.0 to +5.2, p = .63). By the rule written down before the score, that reads **"no change of more than 8 points"**.
**Hearing the coda did not help the forecast either.** It made it slightly worse than the listener's own last 15 seconds of clicking.

@kateryna-che · [#2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) · exploratory, reused recordings. Question, code and scoring by Claude Code ·
[plan](../../experiments/coda-hush/plan.md), pushed as [`78d7132`](https://github.com/kateryna-che/whales2human/commit/78d7132a21d3cc280b3cdb5fe01642187455952f) before the score ·
[output](../../experiments/coda-hush/output.txt) · corrected [after review](#after-review) · [replay](../../experiments/README.md#a-pause-after-a-coda)

## Why we asked

A hunting sperm whale clicks about twice a second. A **coda** is a short pattern of clicks that whales make among themselves. A whale's own loud clicks could cover a sound it wants to hear, so a listener might hush for a moment.

Earlier pages left exactly this open. [T-1415](../current/hawaii-coda-effect.md) followed only whales that went on clicking. [T-1398](stop-or-turn-back.md) looked for hunts that end and found that a whale which stops for good looks the same as one the array has lost. [T-429](next-click.md) could not test it on tags.
Related, on calls and not on clicking: a tagged whale starts fewer codas for about two seconds after another whale's coda, mostly by its own rhythm ([T-465](../current/own-cycle.md), all pages in [T-1402](../current/pause-summary.md)), and no kind of coda was found after which it stops calling for a minute ([T-1661](closing-word.md)).
**A pause can be scored where a stop cannot.** The whale is silent for 4 to 12 seconds and then goes on from the same direction, so it was not lost.

**What the words mean here.** "Hunting" is clicking steadily, 0.3 to 2 s apart. "Listener" is any other whale in range of the array. "Pause" is a gap in what the array detects from one direction. The whale may have hushed, or it may have pointed its beam away.

## The test

NOAA towed hydrophones past groups of sperm whales off Hawaii in 2017 ([S08](../../SOURCES.md#s08-hawaiian-array)). The array gives each click a direction, which separates caller and listener without using rhythm or loudness.
We took every coda and every other whale that was clicking steadily up to that moment, at least 1 ms away in direction. A pause is a silence of at least 4 s and three of its own click intervals, beginning no later than 4 s after the coda. For chance, all codas of a recording move together by 1 to 10 minutes, 999 times.

| Encounter | Pauses / cases | By habit |
| --- | ---: | ---: |
| 15–16 July | 16 / 150 | 20.7 |
| 31 July | 4 / 21 | 2.6 |
| 18–19 September | 13 / 91 | 16.8 |
| 28 October | 35 / 161 | 30.2 |
| Two others (detections 97 and 196) | 3 / 28 | 4.6 |
| **All** | **71 / 451** | **74.9** |

Of the four encounters named, two lie above habit and two below. Leaving out any one of the six gives −3.0 to +0.3 points.

| The same question asked of | Cases | Difference, points (95%) | p |
| --- | ---: | ---: | ---: |
| **After a coda (decides)** | 451 | **−0.9** (−7.0 to +5.2) | **.63** |
| Just before the coda | 433 | +0.6 (−4.2 to +5.4) | .72 |
| After ordinary clicks | 749 | −0.5 (−4.0 to +3.1) | .70 |
| After a burst of clicks | 118 | +1.3 (−7.5 to +10.2) | .68 |
| Codas from another recording, nobody can respond | 1,568 | +0.1 (−5.7 to +5.8) | .97 |
| Track lost after a coda | 451 | +1.2 (−3.5 to +5.9) | .52 |
| Track lost just before a coda | 433 | −4.0 (−8.8 to +0.8) | .03 |
| Only the first coda of a bout | 197 | 0.0 (−7.0 to +6.9) | .99 |

The one p below .05 is in a row that had no vote, one of a dozen, and its interval includes zero. It says that *fewer* listeners than usual were lost in the seconds before a coda. That is no sign of a hush.

**Forecast.** From the listener's own last 15 s (pace, speeding up or down, irregular intervals, their spread), with one encounter left out each time. Adding the coda raised the Brier error by .0008 on average and helped in 1 of 5 encounters.

## Would we have seen it?

Checked after the score, by cutting pauses of 4.5 to 8 s into the click tables themselves and running tracker, scorer and chance again, 24 times each.

| Listeners silenced after a coda | Difference found, points | p ≤ .05 | Also the interval above 0, as the frozen rule asks |
| --- | ---: | ---: | ---: |
| None | +0.5 | 0 of 24 | 0 of 24 |
| 5% | +2.2 | 5 of 24 | 0 of 24 |
| 10% | +5.8 | 19 of 24 | 13 of 24 |
| 20% | +10.1 | 24 of 24 | 19 of 24 |

About half of a planted reaction arrives in the score, because some of these whales would have paused anyway and some tracks break. **So if one listener in five hushed, the full rule would very likely have said so (19 of 24). With one in ten it is little better than a coin toss (13 of 24), and one in twenty would be missed.** The "8 points" of the frozen rule are points of the score. By this table they stand for about 15 listeners in 100.

## Other attempts to turn it round

- **Other definitions.** Silences of 3 or 5 s, windows of 2 or 10 s, directions 2 ms apart: −3.4 to +1.4 points, smallest p .146.
- **Chance too high because moved codas land near real ones?** Without those moments −1.1 points (p = .58).
- **Do listeners pause to answer?** After none of the 71 pauses did a coda come from the listener's direction within 12 s.
- **A second count** written from the plan without the scorer's code gives the same 71 pauses, 61 losses and 451 cases, 74.2 expected and p = .71. It shares the coda finder and the tracker. The same agent wrote both.

## After review

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2256#pullrequestreview-6483806451) recounted the cases with separate code, got the same 71 pauses, 61 losses and 451 cases, and found a rule that the program did not keep. All lines are in [after-review-output.txt](../../experiments/coda-hush/after-review-output.txt), made by [after_review.py](../../experiments/coda-hush/after_review.py).

**The plan says that a listener qualifies "from clicks before t0 only". The program looked further.** An interval counts as regular by the median of the eleven around it. For the last five before the coda that window reaches past the coda. The second count shared the mistake.

| | Pauses / cases | Difference, points (95%) | p |
| --- | ---: | ---: | ---: |
| As scored | 71 / 451 | −0.9 (−7.0 to +5.2) | .63 |
| **The same window, cut at the coda** | **70 / 448** | **−1.1** (−7.2 to +5.1) | **.55** |
| Median of an interval and the five before it | 64 / 414 | −1.0 (−9.3 to +7.2) | .58 |
| Cut, and tracks of 9 clicks are enough, not 18 | 72 / 455 | −0.9 (−7.0 to +5.3) | .62 |
| One move for a whole encounter, not for each recording | 71 / 451 | −0.9 (−7.0 to +5.3) | .66 |
| Only encounters with 20 cases or more (five) | 71 / 449 | −0.8 (−7.3 to +5.7) | .65 |
| Only the three large encounters | 64 / 402 | −0.9 (−11.7 to +9.9) | .62 |

- **With the mistake corrected the reading stays the same.** The cut drops 8 cases (4 pauses) and adds 5 (3 pauses). All others keep their outcome.
- **The controls and the forecast used the same flags, so they were repeated with the cut.** Just before the coda +0.8 points (p .65), after ordinary clicks −0.5 (.68), after a burst +0.7 (.84). Fewer lost tracks just before the coda, −3.9 (.04). Adding the coda raises the Brier error by .0008 and helps in 1 of 5 encounters, as before. The codas from another recording and the planted pauses were not repeated.
- **No version shows more pauses after a coda, but the "8 points" hang on the choice.** With the median of past intervals, or with the three large encounters alone, the range is wider than 8 points and the frozen rule would read "undetermined".
- **Echoes.** A whale's echo from the surface or the bottom could pass for a second whale. None of the 448 listeners repeats another track at one lag. The same screen finds 409 of 448 made-up echoes. An echo whose delay changes fast could still slip through.
- **The tables were built again from NOAA's audio**, see the [replay](../../experiments/README.md#a-pause-after-a-coda). The rebuilt files do not match the pinned hashes, for a reason we did not find. Their tracks do match the published ones, which exist for three of the four, and the primary score came out the same digit for digit.
- **The four tables are now in this repository as text,** 371,109 clicks ([clicks](../../experiments/coda-hush/clicks), [reader](../../experiments/coda-hush/tables.py)). These are the rebuilt ones. A second session of the same agent made them again from a separate download of the audio and got the same clicks. [codas.csv](../../experiments/coda-hush/codas.csv) lists every coda the scorer used, with its cases and pauses.
- **The maintainer counted the cases with separate code** on what was public before that: 61 pauses in 390 cases against 64.6 expected, −0.9 points (p .68), or −1.1 (p .57) with regularity judged by clicks before the coda. The range was about −12 to +10 points, so the frozen rule would read "undetermined" there. That count had no tracks for 31 July and used another list of codas.

## Limits

- **We do not know who heard what.** The array gives no distance. A caller may be kilometres from the listener, and listeners out of earshot would dilute a real reaction. The result speaks of whales within range of one array, not of whales side by side.
- **Three encounters hold 89% of the cases.** All recordings were used before for other questions, T-1415's pace test among them. This is one season and one archive. With so few encounters the interval depends on which of them count, see [above](#after-review).
- **Whales pause a lot anyway**, one time in six, often after a chase. A shorter hush, or skipping one or two clicks, was not scored.
- Whales that stop for good count as lost. Losses did not clearly rise either, but the array cannot tell them from whales that turned away.
- The array's records hold clicks, not coverage. The end of a recording is taken as its last detected click.
- Mean effects only. If some hushed and others clicked on more steadily, it could cancel.
- It says nothing about whales at the surface, where most codas are exchanged.

**Dropped before any score.** We first wanted to ask if a whale at the surface holds its *breath* to listen, on the Dominica tags ([S06](../../SOURCES.md#s06-depth-and-posture)). In depth and body angle, strokes and waves of about 5 s hide the breaths, and there is no audio to check a detector.

## What to keep, and the next test

**Retire** the forecast that a hunting whale interrupts its clicking after another whale's coda, for reactions of about one listener in five or more within range of such an array.
What remains is a small or a close-range reaction. It needs two tags with audio on one clock: score the same pause only for codas that the listener's own tag received, split by received level. A hush should grow with loudness. A shared habit should not.
