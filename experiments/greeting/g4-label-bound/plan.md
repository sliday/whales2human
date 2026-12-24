# Plan · Can omitted Pacific types erase the G4 end-repeat excess?

Frozen before this bound is computed. Slot 73, @SeiOkami with Codex. This is an exploratory robustness audit of [T-1479 / #1479](https://github.com/DenisSergeevitch/whales2human/pull/1479), whose G4 statistic showed more repeated adjacent catalogue types in the last five transitions than in the middle of a Pacific date (published contrast +0.066, 196 dates, cyclic-turn p = 0.0004). The closest follow-up, [#1664](https://github.com/DenisSergeevitch/whales2human/pull/1664), changed treatment of untyped rows for end-call typicality, not G4. This test asks whether any type completion consistent with click counts can erase or reverse G4. It cannot establish which type any omitted call has.

## Input, rights and sample

Use only the already examined S02 v2 `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, held outside the public tree. The source ledger notes no separate dataset license; publish code and aggregate bounds only, no raw rows, coordinates, or row locators. Reuse exactly the S02 selection in `experiments/greeting/score.py`: valid 10-character date, parse the trailing integer of `coda_number`, group by `loc + date`, stable-sort by that integer, keep groups with at least 20 rows, and exclude the same order-sorted groups using 100 permutations of `nclicks`, the existing half-null descending-step rule and NumPy generator seed 0. Preserve all selected rows in the denominator, including untyped or count-missing rows. The expected sample is the already published 196 date groups; report any mismatch and stop for an input/selection discrepancy.

## Statistic and adversarial labels

For a date of length `n`, let `same[i]` indicate equality of the catalogue labels on calls `i` and `i+1` (`i=0..n-2`). G4 is `mean(same[-5:]) - mean(same[6:-6])`: the last five observed adjacent transitions minus the interior transitions, exactly as `score.py::four`. Its turn baseline is the exact arithmetic mean of that G4 over all `n` cyclic rotations of the ordered labels; this equals the expectation of a uniformly random turn and avoids Monte Carlo noise. The primary quantity is the equal-date mean of observed G4 minus its exact turn baseline.

Keep every present `coda_type` fixed. For a missing type with a positive integral `nclicks`, allow an arbitrary new, previously unobserved type, shared or distinct with any other missing call only when click count is identical. Do not merge it with a named type or a different click count. Allow labels to vary by date, the most adversarial interpretation of unresolved forms. A row with missing/non-integral click count stays in all denominators and gets its own unique new label, since no same-count match can be asserted. No row is dropped for missing type or count after date/position parsing. Missing markers follow the input reader's standard NA parsing.

The score is linear in adjacent-equality indicators. For each adjacent pair of missing calls with the same count, derive its coefficient in the primary quantity across the observed ordering and all cyclic rotations. Every desired subset of these equalities is realizable by splitting the linear within-date sequence into consecutive label runs, so the exact lower bound includes every negative coefficient and excludes every positive one; the upper bound does the converse. Other edges remain fixed. Exhaustively enumerate all set partitions on tiny sequences (lengths 2–7, all missing/known patterns, counts 2–3) to verify that the coefficient bound equals brute-force extrema. Also independently recompute sample, base score and bounds in a separate standard-library checker.

## Decision and replay

Report the finite deterministic lower/upper bound and compare it with zero. If the lower bound is positive, these allowed omissions cannot erase the descriptive G4 excess. If the interval includes or crosses zero, some allowed completion can erase or reverse it; that is possibility, not evidence that such labels are true. No significance claim, biological replication, caller identity, or behavioral interpretation follows. Adjacent transitions are dependent; date is the equal-weight unit, and dates are not established independent whales. All choices are frozen; no threshold search or new held-out sample is planned.

Replay after implementation, from the project root with `$D` pointing to the external input directory:

```sh
python -I experiments/greeting/g4-label-bound/score.py "$D/S02/pacific_coda_data.csv"
python -I experiments/greeting/g4-label-bound/check.py "$D/S02/pacific_coda_data.csv"
```
