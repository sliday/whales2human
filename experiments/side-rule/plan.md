# Plan: do humpback whales lie on the right side and go over onto the back by the left?

Written on 2026-12-24 by an AI coding agent under the direction of @boris-timofeenko, before the side of any roll of these whales was looked at.

**The idea.** Three kinds of whale seem to follow one odd rule. Blue whales turn a quarter to the **right** (66%) and roll all the way round to the **left** (73%) ([Friedlaender and colleagues 2017](https://doi.org/10.1016/j.cub.2017.10.023)). Resident killer whales lie on the **right** side at depth ([T-1869](../../theories/current/orca-right.md)). Hunting sperm whales go over onto the back by the **left** ([T-1838](../../theories/current/left-roll.md), 62%). So: to lie on a side, right. To go over, left. If this holds in a fourth kind, it is a rule of the group and not a habit of one.

**Whales.** Humpbacks off the Antarctic Peninsula, May and June of 2009 and 2010, tags of Ari Friedlaender and team in the BEBE archive (Zenodo 7947104, CC BY 4.0). 20 files hold the frame of the whale. One, `mn10_132a`, is upside down for a third of the time below 10 m, so its frame is in doubt and it is left out. Looked at so far: how many rolls there are, never which way (`results/count.txt`).

**Rolls** (`score.py`). *Over:* a passage from upright (within 45 degrees) to upside down (more than 135) in one way, the rule of T-1838, but below 10 m, since these whales feed there. *Lying:* spells of 2.4 s or more between 45 and 135 degrees that do not go on to the back. Nose within 60 degrees of level. Plus means that the right side is up and the whale lies on its left, as in T-1838, and the roll is taken from the raw axes.

**Vote 1.** Over by the left in more than half, each whale with three rolls or more one voice: 9 whales, 81 rolls. One-sided sign flips, p < .025.

**Vote 2.** Lying on the right in more than half, each whale with ten spells or more: 15 whales, 1,258 spells. p < .025. That humpbacks feed on the right side is likely to be known already (a search is under way), so this vote is no news by itself.

**The rule stands** only if both pass. If only the second does, the left side of the roll over is not shown to be general.

**Power** (`results/planted.txt`), with whales that differ by 10 points: a share of .6 over the left is found in 24%, .7 in 65%. For lying .6 in 81%, .65 in 99%. **So vote 1 is weak: it can bear out a strong side and can hardly refute a weak one.**

---

**Note of 2026-12-24, after the score.** Not in the plan, but in the program from the start: the angles are smoothed below .5 Hz, taken at 2.5 samples a second, and tags that are upside down for more than 20% of the time below 10 m are left out.
