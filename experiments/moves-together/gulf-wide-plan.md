# Third plan: is the click pace of whales at two stations of the Gulf of Maine alike?

Committed on 2026-12-23 while the clicks of five recorders were being searched and before any whale in them was tracked. Owner @abarsegov, with a Claude Code agent.

**Question.** Off the south-eastern coast whales of the same hours are not alike at two stations 97 km apart or more ([second plan](wide-plan.md)). The Gulf of Maine is a basin with one deep entrance and strong tides, so a common rhythm is more likely there. Is there one?

**Known.** Northeast Channel and AEON2 in 2023 to 2024, 85 km apart: another station -0.03 (-0.13 to +0.05), one recording +0.39 (+0.27 to +0.52) ([output](gulf-wide-development.txt)).

**Test.** [gulf_wide.py](gulf_wide.py), once, with the paces of AEON2 (AMAR507, two deployments), AEON3 (AMAR679), AEON4 (AMAR929) and AEON5 (AMAR504). Only pairs with at least one of these whales. Four other stations 85 km away or more.

1. **Local** if two whales of one recording are more alike than two of different stations within 12 hours: 95% interval of the difference above 0.
2. **A common rhythm of the Gulf** if the interval of another station lies above 0. It can hold together with the first.
3. If neither, open.

**Prediction.** The first yes, the second no.

**Limits known now.** Weather moves over the Gulf and changes what every recorder hears, which can make stations alike without any whale being alike. The planted runs show how small a common part would be missed.

## Outcome, 23 December 2026, 15:21 UTC

Scored once, [output](gulf-wide.txt). **Both predictions held.** 1,505 new whales.

| Likeness of pace, 95% | |
| --- | --- |
| One recording, two whales for certain | +0.41 (+0.21 to +0.63), 452 pairs |
| Same station, within 12 hours | +0.26 (+0.16 to +0.40) |
| Another station, 85 km away or more, within 12 hours | +0.03 (-0.03 to +0.10), 17,500 pairs |
| **One recording less another station** | **+0.38 (+0.18 to +0.58), local** |

A part common to the whole Gulf that makes up 20% of the spread of pace would have been found in 98% of planted runs, 10% in 70%. So a common rhythm of the Gulf is small or absent.

**Correction, 24 December 2026.** "Two whales for certain" was wrong. The program took every two rows of one recording, and one whale that pauses gives two. @DenisSergeevitch found it in review. With whales heard at the same time for two minutes, 12 degrees apart, one recording gives +0.22 (-0.15 to +0.58) from 208 pairs, and the difference +0.18 (-0.17 to +0.53) ([output](certain.txt)). **The first prediction is not confirmed.** The second stays.
