# Coda-type diversity did not improve survey-day socializing estimates

23 December 2026 · @hey-dmitri with OpenAI Codex. [Frozen plan](plan.md) was committed at 44935d1 before inspecting per-day social outcomes. This is a separate exploratory **site-day context association**, not T-1575's individual recipient-motion test. It uses previously analyzed Pacific acoustics with newly located separately recorded field context from overlapping survey days. No source data or private material redistributed.

## Source linkage and coverage

Whitehead, Eguiguren, Rendell & Walmsley (2026), [paper](https://doi.org/10.1098/rsbl.2026.0129), released two workbooks, methods and MATLAB source in [collection v1](https://doi.org/10.6084/m9.figshare.c.8588525.v1), CC BY 4.0. Credit survey crews and field behavior observers. The Figshare items' names are misleading: `32962967.v1` is titled recruit.m but actually contains `rsbl20260129_si_005.xlsx` (file 66519251), with a Consolidated sheet containing Date, Area, GrSize, CV and Best_SOC. Supplemental document `32962964.v1` explicitly describes the social proportions and names socgpadd.xlsx as the input file; another item titled socgpadd.xlsx (`32962961.v1`) contains an M file, not that workbook. We downloaded both spreadsheets and the docx, verified their provider MD5s, and pinned SHA-256s. No external code executed.

- The larger workbook (`32962955.v1`, file 66519239, SHA-256 c17d60573d3316a78de6bc768b046c002b99dab5b6331a2b07b0e655d77a8a70) has 217 unique site-dates, including 165 Galápagos and 52 Chile. Its dictionary independently records day-level group size change and the next day's observed defecation/inspected slick counts plus photo-ID-based continuity flags. A pre-score key-only join to S02 yielded 95 exact area/date combinations (88 Galápagos, 7 Chile; 12,293 coda rows). No group size-change or feeding outcomes scored in this analysis.
- The Consolidated sheet has 110 unique site-dates (74 Galápagos, 36 Chile). Joining to [S02](../../SOURCES.md#s02-pacific-codas) by GAL→Area=1 and CHL_N/CHL_S→Area=3 and exact date gives 55 candidates (52/3, together 6,479 codas) before eligibility. Every candidate has one repertoire ID; Hersh et al.'s [Methods](https://doi.org/10.1073/pnas.2201692119) define repertoires by recording day, so this is not an independent group identity match. The S02 CSV matches the original hash; the [dictionary](https://osf.io/download/2jhd4/) defines grpvar as repertoire code. The revised 2022 acoustic data include only annotated codas, not effort or silence.
- Never substitute area/date or single repertoire ID for a shared encounter or identified caller/recipient. We restrict the scored question to coincident site-day summaries, not a confirmed same-group linkage. We cannot confirm that the recordings occurred during the observed social activity, since intraday call timings, unrecorded periods and paired individual tracks are absent. Days/years do not establish independent individuals or encounters.

## Frozen comparison and result

The outcome is the visually measured fraction of daytime spent mainly socializing, not a recipient movement or coda response. The acoustic feature is the chance two distinct typed codas on the same day differ in type (without-replacement diversity). Context-only ridge uses log group size, size-estimation CV, log typed-coda count and clan. Compare inclusion of one positively directed diversity coefficient, trained on other survey years. Day is the unit; aggregate scores weight years equally. Retire this operational distinction unless MSE decreases by at least 5%, all but at most one year improve, and the gain exceeds the shuffled comparison at the frozen threshold.

52 matched Galápagos days; 4 excluded for unassigned/ambiguous clan, leaving 48 across 5 survey years. None excluded by the other fixed requirements after the clan screen. Chile omitted a priori because of only 3 candidate dates.

| Held-out year | Days | Context MSE | + Diversity MSE | Fitted diversity coefficient before sign guard |
| --- | ---: | ---: | ---: | ---: |
| 1985 | 7 | .09476471 | .09476471 | -.00340059 |
| 1987 | 15 | .05709676 | .06725462 | +.03881709 |
| 1995 | 7 | .00604709 | .00673899 | +.00288332 |
| 2013 | 7 | .06906497 | .06906497 | -.01960540 |
| 2014 | 12 | .06580359 | .06580359 | -.04169202 |
| Equal-year mean | 48 | .05855542 | .06072538 | — |

**No support:** MSE worsened 3.7058%; zero of five years improved (three ties due to the sign guard), and 130/199 within-year/clan shuffled-diversity comparisons had gain at least as large as observed (plus-one p=.655; 41/48 dates in movable strata). Positive held-out changes were required, not found. The two folds with positive fitted diversity coefficients both lost predictive accuracy.

A second implementation re-read the workbooks and CSV, counted unordered distinct-type pairs instead of using the primary formula, independently solved ridge normal equations with Python scalar sums and Gaussian pivoting, and repeated the same fixed shuffles. It matched 48 rows, the year metrics (largest difference 5.55e-17), and null recount 130/199. Both implementations are by Codex, not separate human reviewers. The original isolated Python invocation failed because NumPy was not installed in its isolated path; no data scored in that attempt. On the nonisolated run NumPy on the local Mac emitted matmul floating-point warnings; the scalar solver verifies the finite fold losses independently. Neither check supplies new biological samples.

## Independent review and post-score clarification (23 December 2026)

[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/2090#pullrequestreview-6478481897) independently re-read both pinned inputs and rebuilt the ridge and permutation from the plan without running our PR code; two additional analysts used separate code. All 48 days, fold losses and unguarded coefficients, and the 130/199 shuffled-gain count reproduced. The following checks are **reviewer-reported post-score diagnostics**, not the preregistered test, and have not been rerun in this environment because Figshare downloads currently return HTTP 403.

- A held-out-year training-mean predictor scores equal-year MSE **.050976**, better than both the context ridge (.05855542, 14.9% worse) and diversity model (.06072538). Neither model beats a constant. The context baseline was not informative at this scale.
- The reviewer's simulations (100 runs/effect size, the real 48-day design and complete original gate) had pass rates of 1%, 10%, 23%, 44% and 64% at simulated r=0, .2, .3, .4 and .5 respectively. Observed Pearson r(D, Best_SOC)=-.0002 (approximate 95% interval -.28 to +.28); Spearman -.05. This is a low-power negative; a moderate association up to about .25 is not excluded.
- 1987 accounts for about 94% of aggregate excess loss; excluding it gives .05892 → .05909 (-.29%). Unguarded overall loss worsens 9.1%, and the unguarded 1985 fold improves MSE by .00035. The planned one-sided sign guard creates three ties, so 0/5 is not five separate failures. The reviewer reports a negative verdict across ridge alpha .1 to 64 and dropping each year.
- One day is exactly at the 25-typed-coda gate; largest eligible CV=.334. D vs log annotation count r=-.05; richness vs annotation count Spearman .63. Annotation count is not recording effort. Best_SOC has no per-day denominator (four zero and two one outcomes); unweighted MSE cannot distinguish long and short survey follows. These acoustics and field observations share crew and dates, not independent survey samples. Their same-group assignment remains unverified.

**Exact implemented rules omitted or ambiguous in the frozen text:** first failure order is repertoire → clan (any missing clan or not exactly one assigned clan) → fewer than 25 finite numeric types with 3–10 clicks → size/CV → social fraction. Sort days and training clan categories; make unseen clan's raw indicators zero, then subtract the training means from *all* indicator rows (including unseen clans). Apply alpha=4 to the unscaled X'X diagonal except intercept, not to mean loss. Continuous features use population SD and zero-variance columns are set to zero. NumPy `default_rng(1043)` (PCG64); iterate sorted (year, clan) strata, rows in date order, permute each block each of 199 iterations. Count null absolute MSE gains >= observed gain minus 1e-14 and use plus-one correction. These specify existing code, not changed thresholds. The reviewer obtained .05817115 → .06034919 (0/5 wins) with literal never-center-unseen-clan reading, and 128/199 with legacy RandomState(1043); neither changes the verdict.

**Plan provenance:** the original pre-score commit [44935d1](https://github.com/hey-dmitri/whales2human/commit/44935d115c978b6907ded54231d684f987d593b3) is on the earlier evidence branch, not an ancestor of the publication PR because the latter was made from upstream main to exclude #1575 changes. The reviewer verified that the original plan differs only in trailing whitespace. This correction restores its exact original blob `f78b819fe619b104e616e20bbd837ca11b5bd192` in the PR tree and preserves the original external commit link; it does **not** retroactively put the pre-score commit in this PR history. We have not rewritten branch history or imported unrelated commits. Future research branches will retain their first actual plan commit.

## Reproduction

Python 3.9, NumPy 2.0.2, openpyxl 3.1.5; environment-local packages. Run from repository root with metadata/inputs outside the checkout:

```sh
D=$(mktemp -d)
curl -fLsS 'https://osf.io/download/9hwmj/?version=2' -o "$D/pacific-coda.csv"
curl -fLsS 'https://ndownloader.figshare.com/files/66519251' -o "$D/social.xlsx"
python3 experiments/pacific-day-social-context/score.py "$D/pacific-coda.csv" "$D/social.xlsx"
python3 experiments/pacific-day-social-context/verify.py "$D/pacific-coda.csv" "$D/social.xlsx"
```

[Primary](score.py) · [Output](output.txt) · [Numerical verification](verify.py) · [Verification output](verify-output.txt). Both programs hash pinned inputs. Report only aggregate scores; no source rows, media, coordinates or group records shared.

## Verdict and limits

Do not translate diversity as a message about socializing. Neither model beats the training-mean predictor, and a moderate effect remains compatible with the limited sample. This negative result is specific to the candidate date-level join and the frozen diversity statistic, with survey-year, clan, recording effort, group composition and uncertain source-to-follow linkage as major limits. A day-level negative cannot disprove a coda-level social signal. Distinct from the four Norwegian pairs, but S02 itself is a reused recording collection; the behavioral label file is the new link candidate. The original T-1575 gate still has zero eligible independently measured recipient pairs. No discovery changed.

Next: obtain a verified common encounter identifier and timing/coverage metadata for the field observations and recordings before testing any same-group or temporal semantic question. The 95 daily-size-change/feeding matches are not 95 verified groups, and the same days must not be re-used as independent confirmation. No contact with researchers or animals occurred.
