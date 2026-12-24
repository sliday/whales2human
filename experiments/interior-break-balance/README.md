# T-754 follow-up · Do two interior breaks divide codas into balanced groups?

2026-12-23 · @SeiOkami with OpenAI Codex · exploratory · [#2365](https://github.com/DenisSergeevitch/whales2human/pull/2365)

**Retire the planned shared positive direction for these annotations.** Pacific calls had greater group-size imbalance than the crossed control, 4.73211 versus 2.82449 squared clicks. The difference is −1.90762 [−2.65348, −1.18666] on 69 dates. Only nine Mediterranean pairs qualified. The check requiring separations without a shared click timestamp was inconclusive.

## Compare the same gap positions in different combinations

A gap after click p and a second gap after click q divide n clicks into groups of p, q−p and n−q. For the two longest interior gaps in each six- to nine-click coda, measure the sum of squared differences of these counts from n/3. Cross the positions of the second-longest gaps between two calls of the same date, recording group, catalogue type and length. This keeps the separate position frequencies of both ranked gaps within the local cell. Compare real and crossed pairs when both combinations contain distinct positions and the swap changes the two configurations. Give equal weight to pairs within a cell, cells within a date and dates within a basin.

[T-754](../../theories/failed/triplet.md) tested separators three clicks in from the edges. The present comparison allows both separators to move and excludes the first and last gaps. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/54607bead7540e3d08c1c00996c05599287f62f6/experiments/interior-break-balance/plan.md) preceded scoring. A [follow-up commit](https://github.com/SeiOkami/whales2human/commit/39d681316d62b5f67e3760dff00fef56be1968fa) fixed its Markdown fences.

## Results

Crossed minus observed is positive when observed groups are closer in size. The interval uses 10,000 resamples of whole dates. The plan required at least 100 codas, 20 cells and 10 dates per basin and panel.

| Panel | Pairs | Codas / cells / dates | Observed | Crossed | Difference [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific primary | 3,346 | 1,489 / 168 / 69 | 4.73211 | 2.82449 | −1.90762 [−2.65348, −1.18666] |
| Mediterranean primary, below support | 9 | 13 / 4 / 4 | 8.08333 | 2.13333 | −5.95000 [−8.70000, −4.25000], descriptive |
| Pacific without shared clicks | 93 | 125 / 29 / 19 | 1.86842 | 1.80556 | −0.06287 [−0.64912, +0.51754] |
| Mediterranean without shared clicks | 0 | 0 / 0 / 0 | — | — | — |

In the Pacific primary comparison 829 pairs favored real groupings, 2,513 favored crossing and four tied. Twenty dates favored real groupings, 47 favored crossing and two tied. On 28 April 1987 all four admissible pairs favored crossing, with imbalance 14 versus 2. The largest date, 7 November 2000, contributed 1,440 pairs, and omitting it gives −1.91505. All single-date omissions give −1.99449 to −1.75920 and all single-year omissions give −2.18435 to −1.71456.

All nine Mediterranean primary pairs favored crossing. The four date omissions give −6.60000 to −4.60000, also the range across year omissions. Their small number limits interpretation. For Pacific pairs without shared clicks, 52 favor real groupings and 41 favor crossing. Date omissions range from −0.17747 to +0.04475 and year omissions from −0.15509 to +0.04739. Omitting the date with the most such pairs gives −0.01080. The difference between the primary and restricted panels combines a change in possible configurations with changes in sample composition. Adjacent mark errors remain a plausible explanation.

## Coverage, rights and replay

In Pacific S02, 24,237 rows lost 15,715 by length, seven by date, 251 by missing cell fields, 35 by invalid intervals, 38 as near copies and 659 by rank ties. The remaining 7,532 rows generated 26,307 crossed collisions and 79,272 fixed-position pair exclusions. From Mediterranean S782M, 5,291 rows lost 4,571 by length, two by invalid intervals, three as near copies and one by rank tie, leaving 714. Their pair exclusions were 212 collisions and 1,348 fixed positions. The shared-click check additionally excluded 3,253 of 3,346 Pacific and all nine Mediterranean pairs. Dates may share whales or recording conditions. Pacific group IDs approximate recording sessions. Catalogue types were assigned using coda measurements, and neither source lets this analysis verify callers or separate production from annotation.

Credit Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and the Pacific field and archive teams for the [S02 v2 Pacific CSV](../../SOURCES.md#s02-pacific-codas), with no separate dataset license apparent. Credit Taylor A. Hersh, P. Alexiadou, J. M. Brotons, M. Cerdà, E. Pirotta, A. Frantzis, L. Rendell and the Balearic and Hellenic survey teams for the [S782M Mediterranean CSV](../../SOURCES.md#s782m-mediterranean-dialects), CC BY-SA 4.0. Both input hashes are checked against the plan. Both are reused exploratory archives, and the PR includes scripts and aggregate evidence only.

From the repository root with Python 3.11+, save both source files outside the checkout and substitute their actual paths.

```sh
python -I -X utf8 experiments/interior-break-balance/run.py "<Pacific CSV>" "<Mediterranean CSV>"
python -I -X utf8 experiments/interior-break-balance/check.py "<Pacific CSV>" "<Mediterranean CSV>"
```

The scorer prints both panel decisions and the four summaries above. Add `--dates` for every date score or `--misses "<new local CSV>"` to save all negative and tied pair locators privately. Codex wrote a second analysis that uses exact rational intervals and counts products of rank-pattern frequencies instead of enumerating coda pairs. It matched all row and pair exclusions, per-date counts and scores, and bootstrap intervals. Its first run attempted to average the empty Mediterranean restricted panel. The checker now verifies the zero counts and absence of a score. No eligibility or scoring rule changed.

A fresh comparison needs independent marking of click times and types, verified recording groups and enough movable pairs whose gaps do not share a timestamp.
