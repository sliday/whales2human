# If one coda type starts faster, does another finish faster?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

[Whole spans in the Mediterranean, #1882](https://github.com/DenisSergeevitch/whales2human/pull/1882)
and [Dominica, #1899](https://github.com/DenisSergeevitch/whales2human/pull/1899)
ranked recordings alike across types on 64.35% and 58.90% of
date-balanced comparisons. Even if only the last gap varies
systematically across recordings, sums might show that pattern.
A recording-wide tempo shift predicts agreement across **different
parts of different types** and after removing both end gaps. We
will test these conditions. [#719](../../theories/failed/tempo-scale.md),
[#1291](../../theories/failed/opening-tempo-closing.md) and
[#1377](../../theories/failed/raw-final-gap-within-type.md) asked about
the closing gap within a call. [#1198](../../theories/failed/coda-1198.md)
tested adjustment across days. Here compare two recordings within
one visit after annotation, with no order in time, caller assignment,
listener, behavioral outcome or forecast.

## Exact parent samples

Reuse the two catalogues separately, including all their dates and
no parallel views. Bind every appearance of a date within its source.
The Mediterranean surveys and the Caribbean encounters are disjoint.
Both have been examined, including the parent span results, related
studies and file layouts. No new interval contrasts have been scored.
No fitting, held-out dates or confirmation claim. Print the dates,
including dates without comparisons.

* [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh,
  Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell and the
  Balearic and Hellenic survey teams (2026), OSF W39RM analysed
  codas, CC BY-SA 4.0. Verify med.csv SHA-256
  `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
  Use every valid year, month, day and require nonempty loc, grpvar,
  file and codatype. Use text literally, date plus loc plus grpvar
  as visit, file as recording and codatype as type. Read exact
  decimal intervals.
* [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant,
  Gruber, Gero and Beguš (2026), Project CETI and Dominica Sperm
  Whale Project, Results.xlsx revision
  `3c0fe9dc49c08c315995ae92e4de9045e07f2b82`, SHA-256
  `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`.
  No separate license identified. Use allcodas including hidden
  rows with integral codaNUM2018 from 1 through 4930, integral Date
  from 2005 through 2012 (Excel day zero 1899-12-30) and nonempty
  Unit and REC. Visit is date plus Unit. Recording is REC. Take
  the last whitespace token of ELKI2name, excluding empty labels
  and NOISE regardless of case. Keep 699. Use stored decimal gaps
  rounded to 0.0000001 s, nearest with ties to even.

Require integral nclicks (nClicks on S82R) from 3 through 10 and
all first n−1 ICIs finite and strictly positive before and after
rounding. Within the screened rows drop **every copy** of an
identical ordered gap vector on that date in that area (one area
for Dominica). A form is (type, n). Take every unordered recording
pair per visit and every unordered pair of distinct forms shared by
both recordings. One call per form and recording is enough. No
resampling of individual calls or half-sample splits.

## Measurements and comparison

For each call compute whole span, first gap, last gap and, for n ≥ 4,
the sum of gaps remaining after excluding both ends. For each measure
take the median over calls within recording and form, averaging
the two middle values when needed. Rank the two recordings by each
median, shorter first. Give 1 for agreement of two ranks, 0 for
disagreement, 0.5 for a tie in either. Independent random signs at
fixed magnitudes, including zeroes, give 0.50 in expectation.

For each form pair A,B compare their whole ranks as a replay, their
two first ranks, their two last ranks, and **first A with last B
and first B with last A**, averaging the two orientations. No
conditioning on agreement of the whole spans. Use all pairs and
repeat for different click counts only. In a third analysis keep
only pairs where both forms have ≥4 clicks and also compare the two
interior ranks. This last panel compares all measures on exactly
the same opportunities. A three-click coda would have no interior
and both its end gaps touch the same click.

For each panel and source separately report three means. Primary
averages comparisons per recording pair, eligible recording pairs
per date across visits, then dates equally. Second, give each
eligible recording pair the same weight across dates. Third, give
each elementary form comparison the same weight over the whole
catalogue. Drop empty groups. Each orientation carries half of
its form pair's weight. Show the range under deletion of any one
date, including for the last minus first contrast. Repeated uses
of a recording or form provide no independent trials.

## What would defeat each explanation

Check the all-form span replays against the parent counts and date
means to 0.01 percentage points. Require at least ten main dates,
five different-count dates and five interior dates in each catalogue.
Otherwise withhold the decision. Use equal dates for all thresholds.

1. A common shift requires cross-end agreement ≥55% on all forms
   in **both** sources. Also require >50% on different counts and
   >50% interior agreement on the ≥4-click panel. Each of these
   three scores must remain >50% after every single-date deletion.
   Fail this prediction if any condition breaks. The 55% floor
   carries over from the parents.
2. As a rival, test a single shared boundary, first or last, using
   the ≥4-click panel throughout. In both catalogues require the
   **same** boundary to reach ≥55%, exceed the other boundary, the
   cross-end score and the interior score by ≥5 percentage points
   each, with cross-end and interior both ≤50%. Require the leading
   boundary to beat the other boundary after each date omission.
   Otherwise reject this specific rival. Both predictions can fail.

A positive result could still arise from recorder clocks, different
callers or labels defined using timing. Further work would require
localized callers with clock checks and independently assigned forms.
Independently parse both files and recount by traversing forms first.
No source rows will be published.
