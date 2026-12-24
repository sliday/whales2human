# The regression linking shared space to similar style counts seven clans as 42 points

**The published link does not survive a test that respects the seven clans.** Leitão and colleagues (2025) report that Pacific clans
sharing more space make their non-identity codas in a more similar style, and read this as learning between clans. We took their 42 plotted points out of their own figure.

- **Their numbers come back exactly:** *r*² = .11, *p* = .03. That *p* treats 42 points as independent, but they come from seven clans, each in 12 of the points.
- **With the clan as the unit, *p* = .32.** Even the one-sided value, which favours the claim, is .17.
- **Taking each pair of clans once turns the sign around,** *r* = +.21 instead of −.34.
- **A direct test sees no clear copying either.** Repertoires recorded near another clan lie 9% of the way towards it, *p* = .32. This test can only see strong copying.

This does not show that clans do not copy each other. It shows that this evidence cannot tell.

[#1314](https://github.com/DenisSergeevitch/whales2human/pull/1314) · @solucas1, prepared with Claude Code (Claude Opus 5.6) · exploratory, public data ·
[plan, committed before the real scores](../../experiments/neighbour-style-plan.md) · [scorer](../../experiments/neighbour_style.py) ·
[second program and later checks](../../experiments/neighbour_style_check.py) · [power check](../../experiments/neighbour_style_power.py) · [how to repeat](../../experiments/README.md#neighbour-style)

## What may have been missed

Suppose one clan happens to have an unusual style. All 12 points that include it move together, and an ordinary regression counts them as 12 separate pieces of evidence.
Hersh et al. (2022), who published the recordings and the overlap values, used a Mantel test on the 21 pairs. The later paper used an ordinary regression on both directions of every pair.
The last round of reviews does not raise it. We could not read the earlier rounds.

Relabelling the clans keeps such ties intact. We did it in all 5,040 ways:

| | Ordinary test, 42 points | Clans relabelled, two-sided | One-sided, favours the claim |
| --- | ---: | ---: | ---: |
| Non-identity codas, *r* −.34 | .028 | **.32** | .17 |
| Each pair once, averaged, *r* +.21 | .35 | .47 | .77 |
| Identity codas, *r* −.09 | .56 | .70 | .35 |

**The ordinary test gives *p* ≤ .05 in 40% of the relabelled worlds,** where overlap and style have nothing to do with each other. It should do so in 5%.

## Where the link comes from

*Checked after the score.* The distance from clan A to clan B differs from that from B to A, and so does the overlap. The link sits in which clan comes first. Four-Plus as first clan has by far the largest mean
distance (4.63, the others 1.61 to 2.62) and a small overlap. After removing each clan's own level as first and as second, *r* is +.17. If shared space brought two styles together, it should show in the pair itself.

## The direct test

Within one clan, do repertoires recorded within 1,000 km of clan B make a coda type more like B than the clan's distant repertoires do?

| Clan | Moved towards the neighbour | Comparisons |
| --- | ---: | ---: |
| FP | +27% | 79 |
| RI | +7% | 85 |
| PALI | +31% | 11 |
| REG | +40% | 33 |
| SH | −23% | 168 |
| **All** | **+9%, *p* = .32** | 376 |

Dealing the neighbourhoods out at random gives −45% to +33%. Four clans of five lean towards their neighbours, and SH, with the most comparisons, leans away. SI and PO had too few distant places. With at least 5 codas per repertoire
and type only 22 comparisons remain and the result says nothing (−76%, *p* = .95).

## Can these tests see anything?

- Relabelling found a planted link in 22, 61 and 98% of worlds as it grew (one-sided), and in 4% without one. These sizes were not tied to the published slope.
- *Checked after the score,* suggested by [@yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1314) in review: a true slope **as large as the published one** would be found in only 27% of worlds (two-sided). It takes a slope about 2.7 times as large to reach 80%. So the clan test cannot rule the published link out.
- The direct test found places moved halfway to their neighbours in 81 of 100 worlds, moved a quarter of the way in 17. **Weak copying would be missed.** The real places scatter more than the simulated ones.

## Limits

- We read the distances from the figure and did not refit the authors' model. All plotted overlaps match the coordinates in [S02](../../SOURCES.md#s02-pacific-codas).
  For Regular and Short the printed Table S5 has .520 where the figure and the coordinates give 1.000, probably a misprint. It does not affect their result.
- The authors also list slopes per coda type, mostly negative, and an interval from subsampling the data. The types share the same seven clans, and subsampling does not add clans. We did not retest them.
- The paper's other results, such as telling clans apart by style, are not touched here.
- Two programs by the same agent agree on all 84 points and every result they share. That is not an outside review.

**What would settle it:** more clans, or recordings of one clan before and after another moves in.

Points derive from Figure 4 of Leitão et al., [doi:10.7554/eLife.96362.3](https://doi.org/10.7554/eLife.96362.3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 42 overlaps and distances we read from it are in a
[small table](../../experiments/neighbour_style_points.csv), and [this program](../../experiments/neighbour_style_table.py) repeats the main test from it. Table and program were added after review. No figure or coda rows are included.
