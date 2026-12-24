# T-2076 · Catalogue sharing and acoustic overlap between Dominica units

**Shared coda labels did not predict closer four-gap profiles across unit pairs in this reused catalogue.** Across 10 EC1 units, the 45-pair Spearman association between type-set Jaccard and negative scaled distance between four median log-ICI values was `−0.07041059`. The date-preserving null gave one-sided `p = 1.0000` (`9,999/9,999` null values at least as large; null median `0.16697`, 2.5th–97.5th percentiles `−0.04218` to `0.18200`). The frozen positive association criterion failed.

2026-12-23 · exploratory reused archive · @SeiOkami · [#2076](https://github.com/DenisSergeevitch/whales2human/pull/2076) · [Plan](../../experiments/between-unit-overlap-plan.md) frozen in `b60bf8073cc37e189c06819a5d9369de920e0a43` before scoring. Source: Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues), pinned `DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.

The eligible archive has 5,467 five-click codas from 10 EC1 units over 86 normalized dates in 2005–2016. Of these, 2,841 are from 2014–2016. The null shuffled unit labels within date and preserved each unit's date-specific call count. Only nine dates could change (eight with two eligible units and one with three), covering 1,166 rows across nine units. The other 77 dates stayed fixed. March 19 and March 31, 2015, supply 722 of the 1,166 movable rows (191 and 531). Each mixable date was redrawn if the permutation left its assignments unchanged. This limited date support makes the result exploratory. The strongest label-overlap pairs (including U–V and J–V, both Jaccard 1.0) do not establish generally close interval profiles.

The independent checker used a separate implementation and a different fixed random seed: it reproduced `rho = −0.07041059` and `p = 1.0000` (`9,999/9,999`). The [small pair table](../../experiments/between-unit-overlap-pairs.csv) is committed; the full null draws can be written to an external private directory with the command in [experiments/README.md](../../experiments/README.md#t-2076-between-unit-catalogue-and-acoustic-overlap). The default replay prints its summary without changing files. No discovery changed. This is not an identity, reception, transmission or biological replication result. `CodaType` and ICI both describe acoustics, unit labels are retrospective, and most dates cannot contribute to the permutation contrast.

## Review sensitivities

2026-12-24 · [Review 6488426324](https://github.com/DenisSergeevitch/whales2human/pull/2076#pullrequestreview-6488426324). No repeated catalogue IDs were found under the frozen rule. Unique `codaNUM2018` does not rule out a second tag's annotation of the same call. A post-score screen flagged same-date cross-unit pairs when all four raw gaps differed by at most 2 ms. It found 170 candidate pairs, 159 on March 31 and 11 on March 19, including the pair with IDs 6969 and 7268. Removing both endpoints of every candidate pair removed 336 unique rows. These near-matches alone cannot establish which pairs are copies.

The second post-score check removes the six [already-scored later dates](../../experiments/README.md#which-recordings-count) from the original sample. In date order these contribute 210, 35 and 184 rows on 2015-04-01, 2015-04-07 and 2015-04-10, and 28, 176 and 31 on 2016-04-24, 2016-05-12 and 2016-05-13. Each omission was run separately, with scaling and the date-preserving null refit on the retained rows.

| Input | Rows | Dates | Mixable dates | Movable rows | Spearman rho | One-sided p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen primary | 5,467 | 86 | 9 | 1,166 | −0.07041059 | 1.0000 |
| Omit candidate-copy rows | 5,131 | 86 | 9 | 830 | −0.07027387 | 1.0000 |
| Omit six reused dates | 4,803 | 80 | 9 | 1,166 | +0.04210963 | 0.7444 |

All three samples have 10 units and 45 pairs. Omitting the six reused dates switches the sign. None of the three one-sided tests meets the frozen threshold. The original negative point estimate is sensitive to sample composition.

### Leave-one-unit-out scores

Exclude pairs containing the named unit, then rank the remaining pairs again. The frozen row-level scaling is held fixed within each input. Omitting S also changes the sign of the primary score.

| Omitted unit | Primary rho | Omit candidate copies | Omit six reused dates |
| --- | ---: | ---: | ---: |
| A | −0.158100 | −0.154361 | −0.074777 |
| D | −0.158840 | −0.151993 | −0.136383 |
| F | −0.166112 | −0.166112 | −0.052611 |
| J | −0.016846 | −0.018985 | +0.047864 |
| N | −0.053713 | −0.053044 | +0.017547 |
| R | −0.093496 | −0.102471 | +0.090282 |
| S | +0.004011 | +0.004278 | +0.047596 |
| T | −0.012033 | −0.004813 | +0.271941 |
| U | −0.027274 | −0.034227 | +0.038505 |
| V | −0.031553 | −0.031285 | +0.137174 |

The independent recount uses exact fractions for the 2 ms bound and matches all three observed scores, the coverage counts and all leave-one-unit values. With its separate permutation stream the two omission p-values are 1.0000 and 0.7399. See the [replay commands](../../experiments/README.md#t-2076-between-unit-catalogue-and-acoustic-overlap). No source rows are redistributed.

## Next decisive test

Use a recording collection with many dates on which multiple independently assigned units are observed, and evaluate the same frozen pairwise contrast on new dates.
