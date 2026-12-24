# Can an intervening search train hide a two-way exchange?

T02 · local plan · 22 December 2026 · @eugeneasib with OpenAI Codex

Exploratory. I know the outcomes in [#649](https://github.com/DenisSergeevitch/whales2human/pull/649),
including the shifted adjacent counts. #385, #401 and #953 inform the
travel and distance cautions. #1092 also considers one clock per tag for
a different signal. No new scores were seen before this local commit.
Neither overnight deployment is fresh. No training or population test.

## Prediction

Suppose the next start on either tag need not be the reply. A search
restart on one tag may elicit a restart on the other, followed by another
on the first tag, each within 0–10 s after accounting for propagation.
Other starts may intervene. Do we find more such disjoint chains at the
recorded alignment than after sliding a whole tag, and specifically at
sound speed? The alternative is each whale's own cycle plus joint activity.
This is a retrospective timing test after the third onset. It uses future
positions, not a live forecast, hearing test or evidence of social codas.

## Recording set

Reuse #649's S299R table and reader (check digest, duplicate and empty
rows, time origins and tag assignments). July 1–2 and 5–6, 2017, sw17_182a/b
and 186a/b respectively. Keep midnight crossings, directions, annotations
and all views together per deployment. Windows [62236,108052) and
[83338,128792) seconds from first UTC midnight per S101T, S101C and S148M.
Trim **150 seconds** at both ends once before any shift, leaving the old
30 s guard except for at most 2 s. Freeze membership. Use marked regular
search train (RC) onsets, not feeding buzzes. Need all three positions.
Keep missing positions as intervening RC marks for the adjacency control.
No inference from silence. No raw tracks published. Neither attachment
nor direct peaks or actual reception are independently verified here.

## Fixed score

Use either a-b-a or b-a-b in strictly increasing corrected time. Each
leg must take at most 120 s. Subtract the endpoint 3-D chord divided by
1500 m/s from that leg's time. Require residual in [0,10] s for BOTH
legs. Model only. The receiver can move during the delay. The chord to
the new start approximates range, not a measured arrival. Use a sphere
of radius 6371000 m minus depth. Round each travel time to the nearest
microsecond. Input onsets are on #649's millisecond grid.

Add one common integer-microsecond correction d in [-2,+2] s to tag b
for the whole deployment. At a fixed d maximize the number K of chains
with strictly disjoint closed time spans (both directions pooled, no reuse
or interleaving). Earliest finish is optimal. Maximize K over all d,
including exact boundary points. Tie break by smallest absolute d, then
smaller d. Within one packing sort by finish, start and three source keys.
Also give K at zero and the best K limited to three consecutive RC starts
(no other RC in the closed span, including ties). Compute a diagnostic
on nominal clocks counting all triples before eligibility, after timing,
after location and after latency gates.

## How to lose

Move b's starts AND their positions by each signed integer shift of
20 through 120 seconds (202 controls). Repeat the full search, including
the ±2 s optimization, for each shift. Retain the same raw events.
Compare K to the median and the number of shifts at least as high.
Shifts preserve the rhythms and change fine alignment. They also disrupt
shared context. They are dependent diagnostics, not p-values.

Require at least 100 located RC starts on each tag and 100 located
alternating triples per deployment after the 120 s timing limit at zero,
or call that deployment inconclusive. The proposed excess requires K
strictly above the median and at most 10 of 202 controls tying or beating
it on BOTH deployments. Retire this detection rule on a supported miss
on either. Also require K above the best consecutive-only score and a
larger K-minus-shift-median than fixed 30/38 s and 750 and 3000 m/s on
each deployment. Failing specificity alone leaves attribution open.
Check omitting each UTC hour of starts (no new edge trim). A candidate
must stay above its shift median in every deletion.

## Falsification and direction

Reversing the start timestamps while carrying their positions should
reproduce K exactly with the clock sign reversed. Prove and test it.
An asymmetric secondary test requires the second residual to be at least
2 s SHORTER than the first. Compare with at least 2 s LONGER, optimizing
each separately. For a shortening pattern require more short than long
and a short-minus-long difference above at least 192 of 202 shifts in
each deployment. Cannot rescue the first test. Neither proves cause.

Stress the main score at 1400 and 1600 m/s, 5 and 20 s latency ceilings,
zero clock correction, and 1 and 5 km position allowances per endpoint
(widen each residual band by 2e/c, an outer bound, no joint fit of errors).
Report deployment, orientation, counterexamples and the effect of deleting
hours. Verify with separate code, small exact cases and planted returns.
Stop at these tests. No other cutoffs to rescue a miss.
