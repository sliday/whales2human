# W03 · Regular-opening transitions, not persistence — correction plan

Owner: @kirillkoncha · PR #1322 · 2026-12-23 · **exploratory correction on reused S01 encounters**

## Closest result and discriminating observation

The closest result is #1258's corrected W03 funnel and this PR's original regular-opening control; we share exactly the same S01 F2 opportunities, including every second-tag view of an exchange, and the observation that would distinguish a generic shared transition from a split-five-specific pattern is a close-lag excess among pairs in which **both** voices newly change into regular-opening rhythm, surviving within-recording randomization and date/recording sensitivity—not static regular–regular co-occurrence.

The maintainer's review of #1322 showed why the original control cannot reject the shared-transition rival: observed regular co-occurrences are 2 close and 12 farther, not the printed independence expectations 0.62 and 1.12; 10 of 14 have two regular predecessors; 8 of 14 are in `sw085a003_20590`; a within-recording lag shuffle gives about 4 expected close, 2 observed, p about .10. Those outcomes are therefore already seen. This revision is a correction and feasibility audit, never a held test or biological replication.

## Explanations and claim limit

- **A, generic shared transition:** two labels change rhythm together at a dense bout transition. It predicts close pairing for genuine joint transitions into regular-opening as well as into split-five.
- **B, split-five-specific association:** the close-lag pattern is not shared by genuine joint transitions into a disjoint rhythm.

A robust regular-transition close excess would contradict B and support A. Too few regular transitions, a recording-dependent excess, or a null-compatible excess leaves both explanations open. In particular, failure of this small control **cannot reject A**. No caller identity, hearing, intention, causation or forecast is inferred from REC-local `Whale` labels.

## Inputs and versions

Use only Sharma et al. / Project CETI / DSWP S01 at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, kept outside the checkout:

- `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
- `DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- The committed derived map `experiments/s01-recording-dates.tsv` assigns 22 tags to 13 dates. Before this plan, #1258's `w03-part5-date-split.py` was rerun on the two pinned inputs and its output matched `w03-part5-date-split-output.txt` byte-for-byte, independently checking that map and the F2/deduplication baseline.

The article is CC BY 4.0; separate table terms are not explicit, so source tables stay outside the public tree. Only code, counts and CSV line locators are reported.

## Population, available history and target forms

Reproduce #1258 F2 exactly. Within each `REC`, sort all rows by `TsTo`. An opportunity is two adjacent starts `a`, `b` in that combined order with different `Whale` labels, lag at most 1.5 s and each new call at least 2 clicks. For each label, its previous call is its latest call ending at or before the earlier new start. Require both previous calls to exist and each new start to be at most 16.0 s after its own label's previous start. No previous-shape gate is applied.

- **Regular:** at least 5 clicks; the sum of ICI1–ICI4 is 0.360–0.600 s inclusive; all four gaps are positive; the largest is at most 1.5 times the smallest.
- **Split-five:** exactly 5 clicks; ICI1 and ICI2 are each 0.200–0.320 s inclusive; ICI3 and ICI4 are each 0.100–0.200 s inclusive; ICI1+ICI2 is at least 1.4 times ICI3+ICI4.
- **Close:** absolute start lag at most 0.250 s. **Farther:** greater than 0.250 s through the F2 maximum 1.5 s. This is a lag stratification, not a forecast cutoff selected here.

For each target form, report three disjoint previous-history states among pairs where both new calls have that form:

1. **persistent:** both previous calls already have the form;
2. **one-change:** exactly one previous call lacks it;
3. **joint transition:** both previous calls lack it. This is the primary test of A. For comparison, compute the same joint-transition definition for split-five.

No case is dropped because its previous shape is unusual. Missing previous calls were already excluded by F2. All classifications use only the previous and two current annotated calls, but current shapes are retrospective co-occurrence measurements, not cues available before the later start.

## Dates and duplicate views

Development dates are before 2015-04-01; dates from 2015-04-01 onward are already scored. Report them separately and never pool them for a verdict.

Apply #1258's two-tag duplicate rule to the full F2 set before counting outcomes. Visit pairs in `(tag, REC, earlier start)` order. Drop a pair when an earlier-kept pair is on the same date but a different tag and both corresponding new calls have equal click counts with every stored click gap differing by strictly less than 3 ms. Keep the first view. Print the number removed and all outcome counts removed. Repeat at strictly less than 2 ms as sensitivity, not as another selected analysis. Partial or uncertain date overlap is not treated as independent; the same date map is used throughout.

## Scores and uncertainty

For regular static co-occurrence, one-change and joint transition (and split-five joint transition as the closest comparator), print close-joint/close-total and farther-joint/farther-total for all views and deduplicated views, separated by date group. Reproduce the original marginal products and one-sided Fisher values only to preserve/correct the old calculation.

The primary null permutes the outcome labels among F2 opportunities **within each REC**, holding each REC's opportunity count, close count and joint-outcome count fixed. For a REC with `n` opportunities, `k` close and `K` joint, the close-joint count has the hypergeometric distribution `C(k,x) C(n-k,K-x) / C(n,K)`. Convolve the independent REC-level distributions exactly. Print expected close-joint count, observed count, upper tail `P(X >= observed)` (the predicted close excess) and lower tail `P(X <= observed)` (the opposite direction). These are descriptive conditional randomization calculations, not independent-encounter confirmation.

Print per-date and per-REC counts, all regular static-pair source line locators and their history states, and counts of call-connected components supplying each outcome. A component joins F2 opportunities sharing any dialogue row within one REC. Also print development leave-one-date-out observed-minus-expected close counts and a leave-one-REC-out table for every REC supplying a regular static pair. This exposes dominant encounters and overlapping opportunities rather than hiding them behind row-level p-values.

## Decision and disproof rule

Support for A requires, on development dates after 3 ms deduplication: at least 10 regular joint-transition events from at least 10 call-connected components, at least 3 dates and 3 RECs; exact within-REC upper-tail p < .05; and positive observed-minus-expected close counts after omitting each development date in turn. Otherwise the transition test is **inconclusive**. The maintainer has already disclosed that at most four of the original 14 static pairs can include a change, so the support floor is known to be unreachable; the useful remaining work is the exact correction, denominator, provenance and missing-evidence audit.

B would be disproved only by the full support rule above. A is not disproved by an underpowered or null result. Regardless of counts, the original statements “at the marginal product,” “shape-specific,” and “shared-transition rival rejected” are withdrawn. No README discovery or progress-bar change is proposed.

## Reproduction and independent check

Commit this plan and `experiments/w03-regular-transition.py` before running either on real outcome data. The scorer uses only the Python standard library and checks both input hashes. Run:

```sh
python3 -I experiments/w03-part5-date-split.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"
python3 -I experiments/w03-regular-transition.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"
```

The first output must equal the committed part-5 output. Save the second as `experiments/w03-regular-transition-output.txt` without editing its numbers. GigaChat 4 37B, acting as intern, will independently derive the decisive counts from the frozen plan using a separate implementation. Kimi will inspect that implementation, compare every discrepancy, and remains responsible for interpretation. A second calculation on these same recordings checks reproducibility only.
