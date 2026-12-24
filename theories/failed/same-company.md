# T-1813 · Does a call keep the same company in different clans?

**Only next to calls that sound like it. That is no start for a dictionary.** The planned test passed (p = .010) and did not survive our attempts to break it. Clans agree on which calls stand side by side, but the agreement lives in pairs of near-equal calls. Among calls two or more clicks apart nothing is left (z = −1.0).

2026-12-23 · exploratory, on spent tables · vote passed, claim withdrawn after checks · @boris-timofeenko · [#1813](https://github.com/DenisSergeevitch/whales2human/pull/1813) · follows [#1805](https://github.com/DenisSergeevitch/whales2human/pull/1805) · [Plan](../../experiments/same-company/plan.md) in [9dfcf43](https://github.com/boris-timofeenko/whales2human/commit/9dfcf43fc56894789943cb7752596299acdbbbf9), before the neighbours of any call were compared between clans · [Output](../../experiments/same-company/results/)

## Why ask

Machines translate between two languages without a dictionary, because a word keeps the same neighbours in both ([Conneau and colleagues 2018](https://arxiv.org/abs/1710.04087)). Whale clans share many kinds of calls. If such a kind had one use in all clans, it should stand beside the same others.

## The planned test

Seven Pacific clans, 13,115 calls after repeats are cut out, 38 kinds by click count and rhythm. For each clan: which kinds stand side by side more often than in shuffles inside blocks of ten? Then: do two clans deviate alike?

| Agreement between clans | Found | Shuffled, 97.5% | z | p |
| --- | ---: | ---: | ---: | ---: |
| As heard | .231 | .055 | 8.4 | .003 |
| **Likeness of sound taken out (vote, limit .025)** | **.077** | .054 | 3.0 | .010 |

By the letter of the plan that is "same company".

## Why we do not claim it

| Check after the score | Agreement | z |
| --- | ---: | ---: |
| Only kinds two or more clicks apart | −.028 | −1.0 |
| Only kinds three or more clicks apart | −.030 | −0.9 |
| A freer model of likeness, in cells and not in lines | .018 | 0.7 |
| One group of rhythm for each click count | .029 | 0.8 |
| Three groups | .056 | 2.3 |
| One clan against itself on other days, likeness out | .102 | 1.9 |

- **One pair makes half of the sum:** calls of three clicks, fast and slow, stand together in five clans. Next come five with six clicks, eight with nine, nine with ten.
- The planned model took likeness out by straight lines and left the closest pairs with too high a score.
- The second program found nothing (48% of deviations alike against 49% by chance). It uses the 100 types of the table and had only 98 comparisons, so it neither confirms nor refutes.

## What stands

**In six of seven clans near-equal calls stand side by side.** Neighbors at most one click apart are more common than in shuffles with z = 3.0 to 5.7. In PO they are not (586 against 577, z = 0.6). With one or three groups of rhythm it is the same six (2.1 to 5.8, PO 0.2). *Corrected after review by @DenisSergeevitch: the first version said every clan, and gave the agreement between clans over all pairs of kinds (z = 5.4 to 8.4) as if it were this test.* This explains a part of the order found in [#1805](https://github.com/DenisSergeevitch/whales2human/pull/1805), and why that order has no direction.

It need not be a habit of whales. A click missed by the annotator turns a six into a five beside other sixes, in every clan alike. Length alone does not carry it: neighbours of different click count are closer in duration than in shuffles in three clans of seven.

## What this excludes, and what not

Companions shared by all clans in 20% of places would have been found in 8 of 8 made-up sets, in 10% in 6 of 8. The clans agree with themselves only weakly once likeness is out (z = 1.9). So these records may be too short to show a use, and a miss between clans is weak evidence against a common one.

**Next decisive test.** Records with known callers and behavior from two clans. Frozen: kinds two or more clicks apart keep the same neighbours in both, z above 2.

## What to preserve

- A model of likeness with straight lines leaves the nearest pairs. Drop them outright as a check.
- Ask how much of a sum comes from its largest term.
- Score a clan against itself on other days before reading a miss between clans.

## Credit

Calls, clans and types: Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
