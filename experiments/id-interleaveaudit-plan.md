# Which two of four ungrouped late marks continue prefix A?

Exploratory extension of [#2159](https://github.com/DenisSergeevitch/whales2human/pull/2159).
Its two late doublets were grouped. [#1472](id-bootstrap.md)
classified four-mark patterns without two early templates and
[#1519](id-joint.md) used grouping followed by catalog naming.
Here supply two early doublets and four later times in chronological
order. We know two later marks belong to each prefix. Predict the two
for A, the earlier-starting prefix, with six possible assignments.
No supplied late grouping, animal labels, hearing or behavior. The
annotations determine eligibility, so this is retrospective by the
last cut. No results of the concurrent grouped-doublet test used.

## Inputs and exclusions

Use #2159's 15 S07 pairs across four dates. Reuse its #2144 clocks
and exact common PCM, different labels, same type, positive span
overlap. Drop duplicated windows, marks within 441 samples inclusive
of another row's mark and marks outside [1764,end−441) on the shared
cut. Require four surviving per side. Take first and last two with
>=2205 samples between latest early and earliest late mark.

Separately use the 27 S04 and 33 Remote files of #1472, channel one.
First worksheet numeric times, S04 after header and first four columns.
Round to native samples and keep first identical timing row. Require
positive original span overlap. Drop marks within 10 ms inclusive
of any other row, require four remaining per row and take first and
last two. Require >=50 ms between early and late sets. Greedy worksheet
pair order without row reuse. Timing-only support known before scoring
is 60 S04 and 93 Remote including 10 and 30 start-order reversals.

For all panels require distinct nonoverlapping 10 ms cuts at −2 ms
(round offsets and length), and full context 30 ms earlier. Drop
repeated full channels and later pairs reusing any selected PCM cut,
in lexical file then row order. Require nonzero demeaned norms of
signal and background. Exclude absolute amplitude >=.999 anywhere
on any signal cut, also report inclusive. Count coverage. For Remote
use #1472 same-year chains within five file numbers and documented
109/116, 184/192 and 205/221/225 sets. S04 group by May day and S07
by date. Check sensitivity retaining only the first pair per file
(or per clock on S07).

## Decision at last mark plus 8 ms

Demean, Hann, FFT magnitude 3–20 kHz inclusive, unit L2 norm. For
each assignment maximize dot product of early A-minus-B mean vector
with proposed late A-minus-B mean. Repeat for log RMS, and for
spectrum measured 30 ms earlier. Compare two timing rules minimizing
sum across tracks of squared log late-to-early within-doublet gap
ratio, or sum of squared deviations of both assigned late times from
the last early time plus one and two early gaps. Also copy the early
four-mark A/B order onto the late positions. Split exact ties evenly.
Report exact orientation and unordered grouping success separately.

Remote is primary, S04 and S07 separate checks. Average within group
then equally over groups. Require >=20 pairs across >=4 groups and
>=5 reversals in >=2 groups for transfer interpretation. Require
>=60% exact spectral success, >=5 percentage points above each
comparator, positive margins dropping every group, and >1/6 on
reversals. Report reversal (B starts late marks first), stable
order and their exact scores separately. No threshold tuning.
