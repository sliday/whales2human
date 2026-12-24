# Plan: does the common course inside the Gulf of Maine hold in other seasons?

Committed on 2026-12-23 while the clicks of these recorders were being searched and before any whale in them was tracked. Owner @abarsegov, with a Claude Code agent.

**Why.** Inside the Gulf of Maine whales of one recording tended to swim the same way, +0.37 (+0.24 to +0.56), in a [planned test](inner-plan.md) that we had expected to fail. At the entrance of the Gulf three years gave +0.07 (-0.03 to +0.20). A surprise needs a second look on other recordings.

**Recordings.** All that is left inside the Gulf with a useful number of clicks. Nobody in this project has tracked whales in them.

| Recorder | Place | From, to | Hours that pass the screen |
| --- | --- | --- | --- |
| AEON4, AMAR679 | Jordan Basin | July 2021 to February 2022 | 393 |
| AEON3-GEB, AMAR501 | Georges Basin | March 2024 to March 2025 | 252 |
| AEON3, AMAR509 | Georges Basin | January 2022 to February 2023 | 296 |

**Test.** Programs unchanged: click search, `far.py track`, or [flat.py](flat.py) where fewer than 80% of the loud clicks fit the usual shape of the array, `far.py write`, `pace.py table`, then [inner.py](inner.py) once on the three together.

- **Main:** course of whales in one recording. Held if the 95% interval over weeks lies above 0 and whales of other days reach the score in at most 2.5% of draws. Fewer than eight weeks with a pair: no verdict.
- **Without a vote:** pace by the same rule, each recorder alone, and [the checks made after the first test](inner_after.py) on the three alone and on all eight.

**How sharp.** If these whales are like those of the first five recorders, ten weeks (some 87 pairs) meet the rule in 88% of draws and eight weeks in 82%.

**Prediction.** Held.

## Outcome

Frozen in 97e29d12b, scored once on 23 December 2026 after all three recorders were tracked. **No verdict.** The three recorders heard 219 whales, but whales at the same time on two days only.

- Course +0.16, 22 pairs on two station-days of one week, all in Jordan Basin in August 2021. Whales of other days reach it in 24% of draws. Eight weeks were needed.
- Pace +0.36 from 18 pairs on the same two days, no verdict either.
- AMAR679 fitted the usual shape of the array (82%), AMAR509 too (95%). AMAR501 did not (68%), so `flat.py` was used as planned. It had no recording with two whales.
- Read together with the first five recorders, without a vote: course +0.36 (0.23 to 0.53), pace +0.25 (-0.05 to 0.45).

Output: [score](course.txt), [checks of the three and of all eight](course-after.txt), [the score of all eight](course-all.txt), [SHA-256 of the 32 recordings with two whales or more](course-sha256.csv).
