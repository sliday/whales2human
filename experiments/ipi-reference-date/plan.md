# T02 · Does pulse spacing verify a wearer across dates?

2026-12-22 · @SeiOkami with OpenAI Codex · Exploratory plan before scoring.

The [#1050 pulse audit](../../theories/failed/caller-transfer.md)
ranked same-name deployment tracks closer by IPI in 95.94% of its
unmatched comparisons, yet its naming gate accepted 54/139 unfamiliar
blocks with the combined profile. Both results were known before this
plan. [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247)
used typical IPI to assess wearer labels. Our contrast gives a repeat
wearer and an alternative the **same reference date**, then asks whether
a single absolute cutoff learned without either test name works. A
repeat deployment can resemble its earlier or later self because of
body size, age, tag placement, recording year or how annotators assigned
the calls. Same-date references control elapsed time and reference date
at once, while calibrating without the named test animals addresses reuse
of those individuals in tuning. Neither addresses all geometry or size
confounds. No recipient, hearing, earlier movement or behavioral outcome
is measured. The retrospective decision concerns catalogue name
agreement as of the later deployment's end, using whole tracks.

## Input and units

Only Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
from Dominica Sperm Whale Project, pinned CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use all 24 tags on these 14 spent dates. Keep all suffixes of a tag
prefix on one date. The map below uses the pinned export's metadata,
including its multilingual month labels. The full S19A scope and absence
of #1050's S58B metadata and S182C spectral requirements mean row and
deployment denominators may differ from #1050. No newly reserved data.

| Prefix | Date | Prefix | Date |
| --- | --- | --- | --- |
| 106 | 2014-04-16 | 114 | 2014-04-24 |
| 119 | 2014-04-29 | 061 | 2015-03-02 |
| 078 | 2015-03-19 | 085 | 2015-03-26 |
| 090 | 2015-03-31 | 091 | 2015-04-01 |
| 097 | 2015-04-07 | 100 | 2015-04-10 |
| 103 | 2016-04-12 | 115 | 2016-04-24 |
| 133 | 2016-05-12 | 134 | 2016-05-13 |

1. Use explicit `Focal=1.0`, `Whale=1`, and catalogue `Tag`. Exact
   `codaNUM2018` must be nonblank and unique across the full export.
   Require integer `nClicks` in [3,41], all `ICI1` through `ICI(nClicks-1)`
   finite and positive. Before name and IPI selection, screen all focal
   role-1 rows with these complete gaps. Borrow the
   [#1050](../../experiments/caller-transfer-plan.md) precaution: when
   different tags on one date have equal click count and each
   corresponding gap differs by at most 0.002 s, reject both rows.
   Compare the whole date without an onset restriction. This can reject
   genuinely similar calls. Gaps are exact decimal seconds in the screen.
2. Require the exact `Name` field nonempty and unequal to `UNID`.
   Require `IPI1`, `IPI2`, `IPI3` finite in [1,7] ms inclusive, as
   in [#1050](../../experiments/caller-transfer-plan.md). Thus sentinel
   values and incomplete triples fail. Take the median of those three
   pulses per series, then the median across all eligible series per tag,
   using the mean of the middle two for an even number of values. Require
   at least five eligible series and one exact name per tag. Drop a
   multiply named tag as ambiguous. There are no block boundaries beyond
   the export's series and tag assignments, no onset-clock alignment, no
   time thresholds besides matching the calendar date and no imputation.
   Treat the single reported tag date as the group even if its recording
   runs past midnight. Name is an annotation and does not verify an
   emission. Nonfocal rows cannot establish who spoke.

## Scoring

For each query tag and each same-name reference tag on a different
date, compare to every differently named reference tag on **that
reference date**. Each ordered query/positive/negative triple receives 1
if absolute query-minus-positive IPI difference is smaller, 0 if
larger, and 1/2 on exact equality. Include both possible query directions
when eligible. Mean over negative tags within positive reference tag,
positive reference tags within a query, queries within the same name
and names equally (primary). Equal arbitrary choice gives 0.5. With
the same query/positive pairs, take the same mean permitting different
names on **any date other than the query's** as a descriptive contrast.
Report eligibility and counts of tags, dates, names, triples, ties and
misses, by query and reference dates. Use exact decimal IPI distances.

For each matched triple, fit an accept-if-`distance <= cutoff` rule
on all unordered cross-date pairs of eligible tags, after excluding
every tag from the query and reference dates. Fit twice, once dropping
the two dates alone and once also dropping every tag of the query and
negative names. A pair is positive if its two known names agree.
Use the cutoff maximizing half the sum of sensitivity and specificity
in calibration, weighting pairs equally within each class. Candidate
cutoffs are -1 ms (accept none) and all distinct calibration distances;
select the smallest maximizing cutoff. Equality accepts. Abstain if
either calibration class is missing. Compare the two rules only on
triples where both fits are possible. Each test triple contributes
half the sum of the positive-accept and negative-reject indicators.
Use the same weighting as the ranking. Report each rate separately,
especially false accepts. Constant rejection has balanced score 0.5.
The fitted threshold comparison concerns new names relative to
calibration, while queries still have retrospective positive references.
It does not identify an unenrolled whale.

Require ≥3 matched query names and ≥4 distinct unordered pairs of dates.
The ranking passes only with score ≥0.60 and >0.50 after omitting each
individual name and each date everywhere in the comparison. Apply the
same support floors and cutoffs to the paired threshold analysis,
further requiring that date-plus-name exclusion loses at most 0.10
balanced points versus date-only. Under any deletion, rebuild
comparisons/calibration from remaining tags, report lost support and
score ranges. Loss of all support on deletion prevents a robust pass.
Report FORK omission explicitly. Due to
[#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671)'s
sw106a ambiguity, rerun both analyses with sw106a omitted from
calibration and scoring. Report the change without selecting a version.
Insufficient initial coverage is inconclusive. Adequate support with a
missed criterion fails the corresponding rule. The deletion ranges
measure dependence and are not confidence intervals. No test rows or
source data will be redistributed.

Replay from root with one thread and Python's standard library:
`python -I experiments/ipi-reference-date/score.py PATH_TO_RETAGGED_CSV`.
Independently reconstruct at least the decisive matched counts,
threshold rates or support failure and their omission results.

## 2026-12-22 · Metadata count correction after replay

The pinned file has 23 distinct tags across the stated 14 dates,
instead of 24. Both counts refer to the full tag inventory, before
qualification. The scope, eligibility and scoring stay as frozen.
See the [result](../../theories/current/ipi-reference-date.md).
