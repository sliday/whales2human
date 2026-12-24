# T-2474 · Do resting humpback whales lie along the magnetic field?

**Not shown.** On eight tagged humpbacks off Antarctica the axis of the resting body lies closer to magnetic north and south than to east and west by +0.28, where +1 is all along and −1 all across. Chance alone gives as much in 14% of cases. While travelling the same whales average +0.46, but a difference from rest is not shown either (four of eight whales go that way, two-sided p .64), so the cause of any lean is open. Only a strong habit could have been seen.

2026-12-24 · planned prediction failed · @boris-timofeenko · [#2474](https://github.com/DenisSergeevitch/whales2human/pull/2474) · follows [T-1784](sleepers-face.md) · [Plan](../../experiments/rest-compass/plan.md) in [8d5a512](https://github.com/boris-timofeenko/whales2human/commit/8d5a512713c48fc76721cb330256ec016a7295ae), before any course of a resting humpback was looked at · [Output](../../experiments/rest-compass/results/)

## Why ask

Eight tags of five resting sperm whales had their backs toward magnetic north (p = .045, limit .025, [T-1784](sleepers-face.md)). Cattle and deer are said to lie along the field ([Begall and colleagues 2008](https://doi.org/10.1073/pnas.0803650105)), and others could not repeat it. An agent found no report on whales, dolphins or seals in six searches.

## Result

Courses of the body from acceleration and compass, once a second, in dives that the owners of the data marked as rest. A course and its opposite count as one. Each whale has one voice.

| Kind of dive | Along the field, −1 to +1 | One-sided p |
| --- | ---: | ---: |
| **Rest, the vote** | **+0.28** | **.14** |
| Travel | +0.46 | .03 |
| Exploring | +0.49 | .03 |
| Feeding | +0.22 | .19 |

Only the first row was a test. The resting axes of the eight whales lie at 3, 13, 17, 21, 64, 100, 120 and 162 degrees from magnetic north, each held loosely (strength .09 to .31, where 1 is one axis all the time). Whales rest somewhat on the axis on which they travel (+0.38).

**A first version said that the lean belongs to the place and not to rest. That was not shown.** Travel minus rest averages +0.18, in four of eight whales, and two of them carry it (+1.48 and +1.69). A sign-flip test over whales, by @DenisSergeevitch, gives a two-sided p of .64.

**One of the eight voices does not describe a whale's body (added on 24 December 2026, not planned).** In the file of `mn10_132a` the nose points steeply up all the time: the median is 59 to 72 degrees above level near the surface (depth below 1.5 m) in every eighth of the record, and 62 to 65 degrees in the dives of rest in every quarter. In the other seven whales the nose at the surface is near level. Only 10% of its rest passes the limit of 45 degrees, against 84 to 100% in the others. So the frame of this tag is wrong for the whole record, and its course is not that of the body. @DenisSergeevitch found this after the score. The planned score above stays as it was. Without this tag ([`without.py`](../../experiments/rest-compass/without.py), [output](../../experiments/rest-compass/results/without.txt)):

| Kind of dive, seven whales | Along the field, −1 to +1 | One-sided p |
| --- | ---: | ---: |
| Rest | +0.20 | .23 |
| Travel | +0.61 | .01 |
| Exploring | +0.47 | .04 |
| Feeding | +0.35 | .10 |

Travel minus rest is then +0.41, in four of seven whales, two-sided p .34. The vote still fails, and a difference from rest is still not shown.

## What to preserve

- **Compare rest with travel of the same animals.** Travel had the higher average here, so a lean at rest alone would not have pointed to rest.
- The tags are a good source for other questions: nine whales, 129 hours of dives, each with a kind.

## Limits

- Axes that scatter by 30 degrees round north and south would have been found in 84% of made-up sets, by 40 degrees in 46%.
- Eight whales, one coast, May and June. Rest here means short dives of some 25 s, 4 m deep, 8 to 135 minutes for each whale. Whether they slept is not known.
- The names of the four kinds are inferred from their order, their length and their lunges.
- The vote holds one whale, `mn10_132a`, whose frame is wrong for the whole record. The plan did not check the frames. Without it rest gives +0.20, p .23.
- `mn09_122b` was left out before the score, since it has no record in the frame of the whale.

## Credit

Tags and marks: **Ari Friedlaender** and field team, in the BEBE benchmark of Benjamin Hoffman and colleagues, [S2474H](../../SOURCES.md#s2474h-humpback-tags-of-the-antarctic-peninsula). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
