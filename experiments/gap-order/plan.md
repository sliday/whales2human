# Does moving the longer of the last two gaps to the end predict a handover?

23 December 2026 · T02 · @eugeneasib with OpenAI Codex · exploratory
analysis plan, fixed locally before scoring. Data reused, no reserved test.
[Shared rhythm](../../theories/current/shared-rhythm.md) ·
[Sources](../../SOURCES.md#s19a-retagged-deployment)

## Why this test

The [last-gap comparison](https://github.com/DenisSergeevitch/whales2human/pull/1762)
reports a tendency for the longest gap to end a coda. On overlapping Dominica
recordings [#240](https://github.com/DenisSergeevitch/whales2human/pull/240),
[#689](https://github.com/DenisSergeevitch/whales2human/pull/689) and
[#1290](https://github.com/DenisSergeevitch/whales2human/pull/1290) already
tested final stretching, return identity or latency. Here hold the pair
of gap sizes roughly fixed and distinguish earlier entry by another role
from less continuation by the first. Keep cases without a marked entry.
This also checks whether there are comparable cases for the strict maximum
question. We inspected cue counts **before** choosing the design. Few maxima
are penultimate. Hence compare the order of the last two gaps in all
eligible calls, with the strict maximum version as a separate check.

A coda is a marked click group. A is its local Whale label. B is any other
label within that REC, not necessarily one animal. A handover cue predicts
a greater chance of B entering first AND earlier B entry after a longer final
gap. A merely pausing can raise the first measure without the second.

## Rows and clock

Primary input S19A retagged.csv (SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
Sensitivity S01 sperm-whale-dialogues.csv
(1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2).
One view per date, with sw prefix, in order.

- 2014 Apr 16 106a, Apr 24 114b, Apr 29 119b.
- 2015 Mar 2 061b, Mar 19 078a, Mar 26 085a, Mar 31 090b,
  Apr 1 091b, Apr 7 097a, Apr 10 100b.
- 2016 Apr 12 103a (S19A only), Apr 24 115b, May 12 133a, May 13 134a.

All dates have been used. Keep later dates and other views out of any
training, no fitted parameters. The tables describe mostly the same events.
Use REC[:6] as tag. Group by REC, sort by numeric TsTo and CSV row number
(header = 1). In seconds on the same tag, no clock correction. Round each
time, Duration and ICI independently to nearest microsecond, half up.
Use all starts with positive integer role and nonnegative Duration as
context even if ICI values are missing. No deduplication across REC.
Use s = TsTo, t = s + Duration. Exclude anchors in this order.

1. Not the selected tag. Not 4 to 41 clicks in S19A or 4 to 29 in S01,
   nonpositive or missing active gaps, or gap sum differing from Duration
   by over 2 ms. Use only the first nClicks minus 1 gaps.
2. If t + 2 s exceeds a suspected detachment time minus 30 s, drop it.
   Times from experiments/dive.py for the chosen views are 106a 30655,
   114b 23390, 119b 31620, 061b 26830, 078a 35600, 085a 34260,
   090b 32485. Attachment elsewhere is unverified.
3. No start in this REC at or before s − 3 s, or no start at or beyond
   t + 2 s. This retrospective window requirement selects ongoing annotated
   exchanges. An interior blank still means no mark, never known silence.
4. Any other row in the REC intersects [s,t], endpoints inclusive.
   Discard same-onset ties too. End grouping, caller marks and coverage are
   retrospective. No claim about a real-time forecast or heard arrivals.
5. Difference between last and penultimate gap smaller than 2 ms in
   absolute value. Call a positive difference L, a negative one P.

## Matching without outcomes

Match L to P one-to-one within REC, same role and nClicks. Require starts
at most 120 s apart, absolute log ratio of Durations <= log(1.25), and
each of the sorted last two gaps within a factor 1.35 between calls.
In the strict variant require the longer of those two to be strictly
greater than every earlier gap in **both** calls. In all variants use
a signature of earlier gaps in order followed by the two sorted gaps.
Distance = sum of absolute natural log ratios across signatures divided
by gap count + absolute start difference in seconds / 120 + 0.25 times
the sum of absolute differences of two prior counts (A and B starts
in [s−3,s), each capped at 3). Sort edges by distance rounded to 10 decimals
(Python round), then L row, P row. Take each if neither row has been used,
no replacement. No matching on the next role or time. Retain all pairs
irrespective of outcomes. Overlapping outcome windows can share a future
mark. Cluster by date and repeat with nonintersecting windows.

## Endpoints and decision

For each cue look at all start marks in (t,t+2 s] within REC.
First label wins, simultaneous earliest A and B count half each.
No mark gives zero for both. Also measure each role's wait to its
first mark, capped at 2 s including missing marks, irrespective of
intervening activity. Report B-first, A-first and no mark, any B and
any A, plus both capped waits. Main contrasts in pair means are
B-first probability L minus P and B wait P minus L (positive = faster).
The accompanying A outcomes distinguish stopping from inviting.

Average pairs within date, dates within a block and blocks equally.
Pool dates <=3 days apart transitively on the fixed calendar above
(090b+091b, 097a+100b, 133a+134a). Omit dates and blocks with zero pairs.
Report per-date and pooled counts. Show each leave-one-block-out result,
and the exact fraction of all 2^k block sign flips with mean >= observed
within 1e-12 per endpoint. This is a symmetry reference on reused dates.
Repeated whales may violate block independence. No causal inference.
Require >=40 pairs in >=6 blocks for a decision. A candidate needs both
>=5 percentage points B-first and >=0.10 s earlier B, each one-sided
sign-flip fraction <=.05 and both effects positive after dropping any
one block. Otherwise retire that quantitative prediction if supported
by enough pairs and call insufficient support inconclusive. Apply the
same rule separately to strict maxima, with no rescue by secondary checks.

Sensitivity checks (one change at a time, descriptive only).

- S01 and S19A on their 13 common dates, with the same rules.
- S19A nonintersecting response windows. In greedy edge selection also
  reject a pair if any two response windows in it or against retained
  windows in the same REC overlap (end times less than 2 s apart).
- S19A with a stronger ratio of longer to shorter >=1.20 in both calls.
- S19A closer shape. Require each earlier gap also within a factor 1.35.
- S19A require identical two capped prior counts, same matching otherwise.
- Time reversal control on the primary pairs. Substitute the latest start
  in [s−2,s) for the next one and measure waits backward from s. Earlier
  differences cannot be responses to the ending. Report descriptively.

Publish only aggregate outputs and code. Check row digests and main
contrasts with a separately written implementation. Inspect informative
pair examples and record deviations. A new independent test would require
verified senders, listener histories, movement and continuous audio with
confirmed arrivals and separate evidence of boundaries.
