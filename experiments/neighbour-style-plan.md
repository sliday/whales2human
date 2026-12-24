# Plan: do sperm whale clans that live near each other copy each other's style?

Prepared with Claude Code (Claude Opus 5.6) · exploratory · public data and a published figure · committed before either real score

Leitão and colleagues (2025, *eLife* reviewed preprint, [doi:10.7554/eLife.96362.3](https://doi.org/10.7554/eLife.96362.3)) report that Pacific
clans sharing more space make their non-identity codas in a more similar style, and call social learning between clans the most
parsimonious explanation. The evidence is one regression over clan pairs, *p* = .03, *r*² = .11.

**What may have been missed.** Those two numbers fit together only with 42 independent points. There are seven clans. The 42 points are
their 21 pairs counted in both directions, and each clan enters 12 of them. Hersh et al. (2022), who published the recordings and the same overlap values,
used a Mantel test for this reason. The last round of reviews does not mention it. We could not read the earlier rounds.

**What we knew before.** The published *r*² and *p* for both panels, and that the plotted distances run from 0.57 to 6.11 (non-identity) and from 2.09 to 9.62
(identity). We had not computed any test on them, nor any movement towards neighbours. A search of this repository and its pull requests for the paper, sympatry, vocal style and
clan overlap found the paper only as a listed reference.

## Test 1 (main): the authors' own points, with the clan as the unit

Figure 4 is a vector drawing in the [arXiv source](https://arxiv.org/abs/2307.05304v4). Each point carries its overlap, its distance and the colours of both clans, so all 42 distances per
panel can be read back without repeating the authors' model. Relabel the seven clans in all 5,040 ways and compare the correlation of distance with overlap.

- **Reading check:** the plotted overlaps must match their Table S5, and the ordinary test must return the published *p* and *r*².
- **Survives:** two-sided relabelling *p* ≤ .05. **Does not survive:** even the one-sided *p*, which favours the claim, is above .05. **Borderline:** between.
- Also reported: the identity panel, 21 averaged pairs, and each clan left out.

## Test 2: the direct question

If whales copy neighbours, then *within one clan* the repertoires recorded near clan B should lie closer to B's form of a coda type than
the same clan's distant repertoires do. The paper compares whole clans and does not report this comparison.

- [S02](../SOURCES.md#s02-pacific-codas) version 2, clan-labelled codas of a catalogued type. Identity types of either clan are left out.
  Near means within 1,000 km of a repertoire of B, as in the paper.
- Average the intervals of a type per repertoire, then per place. **Moved** = the shift of the near places from the distant ones, projected on the way to B, over the whole way, corrected
  for the noise in the distant mean. 0% is no copying, 100% is B's own form.
- Null: deal the neighbourhoods out among the places of each clan. One-sided *p* ≤ .05 supports copying.
- Repeated with repertoires holding at least 5 codas of the type.

## Checks run before the real scores

| Planted | Found |
| --- | --- |
| Test 1, no effect, clans differ | published test 10%, relabelling 4% of 300 worlds |
| Test 1, growing effect | published 30, 67, 99%. Relabelling, one-sided 22, 61, 98%, two-sided 14, 46, 96% |
| Test 2, no copying | 4 and 7 of 100, the second with a private accent at every place |
| Test 2, places moved 10, 25, 50% towards neighbours | measured +3, +13, +44%. Found in 8, 17 and 81 of 100 |

**So test 2 can only see strong copying.** A first version of test 2 flipped signs over clans and found planted 50% copying in 14 of 60 worlds. We replaced it before any real score.

Identity types follow the archive's published rule at the level of seven clans, completed with the counts in the paper's Table S1. All 32 types and 8,161 codas match that table.

## Limits fixed in advance

Failing test 1 means this evidence is weak, not that clans do not copy. PO has no distant places and cannot enter test 2, and PALI and REG have few. A shift towards neighbours could also come from
shared surroundings, a shared recording crew or codas credited to the wrong clan.

## Revisions

- **22 December 2026, after review.** Added: how often test 1 would find a true slope as large as the published one (27% of the 5,040 relabelled worlds, two-sided). The planted effects in the table above were not tied to the published slope. Plan, scorer and results are unchanged.
