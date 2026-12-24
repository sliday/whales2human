# T-1805 local repertoire follow-up

[Parent result: T-1805](../../theories/current/call-entropy.md) · [Draft #2315](https://github.com/DenisSergeevitch/whales2human/pull/2315)

This exploratory follow-up asks whether the previous distinct supplied type improves next-distinct-type prediction beyond a trailing 10-type local-frequency baseline. The primary score is the date-balanced log-loss gain of `P1` over `P0`. Because the target is constrained to differ from its predecessor and the transition model has a clan prior, a positive primary score is insufficient. The required fair score removes the predecessor from both supports, renormalizes, and compares the same local mix with predecessor-conditioned transitions (`Rtrans`) against predecessor-independent smoothed clan target frequencies (`Rclan`) learned from the same training rows.

## Input, credit and limits

Use Hersh, Gero, Rendell, Cantor, Weilgart and colleagues' S02 Pacific v2 `pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Source metadata points to OSF v2 and says no separate dataset license was apparent. No source rows are included. Streams are keyed by date, clan, `grpvar` and catalogue prefix. The suffix is treated only as catalogue order; there is no independent recording map or caller identity. Results concern the supplied labels in catalogue order, not acoustic chronology or whale grammar.

The first plan was committed before scoring at [`11af767`](https://github.com/SeiOkami/whales2human/commit/11af76757fac551b5fe2e19bc7ee99582f1f9a8f). A pre-score clarification at [`41124ac`](https://github.com/SeiOkami/whales2human/commit/41124ac7205373d1f111af9760a304478ce4b719) retained the original score and added the required fair comparison and its decision gate. The table is heavily reused; this is exploratory, not replication on independent recordings.

## Reproduce

Run from the repository root with Python 3.11.9 and NumPy 1.26.4. The CSV input stays outside the public tree. The first command writes aggregate JSON and date-level scores under `results/`; the second independently recounts target formation and both comparisons and checks the summary. Add `--misses ../private/misses.csv` to the first command only when explicitly saving negative per-transition log-gain contributions for private review.

```sh
python -I experiments/call-entropy-local/run.py PATH_TO_S02_V2.csv
python -I experiments/call-entropy-local/check.py PATH_TO_S02_V2.csv
```

## Result

The frozen eligibility floor was met: **9,651 transitions on 184 dates and 185 streams**, from all seven clans (13–49 scored dates per clan). The primary `P1` versus `P0` gain was **+0.25043 bits per transition** (date-bootstrap 95% interval **[+0.19378, +0.30692]**); omitting the largest date, 2000-04-09, gave **+0.24615**. This apparent gain does not establish predecessor-specific information.

An independent recount caught an initial implementation omission: the training type vocabulary left out other-date labels from dates with no scoreable 10-item history. The scorer was corrected to use all eligible other-date labels as specified by the plan; the scoring rule and exclusions did not change.

On the required support-removed comparison, `Rtrans` versus `Rclan` was **−0.28591 bits per transition** (95% interval **[−0.32494, −0.24802]**); omitting 2000-04-09 gave **−0.28949**. The transition-specific mixture lost on 5,911 of 9,651 individual transitions. The frozen gate therefore failed for the registered transition estimator. The primary gain is descriptive and is consistent with the known non-repeat constraint and differing prior information.

`results/date_scores.csv` contains all 184 per-date gains; `results/summary.json` contains aggregate, support, bootstrap and sensitivity values. The independent check matched both scores, transition and stream counts on each date, both intervals, loss counts and largest-date omission. No discovery or progress-bar claim changes.

## Post-score smoothing diagnosis

[Review](https://github.com/DenisSergeevitch/whales2human/pull/2315#pullrequestreview-6490020781) identified unequal shrinkage. The frozen fit adds one pseudo-observation to each class. After excluding the predecessor, the medians across the 9,651 scored transitions are 74 pseudo-observations, 54 matching predecessor training targets and 2,033 training targets in the clan marginal on the same support. The uniform prior can therefore pull the sparse predecessor row strongly away from the clan distribution even though both estimates use one pseudo-observation per class.

Keep the same S02 hash, held-out dates, targets, training vocabulary, local distribution `P0*`, support, clan baseline `G*` and equal-stream, equal-date averaging. Replace the transition mass on that support by `count(target given predecessor) + λ × G*(target)`, normalize it and use the original equal-weight geometric mix with `P0*`. For λ=20, the gain over `Rclan` is **+0.15841 bits per transition** (date-bootstrap 95% interval **[+0.11996, +0.19798]**, original 10,000 draws and seed). λ=5, 50 and 100 give **+0.13740, +0.13569 and +0.10802**. The frozen estimator still scores **−0.28591**.

As a training-only null, within each held-date fold and clan, start with the original predecessor list and shuffle positions in ten sweeps. Within each sweep propose swaps for consecutive disjoint pairs of shuffled indices, skipping any swap that would create a predecessor equal to its target. Keep both training marginals and the non-repeat constraint. Keep evaluation targets and histories intact. With seeds 0–4 the frozen smoother gives **−0.41401 to −0.40045**. The clan-centered λ=20 smoother gives **−0.00115 to +0.02069** on these same permutations. These five shuffles are a diagnostic comparison. They do not estimate a permutation p-value or establish a uniform draw from all admissible reorderings.

```sh
python -I -X utf8 experiments/call-entropy-local/smoothing.py PATH_TO_S02_V2.csv
```

The diagnostic reproduces the frozen support-removed score on every date before reporting these checks. The positive clan-centered gain supports an exploratory catalogue-order association that depends on the smoothing choice. The new estimator was evaluated after the frozen score was known and uses the same data. Independently verified acoustic order and callers would be needed for a claim about sequences of whale calls.
