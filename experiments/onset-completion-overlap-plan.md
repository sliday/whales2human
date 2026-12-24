# Do overlapping codas change apparent exchange order when sorted by completion?

Owner: `@SeiOkami`. Exploratory annotation-order audit; no biological response claim.

## Question and contrast

For each published S19A paired overlap, does sorting its two coda intervals by completion assign a different apparent “later” participant than sorting by onset? “Later” is only the second member under the selected sort. It does not mean responder, listener, or recipient. No directional role prediction is made.

T-1886 compares recorder order with numeric catalogue order when counting adjacent role switches. This test compares start time with end time within the same linked overlap pair. T-2049 concerns a duration-matched owner-clock residual after overlap; T-2089 compares overlap with close spacing. None tests whether start and end sorting reverse the same pair's apparent second role.

The strongest rival is interval geometry: a longer coda that starts first can contain a later-starting coda, mechanically reversing endpoint order. This plan will quantify strict containment separately from partial overlap. A reversal is not evidence of turn-taking.

## Source and prior exposure

Use only `../private/retag.csv`, the staged S19A Assayag, Gero, Paradise and Diamant / Dominica Sperm Whale Project retagged table. SHA-256: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (2,258,170 bytes); source revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`. The repository LICENSE is Apache-2.0, while its README names MIT; SOURCES.md identifies no separate dataset license and instructs “Link only.” Do not treat either repository term as a grant for the table, and do not redistribute source rows. The table and its fields have been examined in prior work; encounters are reused and this is not independent replication. No source rows will be published. The distinct S01 dialogue extract is not used.

Relevant prior work: T-1886 (#1886), #2049, #2089, #1909, #2088 and #2087. No external files or new observations are requested. The staged schema has 340 `overlap_pair` links and 316 `reverse_overlap_pair` links across 17 and 16 raw date strings respectively (before validation); Hebrew and English spellings of dates occur. These are structure/coverage counts only, not outcome results.

## Eligibility and clocks

Read the CSV in its existing row order. A candidate pair is a valid index link in a row whose `pair_category` is exactly `overlap_pair` or `reverse_overlap_pair`; take the index from that same named pointer column. Require an in-range target, distinct source and target row, identical nonblank `Tag` and `REC`, opposite binary `Focal` values (`0.0` and `1.0`), and finite `TsTo` and `Duration` for both rows with each duration strictly positive. Do not infer or repair an absent link. Canonicalize each linked pair by the unordered source-row index pair and retain it once, even if both rows point to each other. These are catalogue-linked records, not asserted independent physical events. Report broken pointers, role conflicts, duplicate pointers and all exclusions by reason.

For each valid pair let start be `TsTo` and end be `TsTo + Duration`, in seconds on that same tag's recorder clock. Pair is eligible only if the two intervals overlap strictly by more than `0.0001 s` (`min(end) - max(start) > 0.0001`); report labelled overlaps that fail this check separately. Use `0.0001 s` as the tie tolerance because `TsTo` is recorded to 0.0001 s. Abstain on a start tie or end tie within or at that tolerance. Otherwise assign the “later” role from the larger start, then independently from the larger end. An order reversal occurs only when these roles differ. Classify each eligible pair as strict containment (reversal) or partial overlap (same order); give the definitions and counts explicitly. No non-overlap pairs enter the primary denominator.

Normalize the table's English and Hebrew month spellings in `Date` to a calendar date using a fixed literal month map in the implementation. Exclude and count unrecognized/malformed dates. Keep all views on one normalized calendar date together. Pair orientation (`overlap_pair` versus `reverse_overlap_pair`) is retained for descriptive counts only and never changes the reversal definition.

## Scoring, dependence and decision

The primary estimate is the equal-date mean of the within-`Date × Tag` fraction of eligible pairs whose apparent later role reverses between onset and completion order (first average within each Tag-date, then equally across Tag-date clusters within date, then equally across dates). Report numerator and denominator per Tag-date and date, pooled pair counts, strict-containment and partial-overlap counts, and start-to-end duration differences. No row-level hypothesis test treats pairs as independent.

Cross-tag copies cannot be safely matched by time because `TsTo` is tag-local. Bound their influence by equal Tag-date weighting and equal date weighting, a 10,000-draw percentile bootstrap resampling whole normalized dates with replacement (seed `20261223`), and the full leave-one-date-out range. Report the range even if the point estimate is unchanged. Do not claim tag-date units are independent whales.

Require at least 100 eligible linked pair records across at least five normalized dates and 10 Tag-date clusters; otherwise result is inconclusive for support. With support, label the descriptive order effect material if the equal-date reversal fraction is at least `0.10`, small if below `0.05`, and intermediate otherwise. These thresholds concern sensitivity of apparent ordering only. Since strict reversals are geometrically equivalent to containment under this definition, the result cannot distinguish response from duration/containment and cannot establish actual caller/listener identity, hearing, intent or causal response. Uncertain pair assignment, retrospective annotations, unsynchronized cross-tag views and absent independent source verification remain limitations. Missing rows never mean silence.

## Reproduction

Implement the frozen calculation with Python 3 standard library only; do not install dependencies. Planned replay command:

```text
python -I experiments/onset_completion_order.py ../private/retag.csv
```

Planned independent check command:

```text
python -I ../private/check_onset_completion_order.py ../private/retag.csv
```

The check must independently reconstruct pointer eligibility, date normalization, tie handling, interval class, Tag-date/date weights and the bootstrap/leave-one-date summaries. Save no source rows in the repository. This is the complete pre-score plan; do not change rules after seeing outcome counts or reversal results.


## Dated clarification — 2026-12-23

The source table has no identified standalone data license: `SOURCES.md` says the pinned repository revision has an Apache-2.0 LICENSE while its README names MIT, then explicitly says no separate dataset license is identified and “Link only.” The earlier shorthand naming the source revision beside an Apache-2.0 label must not be read as a grant for the table. Use the staged extract under the existing task authorization, publish no source rows, and make no license claim about the CSV.

The pointer interpretation is based on `experiments/answer_rows.py`: it enumerates parsed CSV rows from zero, reads the pointer from the category-named field as integer `j`, and asserts `j == i + 1`, same `Tag`, and opposite `Focal` labels. A structural-only check of this staged file confirmed all 656 overlap/reverse-overlap links point to the next CSV row and have matching `Tag` and `REC` plus opposite binary roles (0 violations); it did not inspect interval-order reversals. The plan additionally canonicalizes unordered row-index links. A canonical linked pair is still a catalogue relation, not proof of an independent physical event or independent animal pair.

Equal Tag-date and date weighting, whole-date bootstrap and leave-one-date-out bounds remain in force. Cross-tag duplicate emission records cannot be identified reliably on unsynchronized tag-local clocks, so conclusions stay descriptive and exploratory.
