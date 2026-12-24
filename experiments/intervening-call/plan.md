# T02 · Does the preferred ending switch sides with the incoming role?

2026-12-23 · @Nafarion with OpenAI Codex · exploratory. All dates reused.

In [#1851](https://github.com/DenisSergeevitch/whales2human/pull/1851)
copying B outscored C in all three worksheet panels for A B C D
with different endings at A and C. That observation motivates this
study and cannot confirm it. Even independent draws from the same
distribution p can do this. With q = sum p² and r = sum p³, the
match rate of B with D is q under this filter. C's is (q−r)/(1−q).
B's advantage (r−q²)/(1−q) is nonnegative by the variance of p(X).
Reversing the filter to A differing from B reverses this bias.

Try a direct crossover on conflicting histories. Among the last two
marked trains B C from opposite roles with different ending classes,
does an incoming wearer-labelled D prefer B when B has the same role
and C when C does? One universal lag preference cannot do both.
Persistence of each role's repertoire, shared tempo and annotator
assignment can. No known speaker or recipient. Prospective options
at the supplied D mark are B or C. The D role is a retrospective
stratum, never a real-time predictor. This concerns the ending of D,
not whether a call arrives or the animal's subsequent behavior.

[#422](https://github.com/DenisSergeevitch/whales2human/pull/422)
tested counts, #393, #399 and #1161 opening adjustments. #1805 studies
order and [#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852)
plans catalogue returns, pooled vs separate streams and reversal.
Here the focal contrast is *within* mixed streams, opposite positions of
the same role relative to the incoming mark. No catalogue or reversal
claim. #1841 conditions on all triples, which fixes the answer to
an unstratified two-lag comparison.

## Input and clock

Use the pinned [#1841 inputs and section rules](../fourth-return/plan.md)
including [its reader](../fourth-return/run.py). Repeating the cuts here.

- S19A rows Whale 1 (wearer label) and 2 (pooled other) only, Tag by REC.
  Restore sw061b00 subsections from S01 via unique REC chars 7–9 among
  sw061b marks within .0001 s of TsTo as in half-second/sections.py.
  TsTo onset and first nClicks−1 ICI fields. Dates from tools/encounters.csv.
  Use #1846 roster 106a 114b 119a 061b 078a 085a 090a for early,
  091a 097a 100b 103a 115b 133a 134a later, each with sw prefix.
  Across *all* tags same date mark both valid Whale 1 trains disputed
  if counts agree across tags and each gap differs strictly less than
  .002 s, using decimal seconds. Break at either disputed row.
- S04 27 launch worksheets each its own block. First sheet from row two,
  sorted nonempty click times E onward, skip empty series, count must
  equal A. Omit any sheet with B outside numeric 1 (wearer) and 0 (other).
  Exclude sw140b_Coda_27 and sw143a_Coda_8 (#152). Use sw140b May 20 and
  sw143a May 23 2018. Repeat with sw140a replacing sw140b.
- Anonymous controls only. S62R 33 Remote worksheets, each its own block,
  first sheet all rows with two or more nonblank times in column order.
  CETI22-027 July 9 2022 and CETI23 numbers 70 86 104 109 116 157 184 192
  205 221 225 232 March 1 2 3 4 4 7 10 10 13 13 13 15 2023 by S120 audit.
  Separate remaining 20, no date inference. S05 by Recording across
  SegmentWhale labels, onset TfS, strip trailing missing or zero ICI1–39,
  all one birth event July 8 2023. Unordered catalogues do not qualify.
- For sheets use first mark and successive gaps. Sort by onset then
  original row. Class from last gap divided by mean of preceding gaps
  rounded to nine decimals half even. Below .8 short, above 1.25 long,
  rest middle. Require 3–41 clicks, positive finite gaps. Invalid calls
  break the stream. Split at nonpositive onset steps and steps >10 s.
  Retain consecutive B C D if both prior last clicks at least .100 s
  before D onset. Overlap B with C allowed. Never skip a bad row.
  No outcome if D invalid. D timing, roles and boundaries are supplied
  retrospectively. Annotations can use later evidence.

## Decision and support

In each of 121 and 211 (1 wearer mark, 2 other in unified coding)
with B and C classes different, count D matches to B, C and neither.
Score per opportunity +1 same-role hit, −1 opposite-role hit, zero
neither. Primary statistic the smaller of the two mean scores.
Require positive in both S19A panels and May, staying positive after
deleting any one contributing date and any one known D IDN (skip
0000, 9999 or blank), and beating at least 975 of 999 within-role
rotations on each S19A panel. Compare also 122 and 212 as a pooled
other diagnostic. Report unstratified copy B vs C on all triples.

Before scores count supports by panel, order and day. For each order
greedily take earliest nonoverlapping row triples per block. Give
one-sided exact .05 binomial power for .65 same-role wins assuming
independent decisive triples, and required wins for rejection. Need
at least .8 power and five dates with five disjoint triples each per
order per S19A panel for a strong test. May is a sign check. If sparse,
report a limit and show effects without promoting a discovery.

## Rival explanations

Within each split stream (no artificial chunk boundary) keep timestamps,
eligibility by clock and role slots fixed. Rotate each role's ordered
class string independently by uniform cyclic offsets including zero.
Recompute disagreement and both scores at every draw. Use −1 if an
order has no disagreements. Also uniformly permute within role,
destroying persistence while preserving local repertoire. NumPy
default_rng(1851) restarted per panel and method, 999 draws in draw,
sorted block, stream, numeric role order. Secondary checks switch
to first and last alphabetical tags per date, require B finish strictly
before C, exclude S19A Tag+REC with raw Whale >2, and restrict to no
cross-tag matches across any 1/2 roles (break as above). Preserve original.

On every quartet A B C D with all three prior calls meeting the
same .100 s guard, compare matches to B minus matches to C per quartet,
with no filter, with A different from C, and A different from B.
Also reproduce the May combination of both May 20 tags in #1851 only
for reconciliation. Do not count it as extra evidence. Show expectations
under 999 whole-stream random permutations ignoring roles with filters
reapplied as above. Compare first possible B C D in stream (positions
1–3) with later opportunities. Audit last position only descriptively,
since annotation ends do not give silence. Independently reconstruct
the key counts. Document any changes before the affected scores.

### 2026-12-23 · Before role scores

Primary support fails in both panels. Early 121 and 211 give 73 and
46 choices (54 and 46 disjoint, need 34 and 30 wins, power .680 and
.555). Later 25 and 19 (20 and 19 disjoint, need 15 and 14, power
.245 and .297). March 2 supplies 37/73 and 30/46 early. May 21 and
5 (16 and 5 disjoint, need 12 and 5, power .289 and .116). These
counts use only previous disagreement and role slots. No strong test.

Clarifications for replay. The reader maps raw S04 B=0 to 2. Use
only streams with any eligible triple for draws. For each role
apply a positive roll or permutation of its original indices.
For whole-stream permutations include all those streams, even those
with no quartet. Process sorted keys from the reader and segments in
chronological order. Day and D ID deletions remove outcomes, leaving
histories fixed. Also delete *all* triples that contain an omitted
wearer ID in any slot. Position diagnostics use first j=3 and last
j=stream length (can coincide), separately. No online interpretation
of retrospective role, length, disputed-mark or end screens.

### 2026-12-23 · After primary scoring

The two incoming wearer contrasts are positive on all panels but
May 211 reverses dropping May 23. The primary minimum beats only
876, 792 and 132 rotations out of 999. Now separate the ingredients.

1. On all clock-eligible slots of orders 121 and 211, compute the
   exact expected number of conflicts, own hits on conflicts and other
   hits on conflicts under within-role shuffle. For wearer and other
   class counts n_i,m_i and totals N,M these probabilities are
   1−sum n_i m_i/(NM), sum n_i(n_i−1)(M−m_i)/(N(N−1)M) and
   sum m_i n_i(N−n_i)/(N(N−1)M). Do not take the ratio as an expected
   ratio. For each role's circular shifts enumerate *joint* offsets
   per stream, recomputing conflicts. Report expected counts and the
   number of streams where they can change. Cross-check on small
   synthetic sequences by brute force.
2. Look directly for the other role's contribution. Hold every wearer
   mark fixed and rotate only the other role's classes within stream.
   On the same eligible slots, count how often the other role gets D
   right when copying the wearer gets it wrong. This is an upper bound
   on possible extra hits from choosing between the two. No information
   about D is used to make a choice. Also count correct other calls on
   all slots. Convolve the full per-stream histograms, including zero
   shifts. Give both tails including ties, dates and drop March 2.
   A useful rescue should exceed the 97.5th percentile in both S19A
   panels in 121, when the intervening train has the other role.
   Compare to 211 where it came earlier. A phase shift also moves
   a shared trend and does not randomize identity.
3. Retain only one alternate tag with at least one labelled wearer
   per day for the last-view check (#1837, replace sw133b with sw133a).
   Also require equal B and C click counts, with no condition on D
   count. Separately remove *all* 2015-03-02 data. Show cases with
   D a third ending. No new confirmation on reused data.
