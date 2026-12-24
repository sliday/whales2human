# Galápagos short codas under bounded date reweighting

2026-12-24 · T-201 follow-up · @SeiOkami with OpenAI Codex · [PR #2516](https://github.com/DenisSergeevitch/whales2human/pull/2516) · [Frozen plan](galapagos-date-weight-plan.md)

The share of annotated codas with at most five clicks was **69.92% in 2023 and 47.84% in the frozen 103-date historical subset** when each recording date counted equally. Within half to twice the equal-date weight, the worst-case difference was **+1.84 percentage points** on that subset, with a tipping multiplier of **2.1363**. The twofold conclusion reversed when 1987 was omitted, and its resampling interval crossed zero. A [post-review check on the full historical archive](#post-review-historical-coverage) gave **−0.05 points** at twofold weights and a tipping multiplier of **1.9964**.

## Comparison

[T-201 / #201](https://github.com/DenisSergeevitch/whales2human/pull/201), led by @Serouce, reported 480/687 short codas in 2023 versus 5,008/10,959 in the full historical collection. We used Gašper Beguš's [S03 Galápagos codas](../SOURCES.md#s03-galapagos-codas) from 2023 and the published [GAL-SST date histograms](galapagos-ocean/data/codas.csv) derived by @yes-i-like-pina-coladas and collaborators from Hersh et al.'s [S02 Pacific codas](../SOURCES.md#s02-pacific-codas) v2. The histograms cover 103 dates from 1985 to 2014. The GAL-SST preparation excluded 361 historical annotations counted in #201, including the 1978 date, a conflicting year label and records with no clan assignment. The same subset is used for all comparisons in the table. The analysis used all eligible S03 rows. Both archives were previously used. The files match the plan digests. No separate S03 dataset license was identified. We publish aggregate results and code.

| Weighting | S03, 23 dates | Historical subset, 103 dates | Difference (percentage points) |
| --- | ---: | ---: | ---: |
| Each coda equally | 69.87% (480/687) | 45.88% (4,862/10,598) | +23.99 |
| Each date equally | 69.92% | 47.84% | +22.08 |
| Most favorable to erasing the difference within twofold weights | 61.59% | 59.75% | +1.84 |

At multiplier \(R\), each of an archive's \(D\) date weights can range from \(1/(RD)\) to \(R/D\), with all weights summing to one. To minimize the contrast, place the available weight on the 2023 dates with the lowest short-coda shares and the historical dates with the highest shares first. Any other feasible assignment can move weight from a less favorable date to a more favorable one until a bound is reached. This gives a sharp range for a change in the representation of dates while keeping their observed shares fixed. The calculation brackets the crossing between **2.13627243 and 2.13627339** (rounded outward).

## Sensitivity

- With each of the 23 modern dates dropped in turn, the twofold gap ranged from **+0.95 to +3.90 points** and the tipping multiplier ranged from **2.070 to 2.320**. Dropping historical survey years gave **−0.40 to +4.07 points** and **1.972 to 2.297**. Only omission of 1987 let a multiplier of two erase the difference.
- In 2,000 resamples of modern dates and historical year blocks, the central 95% ranges were **+12.57 to +30.78 points** for equal date weights and **−6.55 to +12.03 points** at the twofold bound. The latter direction depends on which dates and historical years are represented.
- Reassigning only the 23 recorded modern date loads among the 23 modern date shares gave **67.15% to 72.60%**, above the historical equal-date share of 47.84% throughout. Starting from equal modern date weights, the tipping multiplier was **12.787** against #201's fixed full-history pooled share (5,008/10,959) and **1.192** against its rounded **67.70%** maximum pooled-clan share. The latter comparison is more sensitive to weighting.

The weights are a sensitivity scenario. Observation times, detection of entirely missed codas and differences in annotation within a date remain unmeasured. The dates need not represent independent whales or social groups. A direct test requires documented recording effort and independent coda marking on comparable Galápagos recordings.

## Post-review historical coverage

24 December 2026. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2516#pullrequestreview-6490285577) found that the twofold conclusion changes when the 361 historical annotations outside the GAL-SST subset are restored. We independently rebuilt the historical date counts from the pinned S02 v2 CSV. For the full roster, take all `loc=GAL` annotations with a nonempty interval vector, use the CSV calendar date and count one plus the number of intervals after stripping trailing zeros as in #201. The intermediate roster restores the 306 annotations lacking a clan label and retains the GAL-SST year consistency and 1982-or-later screens. Restoring the remaining 55 rows adds 54 from the 1978 date and the single conflicting-year row, grouped by its reported date. The rebuilt frozen counts agree on every date with the tracked histograms.

| Historical roster | Short / total | Dates | Equal-date gap (points) | Worst-case twofold gap (points) | Tipping multiplier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen GAL-SST subset | 4,862/10,598 | 103 | +22.08 | +1.84 | 2.1363 |
| Restore the rows without clan labels | 4,988/10,904 | 121 | +21.02 | −0.44 | 1.9711 |
| Full #201 Galápagos archive | 5,008/10,959 | 123 | +21.51 | −0.05 | 1.9964 |
| Restored missing-clan rows, excluding one-annotation dates | 4,987/10,903 | 120 | +21.44 | +0.23 | 2.0153 |
| Full #201 archive, excluding one-annotation dates | 5,007/10,957 | 121 | +21.54 | +0.34 | 2.0230 |

Adding the dates with no clan assignments lifts the maximum historical share under the same weight bounds from 59.75% to 62.02%, above the unchanged modern minimum of 61.59%. The maximum is 61.64% with the full historical roster. The rule weights a date's observed share independently of how many annotations it contains, so a date represented by only one coda can take the same maximum weight as a well-sampled date. Removing the singleton date 2000-05-04 from the intermediate roster, and both singleton dates from the full roster, moves the bounds back across zero. These post hoc comparisons show how the twofold verdict depends on historical coverage and very sparse dates. Equal-date gaps remain above 21 points in every comparison. The original positive bound applies to its 103-date subset only.

Reproduce the added comparison with the original S03 CSV and pinned S02 v2 `pacific_coda_data.csv` (SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`). The script verifies the frozen date counts, applies the same weight bounds with a closed-form rank calculation, and prints each gap and a tipping bracket. No date was reserved for this diagnostic.

```sh
python -I -X utf8 experiments/galapagos_date_weight_full.py --galapagos /path/to/codasp.galapagos.20260423.csv --pacific /path/to/pacific_coda_data.csv
```

## Reproduce the frozen subset

Use Python 3.11 or later and retrieve the pinned S03 CSV from the source ledger. Supply it explicitly and run from the repository root. The historical histograms are already tracked. The scorer prints exact fractions for the reported estimates. The checker reads both files independently and verifies the bounds using the number of fully weighted dates and at most one partially weighted date. It also reproduces the deletion ranges and both resampling intervals.

```sh
python -I -X utf8 experiments/galapagos_date_weight.py --galapagos /path/to/codasp.galapagos.20260423.csv
python -I -X utf8 experiments/galapagos_date_weight_check.py --galapagos /path/to/codasp.galapagos.20260423.csv
```

Expect `twofold_can_erase` to be `false`, a tipping bracket of approximately 2.136273, and `OK: independent date recount, bounds, deletions and resampling agree` from the check.
