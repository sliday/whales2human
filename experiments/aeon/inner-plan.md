# Plan: do whales inside the Gulf of Maine share a click pace too?

Committed on 2026-12-23 while the clicks of these recorders were being searched and before any whale in them was tracked. Owner @abarsegov, with a Claude Code agent.

**Why.** The pace of the Northeast Channel was confirmed in three years, all at [one place](../../discoveries/shared-pace-north.md), the entrance to the Gulf. Four other places inside the Gulf were recorded.

| Recorder | Place | Depth of the bottom | From, to |
| --- | --- | --- | --- |
| AEON2, AMAR507 | 85 km inside the Northeast Channel | 236 m | January 2022 to February 2023, April 2024 to April 2025 |
| AEON3-GEB, AMAR679 | Georges Basin | 187 m | February 2023 to February 2024 |
| AEON4-JOB, AMAR929 | Jordan Basin | 239 m | December 2022 to March 2024 |
| AEON5-WIB, AMAR504 | Wilkinson Basin | 131 m | March 2024 to March 2025 |

**Seen so far.** The number of clicks in the first 45 s of every hour. 3,296 hours passed the usual screen (30 low clicks).

**Test.** The programs of the first plan without a change: click search, `far.py track`, or [flat.py](flat.py) where fewer than 80% of the loud clicks fit the usual shape of the array, `far.py write`, `pace.py table`. [inner.py](inner.py) puts the five recorders together, each deployment with its own middle pace, and scores them with the functions of `aeon.py`, once. On the five recorders scored before it gives the published values for each and +0.33 (+0.24 to +0.43) for all.

1. **Pace** of whales in one recording, number of whales taken out. Held if the 95% interval over weeks lies above 0 and whales of other days reach the score in at most 2.5% of draws.
2. **Course**, the same rule. It was not confirmed in any year at the Northeast Channel, all years +0.07 (-0.03 to +0.20).

Fewer than ten weeks: no verdict. Each place alone, and old and new recorders together, are readings without a vote.

**Prediction.** Pace held, course not confirmed.

## Outcome, 23 December 2026, 15:21 UTC

Scored once, [output](inner.txt). 1,757 whales, 331 recordings with two or more, 25 weeks with a pair. **Both predictions were wrong.**

| All five recorders | Likeness, 95% | Whales of other days as high | By the rule |
| --- | --- | --- | --- |
| Pace, number of whales taken out | +0.24 (-0.08 to +0.46), 208 pairs | 0.1% | **Not confirmed** |
| Course | +0.37 (+0.24 to +0.56), 238 pairs | 0.05% | **Held** |

- The pace is not refuted. Its value is near that of the Northeast Channel, but Jordan Basin, two thirds of the pairs, gives +0.01 (-0.45 to +0.48).
- Georges Basin and Wilkinson Basin give 1 and 4 pairs of a course, too few to read.
- The usual fit of the array held at all five (80 to 97% of the loud clicks), so the ring-only fit was not used.
