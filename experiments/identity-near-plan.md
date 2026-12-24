# Plan: do sperm whale clans avoid a neighbour's identity codas where they meet?

Prepared with Claude Code (Claude Opus 5.6) · exploratory · public data · committed before the real scores

Hersh and colleagues (2022, *PNAS*, [doi:10.1073/pnas.2201692119](https://doi.org/10.1073/pnas.2201692119)) call the identity codas of seven Pacific clans symbolic markers.
Their evidence: clans that share more space use each other's identity codas less (Mantel *r* = −.499, one-sided *p* about .04), while other codas show no such link (*r* = −.076, *p* = .41).
They add that clans "make other clans' identity codas less frequently in areas of higher spatial overlap".

**What may have been missed**

1. That sentence is about areas, but the test compares whole clans. *Within* a clan, are a neighbour's identity codas rarer at the places near that neighbour? We found no such comparison in the paper's main text.
2. "Identity yes, other codas no" rests on one test below .05 and one above. The difference between the two links was not tested.

**What we knew before.** The four published numbers. From the reading check: the authors' own table returns them exactly, and the final coda labels in the CSV instead of the authors' summed type
probabilities give *r* = −.453, one-sided *p* = .056. We had not computed anything within clans, the difference between the links, or two-sided values. No earlier test was found in this
repository or its pull requests (searched for symbolic marking, identity codas, Hersh with clan, Mantel).

## Test A (main): the places themselves

- [S02](../SOURCES.md#s02-pacific-codas) version 2, 191 repertoires of seven clans. The 32 identity types follow the archive's rule. Near means within 1,000 km of a repertoire of the other clan, as in the paper.
- For each ordered pair of clans A and B: the share of A's typed codas that are B's identity types, averaged per repertoire and then per place. Compare A's places near B with A's places far from B.
  A pair needs one near and two far places. 24 pairs qualify. Average over pairs.
- Null: deal the neighbourhoods out among the places of each clan, 100,000 times.
- **Supports the claim:** fewer nearby, one-sided *p* ≤ .05. **Goes against it:** more nearby, one-sided *p* ≤ .05. **Otherwise unresolved.**
- Second reading of "more marked": is the clan's *own* identity share higher near another clan? Reported, not decisive.

## Test B: is the link special to identity codas?

- The authors' own 21 similarities per coda kind and mean overlap, from `Figure4_Data.RData`. Statistic: *r* for identity codas minus *r* for other codas. Relabel the seven clans in all 5,040 ways, the same way for both.
- **Special:** one-sided *p* ≤ .05. Otherwise the contrast is not shown.
- Also reported: the exact one- and two-sided *p* of the published link, the smaller and larger overlap of each pair instead of the mean, and each clan left out.

## Checks run before the real scores

| Planted | Found |
| --- | --- |
| A: no avoidance, real spread between places | 5% of 300 worlds |
| A: no avoidance, usage drifting smoothly over 3,000 km | 6% |
| A: neighbour's marks used 25, 50, 75% less nearby | 27, 59, 100% (50% with drift: 47%) |
| B: no link in either kind | 6% of 400 worlds |
| B: link in identity codas only, 0.5, 1 and 2 sd | 28, 59, 92% |

**Test A sees strong avoidance and often misses a halving.** Test B misses modest differences.

## Limits fixed in advance

- Clans were defined from the same codas. A repertoire full of B's identity codas would have been called B, near or far.
- Recordings near B may contain a few whales of B, which would raise B's codas nearby and hide avoidance.
- Places were recorded in different years. PO has two places, all near others, and cannot enter test A as the first clan.
- An unresolved result does not show that identity codas are not markers.

## Revisions

- **22 December 2026, after review.** "The 32 identity types follow the archive's rule" is not exact. On the public labels 26 meet it. Six (48, 82, 79, 96, 108, 313) were added so that types and codas per clan match Table S1 of Leitão et al. The scorer said so in a comment, the plan did not. The page gives the result without them. The plan, the scorer and the main result are unchanged.
- The power of test A in steps of drop, and the result with every repertoire counted once, were also added after the score.
