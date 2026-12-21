# Do fast openings beat the other whale's prior descent and posture?

T01 · @vezmenov with OpenAI Codex · exploratory.

[@Takexito's #325](https://github.com/DenisSergeevitch/whales2human/pull/325)
reported 12/12 correct vs 10/12 from the other whale's speed. The
two disagreements are known (S01 rows 1532 and 2061), as are the
exclusions. The [paired descent example](../theories/current/paired-descent.md)
shows steep pitch even below the speed threshold in one caller.
Test for this on the **recipient** before sound onset and carry the
same comparisons to the omitted 2016 Jocasta/Jonah pair. Joint
departure is the rival. W02 itself forecasts only the caller.

I read #325's plan, method and results, W02 and the pressure
and coda alignments for [#305](https://github.com/DenisSergeevitch/whales2human/pull/305).
I have seen older profiles, coda annotations and dive outcomes for
other questions, including the 2016 depth figure. I have not scored
the posture rule or the 2016 pair for this task. All dates are spent.
No fitting, threshold selection or pooling the 2016 test with #325.

1. Reconstruct the six pair dates in #325 with S01 and Jacobs et al.
   S06 pressures and pitch. Use 106a/b, 119a/b, 078a/b/c, 090a/b,
   091a/b and 100a/b. Follow their exclusions. Calibrate each pair
   using equal counts ≥5 with first four gaps within <2 ms and
   the median offset in the unique modal nearest-second bin with
   ≥5 links. Block both role-1 copies across same-day tags matching
   length and all gaps within 2 ms in the caller's excursion history
   through click five on either tag. Check numbers and row identities
   against #325 before interpreting a disagreement.
2. Use first eligible wearer coda per excursion by onset. Require
   ≥5 clicks, positive gaps, no click within 2 ms of another row
   on that tag and both wearers deeper than 10 m at click five.
   As in #325 select A before checking B. Require 1,205 s coverage
   from click five, excluding a final uninterrupted shallow run.
   Use their release flags minus 30 s. Use floor indices, trailing
   five-sample median pressure, first raw sample set to second.
   Excursions are separated by sustained visits at ≤10 m for ≥5 s.
   Predict no such visit starting in B's next 1,200 s from click
   five iff the first four gaps total <500 ms. Per A event and
   recipient, score the acoustic prediction against B depth.
   Annotation, whole-row exclusions and clock fitting use hindsight.
   Require a separate prefix check before discussing availability.
3. B speed predicts staying down if ≥0.9 m/s from six seconds to one
   second before the mapped first click. Posture predicts staying down
   if that speed qualifies **or** B median pitch over the one second
   ending one second before the first click (open left, closed right)
   is ≤−45°. Also compare speed on either animal. These three rules
   have no access to the opening. Count correct decisions, discordances,
   individual misses and ranges leaving out each date. Report the two
   disputed pitches even on a loss. Stress offsets by ±1 s, rechecking
   B eligibility and outcomes. Compare the pitch rule at −30° and −60°
   as fixed sensitivities. Do not select among them.
4. Separately test 12 May 2016 (133a/b). Following
   [#295](https://github.com/DenisSergeevitch/whales2human/pull/295)
   and #305 subtract 7446.3355 s from S01 adult timestamps and check
   against S19A. Retain the calf single for conflict checks. Require
   the nine mutual unique ≥4-click matches (adult focal and calf
   nonfocal, equal length, all gaps within 2 ms), use their exact
   median offset. Also report the #325 clock rule and the uncorrected
   mapping. Use native rates 10 and 12.5 Hz, round required sample
   counts up. Use the same thresholds and sensitivities in both
   directions. Count a shallow B as excluded. Do not force a score.
5. The narrow claim about the two disagreements fails if posture
   matches both without new errors. Any 2016 error contradicts a
   perfect extension. A candidate advantage needs at least four
   sound-only wins on two dates, positive net wins over posture
   and either-speed under each omission, plus a net advantage on
   the separate pair with both types of opening. Otherwise withhold
   generalization. Check each main win or loss with direct indexing,
   independently recount the cues and seek a unique different-role
   copy on B matching the first four gaps (<2 ms) and onset within
   200 ms. Recheck conflicts on A through click five only. Distinguish
   recorded evidence from hearing, true source and causal response.

Replay from the root with python3 -I experiments/calf_stay.py DATA.
Keep the original data external and record any discrepancies.

## Input exception before scoring

The S06 MAT variable lists show pressure but no pitch on 100b
and 133b. Keep all eligible pressure comparisons, report missing
pitch and abstain on the posture rule for such recipients. Never
infer a level orientation from missing data. Compare on common
support only. Follow #325 code's strict <2 ms conflict test and
inclusive ≤2 ms duplicate rule. For prefix eligibility repeat the
selection using only each candidate's first five marks and
competing marks through its fifth. Duplicate and offset checks
remain retrospective. No posture or new pair forecast examined.

## Challenge after the first score

I recovered all 12 results. Posture missed both. Either animal's
speed sufficed for 12/12. Only six of the 12 cues had an apparent
non-wearer prefix on B and neither disagreement did. At 2061, B
was actually moving up at 1.04 m/s and pitched +42°. No 2016
recipient qualified. The immediate pressure path at the disputed
events has not been measured here.

- For each disagreement report A and B depths and B's shallowest
  trailing depth in the first minute from the fifth click. Find
  the first ≥5 s run of B speed ≥0.9 m/s (trailing five-second
  change) starting within that minute. Include the most recent
  preceding five-second shallow visit and nearest S01 onset on
  B. A prior departure may already have occurred. Inspect the
  10 m boundary by checking all 12 outcomes at 5 and 15 m, with
  original selection fixed. No alternate primary threshold.
- Can B alone identify a long excursion before the cue? Without
  fitting, check three obvious indicators on all 12. B already
  deeper than 50 m, or ≥60 s since B left its last five-second
  shallow visit, or its peak depth over the previous minute
  exceeded 50 m. Use only samples through one second before
  the first click and abstain if a history is missing. Report
  each alone and with B speed. Do not select among them.
- Check reception with the six matched prefixes separately,
  substituting B's own marked times and gap sums where possible.
  Compare to 20 wrong alignments at ±1 through ±10 s. Count
  nearby competing marks. No link is evidence of missing
  corroboration only. Report individual 2016 exclusions.

## Depth and travel after the history check

Speed or >50 m on B alone gives 12/12. The two errors for B speed
have pre-onset depths of 589 and 890 m. The gap between A and B
depth at click five exceeds 450 m in both. Report the full range
of in-sample separating depths at −1 s as a description only.
Stress the fixed 50 m plus speed rule at ±1 s, ±5 s and ±30 s,
holding original labels and cases fixed. Use both clock directions.
Also check the 60 s progress by ten-second intervals.

At both disputed calls, compare depth at A's first click with
the closest B depth from the mapped first through fifth. At
1,536 m/s as in Jacobs et al. S06 and a faster 1,600 m/s scenario,
how much time is left before click five for a direct vertical path?
Give the nominal shortfall and a sensitivity allowing 20 m less
separation. Report the spread of acoustic offsets and how far the
nearest anchors lie from this event. Do not equate a lag inferred
from other calls with a synchronized emission clock. These are
conditional scales, never proof that a click did not arrive.

## Correction on 21 December 2026

We found pitch in both files from the [original manifest](calf-stay.sha256).
The [input exception](#input-exception-before-scoring) above records the initial assumption.
We checked 382,230 finite samples on 100b and 411,041 on 133b.
Neither date contributed a scored case. See the [replay and exclusions](../theories/failed/within-tag-turn.md#pitch-correction).
