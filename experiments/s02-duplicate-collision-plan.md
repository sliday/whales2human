# S02 same-date near-collision rate conditional on form and duration

## Question and closest work

Does S02 contain more same-date pairs of very similar coda interval vectors than would arise from the catalogue's own vectors and date counts, after conditioning on clan, supplied coda form, click count and duration? This is a catalogue collision audit. A near match is not proof that two entries are copies or that either is misannotated.

The closest result is [T-1844 / #1844](../tools/corpus-hygiene.md), which flagged S02 near-duplicates at a 2 ms per-gap tolerance within date, clan and click count, without conditioning on supplied form or duration. [T-1662 / #1662](table-overlap.md) assessed cross-table matches and found no S02 overlap with the other listed tables. This test uses the same S02 v2 observations already examined in those works and is exploratory, not replication. A distinguishing observation is an excess of same-date near-vector pairs against date-label permutations that hold the actual vectors, form, clan, length, duration bin and each panel's date counts fixed.

## Data and rights

Use only Hersh et al. and Pacific survey teams' `pacific_coda_data.csv`, S02 Pacific table version 2, pinned SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` (see [S02 source entry](../SOURCES.md#s02-pacific-codas)). The source ledger reports that no separate dataset license was apparent. Keep the input outside Git and publish derived counts only. The staged file's digest was verified before this plan was written. Its columns contain no observer field, so the test cannot attribute any collision to an observer or measurement process.

## Frozen selection and statistic

Read CSV fields as text and use the original row order as the stable order. Admit rows only when: `date` is a valid ISO calendar date; `clan_name` and `coda_type` are nonempty and not `NA`, `#N/A`, `noise` or `-noise` (case-insensitive after trimming); integer `nclicks` is 3 through 10 inclusive; all `ICI1` through `ICI(nclicks-1)` parse as finite positive decimal values at least 0.015 seconds; and their decimal sum is finite. Ignore `duration` and all location and correlation fields. Preserve source spelling for labels after trimming; do not merge clan or form spellings.

Define each conditioning panel by `(clan_name, coda_type, nclicks, duration_bin)`, where `duration_bin` is the decimal sum of the admitted ICIs rounded to 0.01 seconds, half up. Retain a panel only if it has at least two dates represented and at least one date represented by two or more rows. Across retained panels, require at least five distinct dates that each contribute at least one within-date pair; otherwise report inconclusive without testing.

The unit is an unordered pair of rows. A pair is eligible when both rows share a conditioning panel and date. It is a near-collision when every corresponding ICI differs by at most 0.002 seconds inclusive. The primary rate is near-collision eligible pairs divided by all eligible pairs, pooled over retained panels. Count each pair once. Report numerator, denominator, rate, panel count, qualifying-date count, and per-date numerator and denominator.

## Comparison and decision

For each of 9,999 randomizations, independently within every retained conditioning panel, shuffle the panel's existing date labels across its rows using `random.Random(5601)` and Python's `shuffle`, preserving the panel's vectors and date counts. Sort panel keys lexicographically; rows within each panel follow source order; process panels in that order for each draw. Recompute the same-date eligible and near-collision pair rate. This null preserves all observed coda vectors, clan/form/length and 0.01-second duration bins, plus the number of rows from each date in each panel. Compare observed rate minus the mean randomized rate. Report one-sided randomization `p = (1 + count(null_rate >= observed_rate)) / 10000`, all-null minimum/median/maximum, and the difference after omitting each date (recomputing the observed rate and the randomization null with the same seed and draw count on the remaining rows).

An observed rate no greater than the null mean is an adverse result: there is no evidence of excess within-date near-collisions under this comparison. If the observed rate exceeds the null mean, report the descriptive excess and its dependence on dates; do not call pairs true duplicates, assign an observer cause, or infer recording error. This is a reused single catalogue with no independent source truth. The test stops as inconclusive if the support gate fails or input hash/required fields differ.

## Replay and verification

Planned command after implementation:

```sh
python -I experiments/s02_duplicate_collision.py "$D/S02/pacific_coda_data.csv" --permutations 9999 --seed 5601
python -I experiments/s02_duplicate_collision_check.py "$D/S02/pacific_coda_data.csv" --permutations 9999 --seed 5601
```

Both programs verify the pinned SHA before parsing. The checker independently parses decimals, rebuilds panels and pair counts, and verifies the observed rate and permutation summary. It also reports exclusions by reason and all supported date-level counts. At the original plan freeze no scored output had been inspected; all four implementation notes below were recorded before the first complete scoring run.

## Dated implementation note — 2026-12-23, before scoring

The first execution was interrupted before any output was observed because it needlessly shuffled panels with no pair of near-matching vectors. The implementation may skip those shuffles: their denominator contribution is fixed by the preserved panel date counts, and they can never contribute to the null numerator. Retain every eligible panel in the denominator and apply the same date-label permutation distribution to each panel that contains at least one near-vector pair. The seed, 9,999 draws, statistic, eligibility, and decision rules are unchanged; this removes random work that cannot affect the comparison.

A second pre-output interruption found that leave-one-date checks rebuilt near-vector pairs from all rows each time. Implementations may cache the complete within-panel candidate near-pair list once and filter cached pairs after removing a date. This is the same pair predicate and yields the same per-omission numerator and denominator.

A third pre-output interruption found the cached all-pairs construction still too slow. Implementations may sort each panel by its widest-range ICI coordinate and stop scanning forward once the coordinate difference exceeds 0.002 seconds; all remaining coordinates still use the unchanged inclusive 0.002-second test. This exact range bound only omits pairs that cannot qualify and does not change the candidate set.

A fourth pre-output interruption found that repeating 9,999 randomizations for every leave-one-date sensitivity was computationally excessive. Keep the full 9,999-draw randomization for the primary statistic and one-sided p-value. For each leave-one-date-out sensitivity, compute the exact null mean: in each retained panel with `N` rows and date counts `c_d`, every near-vector pair has probability `q = sum_d(c_d(c_d−1)) / (N(N−1))` of receiving the same permuted date; sum `q` over candidate near-pairs in the panel, then divide the pooled expected count by the pooled same-date eligible-pair denominator. This is the exact mean under the frozen panel-wise date-label permutation, with no Monte Carlo error, and preserves the date-influence question.

## Post-hoc review sensitivities — 2026-12-23

The primary code omits panels with no candidate near-vector pair from random-number consumption because those panels can never affect the null numerator; they remain in the fixed denominator. The exact seeded draw order is: instantiate one `random.Random(5601)` once; for each draw in order 1 through 9,999, iterate only panels with at least one near-vector pair in lexicographic `(clan_name, coda_type, nclicks, duration_bin)` order, make one `shuffle` call per panel on its original-source-order date-label list, and carry the generator state into the next panel and draw. The independent implementation follows this draw order.

After the primary score, a precision sensitivity split admitted rows into a class by the maximum number of printed decimal places among that row's included ICI strings (`<=3` vs `>3`; trailing zeros count). Add the class to the conditioning panel key and rerun the same 2 ms per-gap statistic and class-specific date-label permutation (9,999 draws, seed 5601), with the same selection and panel support rules. This post-hoc sensitivity does not change the frozen primary or imply that decimal places equal measurement accuracy. The S02 date string is retained as the grouping key; `loc` is deliberately not a primary key. A locator audit checks whether a date/panel spans multiple `loc` values.
