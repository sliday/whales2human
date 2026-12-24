# T02 · A return on the fourth call

2026-12-23 · @Nafarion with OpenAI Codex · exploratory, before scores.

[Call entropy](../../theories/current/call-entropy.md) #1805 tests
order beyond repeats. [Return after switch](../../theories/failed/return-after-switch.md)
tested ABA. [#1735](https://github.com/DenisSergeevitch/whales2human/pull/1735)
matched pause transitions in alternating runs. Can **four** successive
marked trains show a return unexplained by **every** local triple?
Ask whether the final gap returns to its initial relative class
after two distinct other classes, X Y Z X, X,Y,Z all different.
Binary XYYX alone could just count runs of length two. Reversing
time preserves our statistic, so this cannot test a directional message.

This is a conditional description at the fourth marked ending. No
prospective split, forecast, caller attribution, response or recipient
claim. We have seen these recordings in earlier work, including final
gap forecasts in [#1839](https://github.com/DenisSergeevitch/whales2human/pull/1839).
No reservation. Pool roles only within each block. Apparent cycles
could arise from changing callers, tempo drift, missed clicks or
annotation boundaries.

## Blocks and symbols

Follow the [#1839 input rules](https://github.com/Nafarion/whales2human/blob/d21c9877be9241363e70b9c1f6423930070d1c50/experiments/sequence-cue/plan.md).
Use the same 14 S19A dates, both May days and 9 documented S62R dates
as three separate panels. All other S62R files together are a sensitivity
panel without date inference. Also test the July 8 2023 S05 birth
as **one** additional encounter, separate from the March recordings.
No independent animal counts.

- S19A use Whale 1 and 2 only within Tag and REC, restoring sw061b00
  sections from S01 by unique REC chars 7–9 on sw061b within .0001 s
  of TsTo. Use raw TsTo, first nClicks−1 ICI fields and original row.
  Second copy of same recordings S01 only supplies sections.
- S04 use 27 inputs.sha256 launch sheets, each a block, first sheet
  from row two. Omit sheets with any B label outside numeric 0 or 1.
  Sort nonblank click seconds from E onward, skip empty trains, require
  count equals A, take successive differences. Day by tag (sw140b May
  20, sw143a May 23 2018). S62R all 33 paired-opening.sha256 Remote
  worksheets, separate file blocks. First sheet all rows, at least two
  nonblank times in column order, successive differences. In both,
  onset is the first click. Use the [published dates](https://github.com/DenisSergeevitch/whales2human/blob/4d419d66b976ec24bf21ea4d96e37b015898d9d6/experiments/remote-shortage-checks.md#L854)
  CETI22-027 July 9 2022, CETI23-070/086/104/109/116/157/184/192/205/221/225/232
  March 1/2/3/4/4/7/10/10/13/13/13/15 2023.
- S05 use pinned Haifa CSV. Block by Recording across all SegmentWhale
  labels. Onset TfS. Strip trailing zero or missing fields from ICI1–39.
  For every source sort by onset then original row within block.
  Valid means 3–41 clicks with positive gaps. Invalid trains break
  the string. Split before any adjacent onset gap >10 s (local activity
  scale of #1839). Allow overlap. All times in recorder seconds.
- Let r be the last gap divided by the mean of all earlier gaps,
  rounded to nine decimals before thresholds. Classes 0 below .8,
  2 above 1.25, 1 otherwise. The reciprocal margins separate strong
  shortening and lengthening. No thresholds fitted. Take disjoint
  pieces of 24 calls from the beginning of each string, keeping any
  final remainder of at least four. Count all overlapping four-call
  windows **inside** pieces, even if their first three agree.

## Exact comparison

Within each piece keep its first and last pair and the counts of all
ordered overlapping triples. Enumerate every admissible symbol string
with equal weight by appending a symbol that consumes one remaining
triple starting at the current pair. Identical copies are indistinguishable.
Count completions by number of XYZX hits. No triple across a piece
boundary can change given the endpoint pairs. Under a homogeneous
second-order Markov law per piece, conditional on the margins and
piece length, all those strings have the same probability. References
for conditional inference include [Besag and Mondal](https://doi.org/10.1111/biom.12009).
Timing and speaker positions are not preserved. Treat independence of
pieces as a model assumption. Report all windows, movable pieces
(range of hit counts positive), their dates, attainable range, observed
and expected hits, inclusive upper tail for summed hits via convolution
of normalized histograms, plus date deviations and deletion checks.
No clickwise tests. Compare the attainable tail at maximum and power
against weighting every legal string by 2^hits (model illustration only,
reject at inclusive .05). Also show exact conditional randomization
via 9999 independent draws per piece, NumPy default_rng(2302), panels
S19A, S04, dated remote, undated, birth in that order, sorted by
(date, block) and piece order. Draw by inverse CDF, one uniform per draw
even if fixed. This checks the calculation.

For a candidate require at least five movable dates in S19A, positive
deviation on a majority of movable dates, positive total after removing
any date and upper tail <=.05. Require positive deviations on both
May dates, the birth and dated remote in total, with at least two
movable remote dates. If a support requirement fails, report insufficient
resolution for that part. Otherwise retire failures. Controls cannot
rescue the primary test. Always report each separately.

## Falsifiers

On each timed panel repeat the exact calculation separately for
12-call pieces, dropping adjacent identical symbols (one symbol per
maximal run, then rechunk at 24), splitting before consecutive trains
that overlap (later start strictly before previous end), and using
counts instead (3–4, 5, 6+). In S19A also isolate role 1 and separately
role 2 before constructing strings. For sensitivity drop all blocks
containing each known role 1 IDN in turn (ignore blank, 0000 and 9999).
No imputation of identity. Check whether an unmarked final click would
matter by removing the final gap from every train, breaking where fewer
than two gaps remain. This is a different shape measure. Verify short
cases by brute force and independently reconstruct the primary counts.

### Before scoring · implementation conventions

Use decimal values as printed by Python str for worksheet numbers.
Round the ratio half to even. Block order for S19A is (Tag,REC,restored
part), for other panels lexicographic filename or Recording. Retain
unknown dates as one pooled group. A movable date contains at least
one movable piece. Report minimum and maximum possible hit totals
as well as the upper tail at the maximum. For simulation take the
smallest count whose cumulative probability strictly exceeds the
uniform. Report (1 + draws >= observed) / 10000. Check whether all
admissible strings have the same score before rating a negative result.

All 27 launch sheets include four sw140a as well as sw140b on May 20.
Both tags on that date are included per the 27-sheet rule. Trailing
NaN fields count as missing. Internal missing values break the string.

## After primary scores · What is left free?

Only one S19A piece can change its XYZX count. S05 has 96 hits
against 94.94 expected. Neither supports a strong cycle claim.
Check what other end matches the same margins can resolve. Separate
XYYX with Y different from X (return after a run of two), XXXX
(persistence), and total X..X (any middle symbols). Use the identical
pieces, histogram and weights with each hit definition separately.
Compare both tails and show power under the original illustrative tilt.
These descriptive checks cannot rescue XYZX. A run effect cannot
establish combination meaning.

Try the same primary and three diagnostics in two much larger catalogues.
This is a test of **catalogue order only**. Neither the
[S02 dictionary](https://osf.io/download/2jhd4/) nor the
[S782M dictionary](https://osf.io/download/tnj3z/) guarantees clock
order. We know the row counts, sorting issues and duplicate block.
Use S02 v2 and S782M analyzed codas pinned in SOURCES. Drop year-only
dates. Group by date, loc, grpvar (S02) or file (S782M) and all
characters before the numeric suffix of coda_number or codanum.
Require unique integer suffixes in group. Sort numerically and break
at any missing number. Use first nclicks−1 ICI fields, break strings
at invalid entries. Drop S782M file 18 (a duplicated block) and
repeat omitting file 22 too. Repeat on groups already increasing in
input row order. Keep the two catalogues separate. Report deletion
by date, also omit each S02 clan including unclassified (drop whole
groups containing that clan). No cross-population inference.

## After seeing XYYX · Is the excess just run length?

The secondary XYYX comparison gave 78 vs 65.36 in S19A, 18 vs
17.77 in May, 10 vs 7.57 on dated remote, 317 vs 290.30 in S05
and 623 vs 582.83 in S02. XXXX also rose on several panels.
[Rapid doublets](../../theories/current/doublets.md) concern buzzes,
[#1741](../../theories/current/count-repeat-transfer.md) count mismatch
and [#1805](../../theories/current/call-entropy.md) shorter patterns.

A mechanical explanation is available. For each symbol, let D be
the number of its runs of exactly two, **including edge runs**, P
the number of identical adjacent pairs, T identical triples and Q
identical quadruples. Then D = P − 2T + Q by summing over runs.
P and T are fixed. Every extra Q implies one extra D. An internal
D yields XYYX whenever the neighbors match by chance.

Within the same pieces compare XYYX to strings with identical first
and last pairs, identical ordered triple counts, **the same lengths
of the two edge runs**, and the same number of identical quadruples
per symbol. This fixes internal doublet counts per symbol. A single
run piece stays fixed. Count only excess returns still possible under
these constraints. Use the same exact upper tail, power, movable
support and date checks on all five timed panels and both catalogues.
No revised success rule. Check this by independently conditioning on
the actual multiset of run lengths per symbol. These tests should
give identical relative weights because allocating lengths >=3
within each symbol among its internal long runs has constant
multiplicity given the constraints.

Report separately the direction of the original and conditioned
XYYX deviation on each panel for 12-call pieces, excluding overlap,
counts, trimming and S19A roles/ID deletions as in primary (no
overlap screen or role checks for catalogues). Count role patterns
of observed S19A XYYX windows by ordered roles, no inference of
identity. Show deletion of each S05 recording and each undated file.
Report sensitivity to keeping already increasing ID groups, omitting
file 22 and each clan. These are descriptive explanations. Several
outcomes and data cuts are already known. Improve numerical stability
of the optional power diagnostic by tilting before convolution because
final tilting underflowed for S02 end matches. No change of primary rule.

## 2026-12-23 · Corrected views and role mixing

[Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1841#pullrequestreview-6471747927)
identified duplicated tags and independently located the sole movable
S19A piece. Preserve the original but use one view per date going
forward. Choose the first tag alphabetically per date before eligibility,
also repeat with the last. In May use the tag prefix before underscore,
retaining all its eligible sheets. Where a role is assigned, mark
both S19A Whale 1 rows uncertain whenever another tag the same date
has a Whale 1 mark with equal count and every gap within .002 s
(strict, Decimal), valid trains only. Count cross-tag matches across
roles too. Omit sw140b_Coda_27 and sw143a_Coda_8 from May role
analyses. Break at disputed marks rather than bridging. Repeat pooled
cycle and both XYYX checks on single views, also with disputed calls
breaking the stream, and recheck isolated roles, overlap and ID drops.

In the initial S19A result 50 of 78 XYYX have role order ABBA or BAAB.
Test the rival of independent persistent streams interleaved by the
observed start schedule. On corrected S19A and S04 (first and last
views separately, no disputed marks), keep pieces and role slots fixed.
Within each 24-or-shorter piece rotate each role's shape sequence by
every possible cyclic offset independently, including identity, with
equal weights. A missing role contributes one offset. Convolve the
XYYX count per piece as before. Also score only windows in which
the outer roles coincide and the two inner roles share the other label.
Report how many XYYX hits came from such windows and their observed
denominator. These rotations preserve each role's circular shape order
and the role schedule, not pooled triples. This is a separate rival,
not a new success criterion. For S19A also repeat dropping any block
with a third raw role. Role restrictions cannot show true identity.
