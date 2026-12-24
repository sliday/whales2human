# Plan: do resting humpback whales lie along the magnetic field?

Written on 2026-12-24 by an AI coding agent under the direction of @boris-timofeenko, before any course of a resting humpback was looked at.

**Question.** Lying cattle and deer are said to line up with the magnetic field ([Begall and colleagues 2008](https://doi.org/10.1073/pnas.0803650105)), which others could not repeat. In [T-1784](../../theories/failed/sleepers-face.md) the backs of eight resting sperm whales leaned to magnetic north (p = .045, limit .025). We dropped that, since eight tags of five whales cannot tell. An agent found no report on the resting axis of any whale, dolphin or seal in six searches. Humpbacks give more whales and rest that somebody else has marked.

**Data.** Tags of nine humpbacks off the Antarctic Peninsula, May and June of 2009 and 2010, with depth, acceleration and compass at 5 Hz, and each dive marked as resting, travelling, exploring or feeding by the group of Ari Friedlaender ([BEBE benchmark, Hoffman and colleagues 2023](https://doi.org/10.5281/zenodo.7947104), CC BY 4.0). We read the marks 1, 2, 3 and 4 in this order. That is inferred: dives of kind 1 are the shortest and shallowest (25 s, 4 m) and hold no lunge, those of kind 4 hold all lunges. Looked at so far: lengths, depths and lunges of the dives, the names of the columns and, on one whale over all states together, that our course and the `head` of the file agree up to a constant.

**Measure** (`score.py`). The course of the body against magnetic north, once a second, from acceleration and compass in the frame of the whale, in dives marked as rest, with the nose within 45 degrees of level. Courses are doubled, so that north and south count as one. Each whale gives one axis and one voice.

**Vote.** The mean over whales of the cosine of twice the angle to magnetic north: +1 if all lie along the field, −1 if all lie across it. Chance: axes dealt at random. One-sided p < .05 for *along*.

**Beside it:** the same for travelling, exploring and feeding, and whether a whale rests on the axis on which it travels.

**What would speak against a magnetic sense even if the vote passes:** the same axis in travel. These whales live in narrow bays and straits, and the shore, the wind and the swell have directions of their own. Then the finding is a place and no compass. A claim would need whales of another place.

**Power** (`results/planted.txt`): axes that scatter by 30 degrees round north and south are found in 87% of made-up sets, by 40 degrees in 48%. Cattle scattered by more. **So only a strong habit can be seen, and a failure excludes no weak one.**

**Changed before the score,** after the files had been opened for the names of their columns: `mn09_122b` holds only the raw axes of the tag, so its course is not known. Eight whales are left. Axes that scatter by 30 degrees are now found in the share given in `results/planted.txt` for eight.
