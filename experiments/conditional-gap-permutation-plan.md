# T-1843 · Does within-coda gap-position scaling survive a fixed-composition null?

**Exploratory reanalysis, frozen before this conditional score.** This reuses the S02 Pacific v2 catalogue and all eligible uneven groups from T-1843 / PR #1843. It is not an independent replication.

## Question and closest result

T-1843 reports a positive within-uneven-coda position-scaling coefficient: longer group-mean gaps have larger position-specific RMS timing residuals (`pos_beta = +0.528`, date-bootstrap 95% interval `[+0.451, +0.613]`) across 221 groups, 4,227 calls and 82 dates. Does that statistic exceed what the exact observed gap composition alone can produce when each coda's gaps are reassigned among its positions?

The strongest rival is a compositional result: every coda has a fixed sum of its inter-click intervals, and each observed gap multiset has its own scale and spread. Position association may follow from these constraints, the uneven-group selection rule, and catalogue composition without position-specific timing structure. T-1291's `ICI_last` shuffle already identifies denominator scaling in a different closing-gap statistic. PRs #2018 (log-gap slope across clans/years), #2048 (S01 unit effort/rarefaction), and #2050 (end-of-day G4 missing-type bound) do not test this within-coda positional statistic.

## Data and exact sample

Use [S02](../SOURCES.md#s02-pacific-codas), original Pacific v2 `pacific_coda_data.csv`, pinned SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. The table stays outside Git; no separate dataset licence is identified in the source notes. Preserve the T-1843 loader exactly: valid ISO date, nonempty clan and type, 5–10 clicks, all `nclicks - 1` finite gaps at least 15 ms; remove later rows whose maximum gap difference is at most 2 ms within `(date, clan, nclicks)`; make groups `(date, clan, coda_type, nclicks)` and retain groups with at least 8 calls. For the observed statistic and each null draw, classify groups as uneven when the largest divided by the smallest group-mean gap is at least 1.3, then use only uneven groups. These rules reproduce the published denominator and include the selection step in every permutation.

## Statistic, null and uncertainty

Reproduce T-1843's primary position statistic: within each retained group, make a leave-one-call-out mean gap template by position; scale each call's template to that call's exact total duration; compute position-wise RMS residuals with the original `m/(m-1)` factor; regress log position-wise RMS on log position-wise group-mean gap with a group fixed effect and group call-count weights. The full-data coefficient is the sole primary statistic.

For each of exactly **4,999** draws, seed `random.Random(8201843)` once and, in sorted date/group order and original row order, independently permute the `m` observed gaps within every eligible call without replacement. Rebuild templates, group-mean gaps, uneven selection and the statistic from the permuted data. This preserves every call's exact duration, click count and complete gap multiset, as well as date, clan, type, group size and the original rows. It breaks the allocation of gap values to sequence positions. The positive-tail randomization value is `(1 + count(null_beta >= observed_beta)) / 5,000`; report the null median and 95th percentile as well.

For date uncertainty, reproduce the original 999 date-cluster bootstrap with seed `2026` and percentile indices `int(.025 * n)` and `int(.975 * n)`. Report the interval, all date-level contributions, leave-one-date-out coefficient range, and the largest date's share of the weighted within-group covariance numerator. Do not treat calls or gap positions as independent dates. The randomization value is a conditional test on this reused catalogue, not a population replication.

## Decision and verification

The reported position association survives this null only if the observed coefficient is positive, its date-bootstrap 95% lower endpoint is above zero, and the conditional positive-tail value is at most 0.05. Otherwise the narrow result does not survive or remains unresolved; no altered cutoff or alternative statistic can rescue it. Report all null draws, invalid-statistic draws and date diagnostics.

An identity-order self-check must reproduce the T-1843 point estimate and sample counts before permutations; every permuted call must retain its total and gap multiset. A separate stdlib-only checker will independently reparse the CSV, recompute the coefficient and the frozen seeded null tail, and compare counts and beta values within `1e-8`. Exact commands from the worktree:

```sh
python3 -I experiments/conditional_gap_permutation.py "$D/S02/pacific_coda_data.csv"
python3 -I experiments/conditional_gap_permutation_check.py "$D/S02/pacific_coda_data.csv"
```

No new encounters are reserved. No claim about a biological clock, individual caller, communication or causation follows from catalogue interval order.

## Dated clarification before scoring · 2026-12-23

Coordinator confirmation: retain the permutation re-selection rule above to avoid conditioning on the observed uneven-group selection. First, on the unpermuted rows only, the identity-order path must reproduce T-1843's **221 groups, 4,227 calls, 82 dates and `pos_beta=+0.528`** (within `1e-8` for beta); this is the fixed reference denominator and reproduction check. It is not a new score.

The selected null denominator may vary because every draw repeats the `max(group mean gap) / min(group mean gap) >= 1.3` uneven rule. For all 4,999 draws, report retained uneven groups and calls (minimum, median, maximum), valid-statistic draws and abstentions. A draw abstains only if fewer than 5 dates remain or the specified weighted fixed-effect slope is undefined (zero within-group x variance or no positive position RMS). Compute the one-sided empirical value as `(1 + number of valid null betas >= observed beta) / (1 + number of valid null betas)`; abstentions are not exceedances and do not enter the denominator. If fewer than 4,000 of 4,999 draws yield a finite beta, classify the conditional test as unresolved and report the observed beta and denominator diagnostics without a pass. This rule was fixed before any permutation output.

## Replay command clarification after scoring · 2026-12-23

The Windows `python3.exe` app execution alias in this workspace cannot start. Both complete calculations were run with the installed Python interpreter as `python -I`; the `$D/S02/pacific_coda_data.csv` input layout was also checked with this interpreter. The exact Windows replay commands are therefore `python -I experiments/conditional_gap_permutation.py "$D/S02/pacific_coda_data.csv"` and `python -I experiments/conditional_gap_permutation_check.py "$D/S02/pacific_coda_data.csv"`. On systems where `python3` is the installed interpreter, replace `python` with `python3`. No scientific rule, seed or outcome changed.

## Rounded-reference clarification after scoring · 2026-12-23

The original T-1843 page prints the observed position coefficient rounded to `+0.528`; its independent check accepts a rounded `+0.527` within `0.002`. Therefore the pre-score `1e-8` phrase cannot be checked against an unrounded T-1843 reference value. The present scorer and independent checker independently return `+0.528186444083549` and `+0.5281864440835484` (difference below `1e-15`), respectively, both rounding to the published `+0.528`; both reproduce the published counts and rounded bootstrap interval. This corrects the comparison precision in the record and changes no sample rule, null rule, decision gate, or result.

## Implementation details recorded after review · 2026-12-23

The scorer reads the CSV in file order. Within a date, clan and click count, it drops a call if the largest absolute gap difference from any earlier **retained** call is at most `0.002` seconds. The comparison uses unrounded Python floats without an extra tolerance. The type enters only at the later grouping step. Rounding to a millisecond grid before this comparison can change the cohort.

For each of 999 bootstrap replicates, the scorer draws 82 dates with replacement by calling `rng.randrange(82)` once per draw on the sorted list of dates. It uses one `random.Random(2026)` stream across replicates and carries all selected groups from each drawn date. In the sorted finite results the endpoints use zero-based indices `int(0.025*n)` and `int(0.975*n)`. The null 95th percentile likewise uses `int(0.95*n)` without interpolation. These details document the [existing computation](conditional_gap_permutation.py) following [the recount](https://github.com/DenisSergeevitch/whales2human/pull/2060#pullrequestreview-6479038192). No selection or scoring rule changed.
