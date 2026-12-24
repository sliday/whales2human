# Can a rhythm–tempo weight travel between coda catalogues?

23 December 2026 · @SeiOkami with OpenAI Codex · exploratory · new track.

## Question and prior work

At the fifth marked click of an annotated five-click coda, can a relative
weight fitted to distinguish rhythm and tempo classes in one catalogue assign
labels nearly as well as tuning that weight in the target catalogue? The
rival is that each catalogue needs its own weight because the way its
published labels distinguish pace from shape differs. Hold each target
library, its fitted feature scales, and all scored codas fixed. Import only
the dimensionless weight. Test both directions. The anticipated penalty is
at most 2 percentage points against tuning in the target. The train is the
sound unit, and its published label is the outcome. Both timing features
are available at the fifth marked click given retrospective five-click
eligibility, with no later gaps or duration field used. A labelled row
provides neither an independently verified caller or listener nor a
behavioral outcome. This is an annotation test with no listener horizon.

[#1948](https://github.com/DenisSergeevitch/whales2human/pull/1948) tested an
intact Dominica library and rhythm/tempo ablations, with a different
representation and overlap with the Dominica tag dates here. Its
absent-label sensitivity motivates counting all eligible rows.
[T-852](https://github.com/DenisSergeevitch/whales2human/pull/852) tested the
full vs shared covariance on overlapping Pacific fives and also compared
log intervals with seconds. [#2318](https://github.com/DenisSergeevitch/whales2human/pull/2318)
compares historical Dominica transfer by unseen unit and date.
[#1933](https://github.com/DenisSergeevitch/whales2human/pull/1933) and
[#2313](https://github.com/DenisSergeevitch/whales2human/pull/2313) concern
Pacific repertoire and within-clan form, and
[#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333) concerns first
appearances. The new comparison changes only the source of one geometric
weight while learning both sets of templates in their own catalogue.

## Inputs and eligibility

- [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, Sharma,
  Gero, Payne, Gruber, Rus, Torralba and Andreas with CETI and DSWP, 2024.
  [Pinned release](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv).
  SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv`, Hersh,
  Gero, Rendell, Cantor, Weilgart and the Pacific archive collaborators, 2022.
  [Pacific version 2](https://osf.io/download/9hwmj/?version=2).
  SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.

Verify both hashes before reading outcomes. No separate dataset license is
verified for either table. Use local copies, link to the credited sources,
and publish only code and small aggregate outputs. The whole source span
is eligible. S01 and S02 have no reported shared codas under the
[T-1662 overlap check](https://github.com/DenisSergeevitch/whales2human/pull/1662).
S01 overlaps S19A/S28V and both catalogues have been studied before.
Study-wide label construction may have used evaluation rows, dates from
one region can share whales, and dates are the available grouping field
rather than unique encounter IDs. No untouched holdout is claimed. Before
this plan only hashes, headers and metadata counts were checked locally.
Before acoustic and duplicate screening, these checks give 6,105 eligible
fives on 92 dates in S01 and 7,005 on 218 dates in S02. No features or
classifier outcomes were examined.

Read UTF-8 with optional BOM and CSV headers. Use S01 `nClicks`, `Date`,
`CodaType` and S02 `nclicks`, `date`, `year`, `coda_type`. In that
order, retain integer count 5 only, parse an actual calendar date, and
require a type after trimming surrounding whitespace. S01 parses one or
two digit day/month and four digit year with a consistent slash or dash.
S02 requires ISO YYYY-MM-DD and integer `year` equal to calendar year.
Labels otherwise preserve case. Exclude case-insensitive empty, NA, N/A
and #N/A labels and labels containing NOISE. Require `ICI1` through
`ICI4` each finite and at least 0.015 seconds. Ignore additional ICI
columns, catalogue duration, location, identities and chronology. Take
natural logs of those four intervals in seconds. Calendar date is the
split clock. Scoring never uses a timestamp, adjacency, or row order.

For duplicate screening only, within each catalogue and date create
edges between eligible rows whose four source gaps all differ by at most
0.002 seconds, inclusive, using exact decimal differences. Keep the
lowest CSV record number in each connected component, counting the header
as 1, without considering labels. Count suppressed rows and components
with multiple labels. Use the same screen for both evaluation and fitting.
This conservative screen may remove separate emissions with similar timing.
As a diagnostic rerun the same procedure retaining all eligible rows,
with unchanged date-fold assignment. All verdicts use the screened run.

## Model and split

For a row with four log gaps, let tempo be their mean and rhythm be the
four log gaps minus that mean. For each fit require at least two candidate
labels, each with at least 20 training rows on at least three training
dates. Its template is the arithmetic training mean of each of the five
coordinates. Separately for each coordinate, scale by the root mean square
within-template residual over all rows of all candidate labels, pooled
with equal row weights and floored at 0.01 log-seconds. Use these same
templates and scales for every weight in that fit. For a test coda and
candidate use the squared standardized tempo difference as T and the
mean of four squared standardized rhythm differences as R. Predict the
candidate minimizing `w * T + (1 - w) * R`, with exact distance ties
going to the lexicographically first original label. Equal class priors.
Use weights `0, 1/8, 2/8, ..., 1`. Weight 0 is rhythm-only, 1 is
tempo-only, and 1/2 is the fixed equal-weight comparator.

For each ISO date string, take its SHA-256 digest as an unsigned
big-endian integer modulo 5 to select one outer fold. Use the same
date-to-fold rule in both sources, with no mixing of rows. To determine
a catalogue's export weight, pool that catalogue's five outer-fold
validation predictions for each candidate weight. For local tuning in
outer fold f, hold f out and perform four inner fits, each holding out
one of the four other folds and training on the remaining three. Pool
those four inner validation predictions by weight. In each pool choose
the highest accuracy, averaging rows within each date and dates equally.
Break exact accuracy ties by smallest distance to 1/2, then lower
weight. Refit the target templates and scales on all four target
training folds. Score the exported other-catalogue weight, local tuned
weight, and fixed 1/2 on the same held-out target rows. Export weight
selection uses no target-catalogue rows, and local weight selection uses
no target evaluation-fold rows. None of the configurations transfers
templates, scales, label identities or priors.

Require at least 20 scoring dates and all five nonempty folds in each
catalogue. If any primary or inner fit falls below two eligible labels,
stop this comparison as unsupported and report the failed fit. For an
eligible row whose label is absent from the fitted library, score a miss
for every configuration and include it in the primary denominator even
though a candidate label can be emitted. Report the count separately and
also report represented-label-only accuracy as a diagnostic. The
diagnostic aggregates the same frozen predictions, with no tuning.

## Comparison and decision

For each target catalogue report out-of-fold accuracy for imports,
local fits and the fixed comparator. Within each date give each row
equal weight, then give each date equal weight. Report the paired
accuracy penalty (local minus import), and the paired gains of local and
import over fixed. Include correct/total and wrong/absent-label
breakdowns by catalogue, fold and date, weight choices and the count of
rows on which grid predictions differ. Keep all miss row numbers and
their three predictions in a private optional log. Report the estimate
after omitting the date with most scored rows, breaking ties by earliest
ISO date, without refitting.

For each directional penalty resample whole dates, paired across
methods, with replacement 19,999 times using the number of original
dates per bootstrap sample. Sort dates and use `random.Random` seed
2601 when S01 is target, 2602 when S02 is target. Use percentile endpoints
0.0125 and 0.9875 with linear interpolation between neighboring ordered
statistics at index `q * (B - 1)`, giving marginal 97.5% and
Bonferroni 95% simultaneous intervals across two directions. These
describe date variability of the fixed out-of-fold predictions. They
do not model uncertainty in refitting or unmeasured repeated whales.
No significance test is made against the fixed comparator.

For a conclusion the upper endpoint at or below 0.02 in both directions
supports non-inferiority at that margin, provided the penalty after the
largest-date omission is also at or below 0.02 in both directions. To
call the portable tuning useful, further require both local and import
to beat the fixed weight by at least 0.01 in the same target catalogue,
both before and after the largest-date omission. If all grid predictions
coincide or the fixed-weight materiality criterion fails, report no
demonstrated tuning benefit even if non-inferiority passes. A lower
endpoint above 0.02 in either direction, with omission penalty still
above 0.02 there, falsifies the bilateral portability prediction. A
penalty with insufficient precision or a decision that fails the omission
condition is inconclusive. A failure of either acoustic model to name
unrepresented types is reported as a library limit. No change in Hear
progress follows from these retrospective, catalogue-dependent labels.

## Replay and independent check

From the repository root with CPython 3.11 or compatible, standard
library only, after obtaining local copies of the two pinned CSVs:

```sh
python -I -X utf8 experiments/coda-weight-transfer/score.py PATH_TO_DominicaCodas.csv PATH_TO_pacific_coda_data.csv
python -I -X utf8 experiments/coda-weight-transfer/check.py PATH_TO_DominicaCodas.csv PATH_TO_pacific_coda_data.csv
```

The scorer will expose optional miss details to a caller-selected
private path. The independent script will reconstruct date membership,
duplicate components, selected weights, three date accuracy scores and
the directional penalty intervals directly from the two inputs using a
separate implementation. Compare the denominators and scores to the
published aggregate report. No network access or other dataset is needed.
