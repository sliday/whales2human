# Post-review audit: onset versus completion order

**Post hoc after review, 2026-12-23.** The review by [@siriusfreak on draft #2317](https://github.com/DenisSergeevitch/whales2human/pull/2317#pullrequestreview-6484958118) reproduced the 84/641 result and correctly emphasized that it is only a rate of apparent order reversals. This report adds geometric and ordering checks without changing either frozen plan or its original result. These are exploratory reanalyses of the same S19A annotations, not new observations.

The original plans remain [frozen at the first commit](https://github.com/SeiOkami/whales2human/commit/4b8957a16259b29eacd4ca74f9ca6062e112a0c2), with the [dated source and pointer clarification](https://github.com/SeiOkami/whales2human/commit/50e032a2891a0e434c74e0e85188c3535a538ef1). The source is the Assayag, Gero, Paradise and Diamant (2026) S19A retagged Dominica Sperm Whale Project table, pinned revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` ([source ledger](../SOURCES.md#s19a-retagged-deployment)). It has no identified separate dataset license; link only. No source rows are included.

## What the original comparison measured

The 656 `overlap_pair` and `reverse_overlap_pair` links in the source table point to the next zero-based CSV row. The source-row interpretation is also visible in [`answer_rows.py`](answer_rows.py): its reader asserts next-row, same-tag and opposite-`Focal` links. In this staged extract, additional checks found no next-row, same-REC or same-date mismatch. After the original pointer, role, interval and date rules, 641 linked pair records remained: 84 endpoint-order reversals and 557 partial overlaps. The pooled fraction is 13.10%; the frozen Tag-date/date-weighted estimate is 18.0885%. There were 14 timestamp ties (six start and eight end) and one labelled pair that failed the strict overlap rule. An exact Decimal boundary recount left the estimate unchanged; one start-time difference was exactly `0.0001 s` and was excluded as a tie.

For an overlapping pair with distinct starts and ends, reversing start order and end order is **by definition strict interval containment**: the earlier-starting interval must end later. Thus 84/641 is a rate of linked records whose apparent second member changes under a different sort. Containment is the identity of the reversal, not an independent explanation for an observed response. This is related to, but distinct from, the signed-lag limits in [T-715](../theories/current/overlap-reversal.md) ([plan](overlap-reversal-plan.md)); neither comparison identifies a responding animal.

The original 10% “materiality” cutoff was arbitrary and the frozen plan had no baseline. Its original whole-date bootstrap interval, 9.53–27.53%, includes 10%; it does not establish that the effect exceeds the cutoff. The post-review references below are descriptive comparisons, not replacement tests.

## Post-hoc geometric reference

Hold each pair's two observed durations `d1,d2` fixed and let the relative onset offset `δ = start2 − start1` be uniform over offsets that produce overlap. At zero tolerance the interval is `−d2 < δ < d1`; the reversal region has length `|d1−d2|` out of `d1+d2`, giving the analytic reference `|d1−d2|/(d1+d2)`. Averaging these fixed-duration probabilities gives **10.40% pooled** and **13.63% date-balanced**, versus observed 13.10% pooled and 18.09% date-balanced. With the frozen `0.0001 s` strict-overlap and tie exclusions, the corresponding expectations are **10.3961%** and **13.6211%**. These are geometric expectations conditional on fixed durations and uniform offset, not a biological null or a significance test.

A second post-hoc control permutes whole duration pairs among observed linked-pair slots within each calendar date, leaving starts fixed. Donor durations sometimes break overlap or create an end tie, so its eligible denominator varies (mean 588.61; range 569–608). Across 10,000 draws, seed `20261224`, the mean pooled reversal fraction is **18.91%** and the mean date-balanced fraction is **21.83%**; the exact within-date assignment expectation is **111.3566 expected reversals / 588.6338 expected eligible records = 18.9178%** when pooled by expected counts. The 18.91% pooled result differs from the review's approximate 21%; its redraw rule was unspecified, while this report states the implemented rule and also gives the date-balanced rate. This synthetic redraw is not a randomization test of whale behavior. The difference between pooled and date-balanced percentages is a weighting difference.

Changing the original bootstrap API while retaining 10,000 whole-date draws and seed `20261223` changes only the interval: repeated `Random.choice` gives 9.53–27.53%, while `Random.choices(..., k=14)` gives 9.68–27.36%. Both include the arbitrary 10% cutoff.

## Bridge to the original T-1886 order audit

Using exactly the 14 one-view-per-date tags and the original start-gap blocks in the [T-1886 plan](switch-keys/plan.md), the same 104 scored blocks contain **1,965** adjacent opportunities. With the same members and denominator, sorting by start gives **1,215** role changes, sorting by completion gives **1,220**, and sorting by catalogue key gives **104**. Date-balanced rates are **62.73%**, **65.18%**, and **6.50%**, respectively. No completion-order ties occurred in the retained blocks. The extra five changes under completion order show a small annotation-order difference beside the much larger catalogue-order change; they do not identify turns in biological exchange.

Two separate post-hoc sensitivities avoid combining the selection rules:

- **T-1886 one-view-per-date selection, no size filter:** 556 linked overlaps, 70 reversals; pooled rate 12.59%, date-balanced rate **17.18%**.
- **All views, only Tag-date clusters with `n ≥ 10` eligible linked overlaps:** 611 records, 77 reversals, 14 retained clusters on 10 dates. Equal Tag-date weighting within date then equal date weighting gives **17.31%**; pooling pairs within each date before equal-date weighting gives **17.11%**. The first reproduces the review's 17.31% under the frozen weighting definition. These estimates answer different weighting questions and are not independent replications.

## Additional post-hoc checks

Matching both durations within `0.002 s` on the same date, in either correspondence, yields 15 candidate cross-tag pair links: two on sw119a/sw119b (two distinct records per side), five on sw090a/sw090b (five per side), and eight on sw091a/sw091b (six distinct records per side). The last is many-to-many: duration similarity does not establish duplicate emissions, source identity or physical pairing. Tag-local clocks, echoes and coincident duration patterns remain unresolved.

Changing both interval and tie tolerance to `0`, `0.00005 s` and `0.0001 s` gives, respectively: 651 eligible / 89 reversals (13.67% pooled, 18.50% date-balanced); 644 / 86 (13.35%, 18.39%); and the frozen 641 / 84 (13.10%, 18.09%).

## Replay and independent check

Both scripts use Python's standard library and verify the pinned SHA-256. The post-hoc audit prints the geometric reference, duration redraw, both separate subset checks, the T-1886 bridge, tentative duration matches and tolerance sensitivity. The independent program reconstructs the primary linked-pair rate, geometric reference, both subset rates and the three T-1886 order counts without importing the analysis.

```sh
python -I experiments/onset_completion_overlap_posthoc.py "$D/S19A/retag.csv"
python -I experiments/onset_completion_overlap_posthoc_check.py "$D/S19A/retag.csv"
```

No independent speaker assignment, synchronized cross-tag clock, direct arrival, listener hearing, intent or causal response is available. The defensible result is an exploratory rate of order-sensitive linked annotations only.
