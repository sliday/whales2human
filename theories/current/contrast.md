# T-1685 · Do clans keep their calls easy to tell apart?

**Under the original fixed-count shuffle, the nearest same-clan call type was 12% closer than chance** (ratio 0.88, p = .0002). This one-ocean catalogue comparison concerns calls with the same number of clicks. The ratio depends on what the shuffle preserves. It is 1.0353 when calls are shuffled within area, year and click count and used types are recounted, and about 0.91–0.94 when that same shuffle caps eligible types at the observed cell counts. Across-clan uncertainty is substantial. The two approximate 95% intervals were 0.82–0.95 and 0.70–1.10.

2026-12-22 · exploratory, one ocean · @boris-timofeenko · [#1685](https://github.com/DenisSergeevitch/whales2human/pull/1685) · [Plan](../../experiments/contrast/plan.md) frozen in [7f06eb2](https://github.com/boris-timofeenko/whales2human/commit/7f06eb23fa6efc3d1eadda7fd0e124be09fc5b25) before any distance between types of one clan was compared with chance · [Output](../../experiments/contrast/results/)

## Why ask

If different calls do different jobs, a clan should avoid two that sound nearly the same. That is how sound systems of languages behave ([Liljencrants and Lindblom 1972](https://doi.org/10.2307/411991)). If calls are habits that mark who belongs together, a clan may use a heap of similar ones. The plan named both outcomes and one test for them.

## Result

Seven named clans, 88 types of 3 to 10 clicks, 188 pairs of a clan and a type it uses. The distance of two types is the root mean square difference of the logarithms of their gaps. The comparison shuffles who uses what. Each clan keeps the number of types it has, each type the number of clans that use it.

The ranges in brackets are **shuffle bands**: the observed value plus and minus the reach of 95% of the shuffled tables. They show how far chance alone moves the result. They are no confidence intervals for the effect. The plan and the first version of this page called them intervals, which was wrong.

| Distance to the nearest type of the same clan, against chance (shuffle band) | Rhythm and speed | Rhythm alone |
| --- | --- | --- |
| **All calls, planned** | **× 0.88 (0.85 to 0.92), p = .0002** | × 0.86 (0.81 to 0.92), p = .0002 |
| 3 to 5 clicks | × 0.95 (0.91 to 0.98), p = .006 | × 0.93 (0.85 to 1.01), p = .07 |
| 6 to 10 clicks | × 0.81 (0.75 to 0.87), p = .0002 | × 0.80 (0.72 to 0.88), p = .0002 |

| Clan | REG | PO | SH | PALI | SI | RI | FP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Against chance | × 0.53 | × 0.63 | × 0.84 | × 0.94 | × 0.98 | × 1.10 | × 1.12 |

**How unsure is it?** Asked in review by @RenatBogdanov and added after the score. The clan is the unit here, and there are seven. Leaving out one clan at a time gives an approximate 95% confidence interval of × 0.70 to 1.10 if the other clans stay in the shuffle, and of × 0.82 to 0.95 if the whole test is repeated without the clan. The first includes no effect. So p = .0002 says that *these seven* did not pick their types at random. It does not show that an eighth clan would do the same.

**Is the shuffle well mixed?** Four independent chains with 1,000 moves before the first draw and 50 between draws, against 60 and 7 in the first run, give the same × 0.880. Their chance levels lie between −1.1019 and −1.1015 (first run −1.1011), the spread between 0.0205 and 0.0212 (0.0204). The potential scale reduction is 0.9997. In 6,000 draws none is as far from chance, so p = .0002 is the floor of the method. All row and column sums were compared after each saved shuffle and never changed. [Output](../../experiments/contrast/results/chains.txt).

**The clans differ.** Regular and Plus-One are tight, Rapid Increasing and Four-Plus are not. Leaving out any one clan keeps the whole at × 0.87 to 0.90 (p = .001). A second program with all pairs of types, random draws and the median clan gives × 0.88 (p = .017).

## Is it only one broad call cut into pieces?

Types of the catalogue come from a sorting. If a clan makes one loose call and the sorting cuts it into three neighbors, the clan would seem to like neighbors. So we joined types that are close, for the whole ocean, and scored again. This was done after the score.

| Types joined if closer than | Types left | Against chance (shuffle band) |
| --- | ---: | --- |
| Not joined | 88 | × 0.88 |
| 0.20, a quarter of nearest neighbors | 74 | × 0.90 (0.87 to 0.93), p = .0005 |
| 0.30, more than half of them | 60 | × 0.93 (0.90 to 0.96), p = .0005 |
| 0.40, more than three quarters | 46 | × 0.96 (0.93 to 0.99), p = .007 |

It becomes weaker, as any difference does when near things are made one, and it does not go away. **Cuts through one heap do not explain it all.** They may explain a part.

## What it means

- **It is no evidence against meaning.** Similar calls can still do different jobs, by order, by number of clicks or by who makes them. Under the original shuffle, the catalogue does not show rhythms spaced apart as measured by nearest-type distance.
- **It fits calls as a badge.** Researchers named these clans after their ways of clicking long ago ([Rendell and Whitehead 2003](https://doi.org/10.1098/rspb.2002.2239)). That a clan also has a *vocal style*, a manner inside its calls, is a finding of [Leitão and colleagues 2025](https://doi.org/10.7554/elife.96362.3). This page adds a count of whole call types of one length against a chance level, and that it differs from clan to clan.
- **For tests in this project:** include nearby same-clan catalogue types among acoustic comparison candidates. These distances measure acoustic similarity. Listener errors were unobserved.

## What to test next

Another ocean with several clans and one way of sorting, such as the Atlantic from the Azores to Brazil. Frozen prediction: the nearest type of the same clan is closer than chance, below × 0.95, with the same shuffle.

## Area/year conditional follow-up

In [#2313](https://github.com/DenisSergeevitch/whales2human/pull/2313), a frozen follow-up uses the same S02 catalogue and the unordered nearest-type statistic, but conditions clan/type allocation on `(area, year, click count)`. The 22,793-call complete-case panel yields a distance ratio of **1.0353** against conditional chance (20,000 draws, two-sided `p = .00910`, randomization band 0.9750–1.0264), in the contrast direction rather than the original 0.88 style direction. A separate standard-library implementation gives 1.0351 and `p = .00880`; observed score and eligibility counts match exactly.

Omitting FP from the same frozen draws gives 0.9958. The frozen shuffle lets the number of used types vary. The [PR review](https://github.com/DenisSergeevitch/whales2human/pull/2313#pullrequestreview-6489267209) identified this difference as a likely explanation for the opposing ratios. The original T-1685 shuffle preserves both the number of types each clan uses at each click count and the number of clans using each type. The two nulls change both the conditioning on geography and the number of eligible neighbours.

In the 24 December 2026 [post-score cap check](../../experiments/contrast/results/area_year.txt), an uncapped repeat averaged 245.70 eligible clan–type entries versus 194 observed. Capping each clan × click-count cell at its observed number gave **0.9087** for uniform selection and **0.9442** for the most frequent shuffled types. Both stayed below one under every clan omission. The two-sided Monte Carlo tails were .00250 and .00050 across 2,000 draws. The capped panels averaged 184.32 types, because every draw had some cells below the cap. The direction depends on how eligible neighbours enter the comparison. These checks cannot isolate geography or establish a general clan effect. Date-level blocks have no mixed-clan support, and all results reuse the same source and catalogue labels.

[Plan, including its dated pre-score clarification](../../experiments/contrast/area_year_plan.md) · [initial plan commit](https://github.com/SeiOkami/whales2human/commit/16555e9b734a225fd3af067b324b64d8f57027ed) · [pre-score clarification](https://github.com/SeiOkami/whales2human/commit/663ce5adabf932c98b41bf9139b3d20a54f3fe97) · [aggregate output](../../experiments/contrast/results/area_year.txt) · [primary program](../../experiments/contrast/area_year.py) · [independent check](../../experiments/contrast/area_year_check.py).

## Limits

- Seven clans. No claim about clans in general, see above.
- One ocean and one catalogue. The Mediterranean and Dominica have too few clans for this test.
- Clans were defined by the types that groups share. That does not by itself make those types near each other, but the two are not fully independent.
- A clan is seen through 15 to 53 dates. Rare types are missed.
- Within one number of clicks only. A likeness of calls with four and five clicks is not tested.
- S02 has served many other questions here.
