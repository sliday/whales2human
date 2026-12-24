# T-1479 G4 missing-type bound

Follow-up to [T-1479 / #1479](https://github.com/DenisSergeevitch/whales2human/pull/1479), examined in [#2050](https://github.com/DenisSergeevitch/whales2human/pull/2050). The [plan](plan.md) was frozen at `832273b3e3909895bdc9e66c5f3040eaa323ea3c` before this score. This is a descriptive robustness audit on previously examined S02 v2 dates, not a replication.

## Result

Across the same **196 date groups**, canonical G4 (the last five adjacent transitions minus the interior transition rate) is **+0.07099** when every omitted call has a unique type. The exact finite bound over all assignments of new types that preserve click count is **+0.06243 to +0.07915**. Of 112 adjacent pairs of untyped calls with the same positive integer click count, the lower-bound completion makes 92 pairs equal and the upper-bound completion makes 8 equal; the remaining eligible pairs have zero coefficient. The exact mean over all cyclic turns is zero because G4's positive and negative transition weights sum to zero for every date. The bound is strictly positive: no allowed completion erases the descriptive excess. This does not show that the assigned types are true, or identify whales, responses, or a cause. Adjacent pairs are dependent, and dates are not established independent whales. The signal still has the original alternatives: fewer callers near the end or a recorder that stops during a run.

The original single-bucket treatment of all missing types gives **+0.06595**, close to the published sampled-turn **+0.066**. Its cross-count bucket is not part of the admissible bound; it is printed as a reproduction check only. An independently written checker reproduces the date count, all four contrasts and the 112 eligible edges; it uses NumPy only to repeat the frozen random order screen, with separate standard-library score arithmetic. Exhaustive tiny partition checks match the sign-selected extrema.

## Replay

The pinned input is S02 v2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. It remains outside the checkout. The source ledger has no separate dataset license; only code and aggregate summaries are published.

```sh
python -I experiments/greeting/g4-label-bound/score.py "$D/S02/pacific_coda_data.csv"
python -I experiments/greeting/g4-label-bound/check.py "$D/S02/pacific_coda_data.csv"
```

Expected output includes `dates=196`, `g4_adversarial_lower=0.062429829`, `g4_adversarial_upper=0.079151108`, `eligible_unknown_same_count_adjacencies=112`, and an independent `tiny_partition_check=passed`.

## Exact-expected order-screen sensitivity · 2026-12-23

The frozen primary selection estimates the random-permutation descending-step rate with 100 permutations per date and NumPy seed 0. Because dates near the sorting threshold can change the scored set, we also replaced only that screen with its exact expectation: for a date with `n` counts, the expected descending fraction is the number of ordered unequal-index pairs `(i,j)` with `nclicks[i] > nclicks[j]`, divided by `n(n−1)`. The unchanged retention condition is observed descending steps `< 0.5 × expected descending steps` means exclude; equality is retained. The rest of the rule and the bound are unchanged.

The exact screen retains **197 dates**. `NRU2001-02-09` has 6 observed descending steps and 12 expected, exactly meeting the half-expectation cutoff; the strict `<` exclusion rule retains it. The exact-screen unique-new-type G4 is **+0.072512923**, with bounds **+0.063998350 to +0.080634750**. The lower bound remains positive. A second program reproduced the 197 dates, threshold tie, all contrasts and the same 112 eligible edges; its exhaustive tiny partition check passed. This sensitivity does not replace the frozen seeded primary.

```sh
python -I experiments/greeting/g4-label-bound/score.py "$D/S02/pacific_coda_data.csv" --exact-screen
python -I experiments/greeting/g4-label-bound/check.py "$D/S02/pacific_coda_data.csv" --exact-screen
```
