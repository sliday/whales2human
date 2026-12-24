# Can a recording win four speed comparisons on eight distinct codas?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

The median rankings in [#1882](https://github.com/DenisSergeevitch/whales2human/pull/1882)
and [#1899](https://github.com/DenisSergeevitch/whales2human/pull/1899)
agreed across forms in 64.35% and 58.90% of date-balanced comparisons.
Some comparisons used only one call per cell. If the difference
extends across calls, the same file should win for both forms twice
on disjoint calls. Require both frequent four-way agreement and an
advantage over opposite, equally repeatable rankings. This differs
from testing the ends of a call or changing the weights of the old
medians. There is no assumed time order, identity assignment,
prospective forecast or inference about what a whale heard.

## Reuse both original cohorts separately

Both parent results, study logs, related work, the source ledger,
[issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and file layouts have been seen. No outcome for disjoint draws has
been calculated. Use every parent date, with no fitting or holdout.
The two areas share no encounters with one another. Within each
source keep a calendar date together across recordings, groups and
areas. Include no parallel exports of the same encounters, including
S01 and S28V. List all dates in the replay.

* [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant,
  Gruber, Gero and Beguš (2026), Dominica Sperm Whale Project and
  Project CETI. Verify Results.xlsx at revision
  3c0fe9dc49c08c315995ae92e4de9045e07f2b82, SHA-256
  eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29.
  No separate license identified. Read allcodas including hidden
  rows. Require integral codaNUM2018 from 1 to 4930, integral Date
  in 2005–2012 (Excel origin 1899-12-30), nonempty Unit and REC.
  Visit is date plus Unit, recording is REC. Type is the last
  whitespace token of ELKI2name. Drop missing types and NOISE
  ignoring case, retain 699. Round stored decimal gaps to 0.0000001 s
  with ties to even before summing and screening for duplicates.
* [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh,
  Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026),
  Balearic and Hellenic survey teams, OSF W39RM analysed codas,
  CC BY-SA 4.0. Verify med.csv SHA-256
  67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71.
  Require a valid year, month, day and nonempty loc, grpvar, file
  and codatype. Visit is date plus loc plus grpvar, recording is
  file, type is codatype. Use exact decimal intervals.

Keep identifiers literally. Require integral click count n from
3 to 10 and finite positive first n−1 ICIs before and after any
rounding. Drop all copies of an identical ordered interval vector
within a date and area (Dominica is one area). Span is the sum of
these n−1 gaps. No source records distributed.

## Two comparisons per form

Take every unordered pair of recordings A,B per visit. Retain
forms (type, n) with at least two calls each in A and B. Take
every unordered pair x,y of retained forms. For each form draw
two ordered distinct calls uniformly from A, and independently
two from B. Compare the first A span to the first B span and the
second A to the second B. Draw independently across forms.
Average **all** allocations, with eight different calls apiece.
For one form with m and k calls there are m(m−1)k(k−1) ways.

* C is the probability the same recording has shorter spans in
  all four comparisons.
* O is the probability both comparisons favor A in one form and
  both favor B in the other.
* Any tie is neutral, as is any strict reversal within a form.
  Report ties separately, counting them first. Keep every
  allocation in the denominator. The signed excess E = C − O is
  in [−1, 1].

Reversing both winners for one form interchanges C and O. Thus
the reference for C conditional on each form's repeatability is
(C + O)/2. Four independent fair signs would instead give 1/8
for C. For untied draws E alone reduces to the product of the
two single-comparison directional imbalances. For that reason
require a minimum **absolute** C as well as positive excess.
Neither draws nor file pairs are independent trials.

## Weights and decision

For all pairs and separately for pairs with **different click
counts**, average over form pairs per recording pair, recording
pairs per date across visits, then dates equally. Drop empty
groups. Also display equal recording pairs across dates, equal
elementary form-pair comparisons across the catalogue and equal
eight-call allocations pooled across comparisons. Only the first
weighting enters the decision.

For each panel randomize the sign of each (date, form) independently,
using one sign for every appearance in every recording pair on
that date. This preserves each form's internal repeatability and
dependencies from reusing it. It tests exchangeable directions,
which can fail with label or recording bias. Use 9,999 draws with
Python random.Random(1882) restarted for each panel, sorted keys,
getrandbits(1) for each key. Compare randomized date-balanced E
to observed E, one-sided inclusive with tolerance 1e-12, adding
one to numerator and denominator. Also report positive, negative
and zero dates, a descriptive one-sided exact binomial sign tail
on nonzero dates and ranges dropping one date. Repeated animals
can violate independence even across dates.

Require at least 10 main and 5 different-count dates per source
as in the parents. With insufficient support in either, withhold
the joint decision. With support the prediction fails if either
source has main C below 20% (one unanimous win in five), main E
below 5 percentage points or different-count E at most zero.
These are practical floors chosen for this study. A candidate
also requires main randomization p ≤ 0.05 in **each** source and
positive E after every single-date omission in both panels of
both sources. Otherwise unresolved. This is an exploratory
conjunction on reused data. Clock differences, caller assortment
and type definitions using intervals remain competing explanations.

## Replay

Use Python 3.11+ standard library from the repository root. D is
an external data directory. Independently parse both inputs and
recount the comparisons using a different enumeration.

```sh
python3 -I experiments/tempo-repeats/run.py "$D/S82R/Results.xlsx" "$D/S782M/med.csv"
python3 -I experiments/tempo-repeats/check.py "$D/S82R/Results.xlsx" "$D/S782M/med.csv"
```
