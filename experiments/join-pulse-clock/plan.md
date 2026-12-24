# Could the pulse difference be measured before the other start?

24 December 2026 · @Serouce with OpenAI Codex · timing audit of
[T-737](../../theories/current/wearer-join.md) on spent dates.
First commit, before computing any prefix counts or fits.

[The closest comparison](https://github.com/abarsegov/whales2human/blob/f7b3f2ff34390885c582c3c86cdd1cd16c917b46/experiments/known-intervals.md)
classified whole calls on these same Dominica tags. A difference already
measurable from the *same onset* before the annotated wearer starts
would distinguish timely evidence from an assignment that needs later
clicks. Keep the original one-second clock. A predicted wearer start
cannot help classify its own cue.

**Primary prediction.** A majority of the 159 starts with a measured
dissimilar onset retain at least one such onset under the three-click
rule below, including the attachment screen. A count of 79 or fewer
defeats this prediction. This is a census of specified annotations.
Report the finite count, the result excluding each date, and each loss
stage. Do not infer a population rate. Three clicks permit a median
resistant to one extreme measurement. One reading and two readings are
separate sensitivities. This is a chosen evidence standard, not a
reaction threshold or a requirement for what whales can perceive.

**Secondary question.** Does the pulse contrast improve conditional
prediction beyond the opportunity to measure it? The strongest rival
is timing alone. Longer lags give more time to see three clicks.
Clustered call starts, recording conditions and role errors may also
produce association. Preserve the time of each opportunity in the
comparison. No secondary statistic changes the primary decision.

## Scope fixed before the count

Previously seen: the published 2.54 association, 159 measured-dissimilar
starts and 2.119 adjusted hazard ratio, the [T-889](../../theories/current/content-match.md)
opening-gap split, [T-748](../../theories/current/caller-audio.md)
pulse errors, and the S19A example and attachment problem in
[#2553](https://github.com/DenisSergeevitch/whales2human/pull/2553).
[T-1297](../../theories/failed/join-opening-match.md) asks about matching
gaps *between* clicks. [#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538)
checks double marks. Here the comparison uses pulse intervals **within**
clicks, with a time limit on the measurements on both sides. I checked
the source schemas, versions and date groups. No new holdout, no
restriction to the seven dates of #2553.

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
for all calls and Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
only for dates, DSWP field observations. Verify both files against
[wearer-join.sha256](../wearer-join.sha256) before use. Link only.
Read the [deployment table](../behaviour-labels/deployments.csv) of
T-1632 derived from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture).
No raw movement or audio is required. No recordings reserved.

Group every tag from a date together. Look up S19A `codaNUM2018` in
S01 `DominicaCodas.csv` (last value per key), parse day/month/year with
/ or - and take each tag's modal matched date. Use that date for
unmatched calls on the tag. Halt on conflicting or absent tag dates.

| Dates in one year | Tag suffixes by date, in order |
|---|---|
| 2014-04-16, 04-24, 04-29 | 106a/b, 114a/b, 119a/b |
| 2015-03-02, 03-19, 03-26, 03-31 | 061b, 078a/b/c, 085a, 090a/b |
| 2015-04-01, 04-07, 04-10 | 091a/b, 097a, 100a/b |
| 2016-04-12, 04-24, 05-12, 05-13 | 103a, 115b, 133a/b, 134a |

## Rebuild the published denominator

Use [T-737's plan](../wearer-join-plan.md) and [reader](../wearer_join.py)
at main `b4ffc9fb2`. Preserve its retrospective case selection throughout.

1. Work on each tag in file seconds, no cross-tag offset. Read `TsTo`
   and sum the first min(40, nClicks−1) ICIs as exact decimals in order
   until a nonpositive gap. Reach is the last known click. End is known
   only with all n clicks and n ≤ 40. `Focal` 1.0 is wearer, 0.0 other.
   Blank 133b supplies no intervals. Flag **both** rows when a wearer
   row and any other tag's row that date have equal n and every stored
   gap differs by ≤2 ms. Keep flags fixed across checks.
2. Order rows on a tag by start, then CSV line. Cluster across gaps of
   at most 30 s from the running maximum reach. A complete wearer end E
   opens an interval. Follow until the first of E+60 s, cluster's last
   reach, or the next wearer start in that cluster strictly after E
   (event, including ties with the first two limits). A flagged start
   in (E, stop] censors there. Each incomplete other call blocks
   [reach, reach+7 s), censoring at its left edge strictly inside
   follow-up. Exclude an origin overlapping a flag in [E−60, E]
   (flag start through reach), with next wearer start ≤E, blocked
   at E or with no positive follow-up.
3. Each start with elapsed wait e supplies one risk set. Include every
   retained interval from **that tag** lasting at least e, event or
   censored, at its own t = E+e. Other onsets in (t−1, t] are cues
   in the published replay. For each call take the median of positive
   `IPI1` through `IPI40` strictly below 20 ms. Tag reference is the
   median of these medians over all complete unflagged wearer calls
   with a value. A measured dissimilar onset has absolute difference
   **>0.10 ms**. Missing either value is unknown. Separate indicators
   for dissimilar, similar and unknown onsets may coexist.
4. Require 457 flagged rows, 1,002 intervals, 959 starts, 262 with an
   onset and 159 with at least one measured dissimilar onset. Reproduce
   the joint model below with all three indicators and base terms,
   dissimilar hazard ratio rounding to 2.119. Stop and reconcile any
   mismatch before interpreting new results.

## Give the measurement a clock

Do not change the denominator or replace a lost cue with a different
cue. Count a start once if **any of its original dissimilar onsets**
passes each cumulative step. Never use the target's pulse values.

1. Require E−60 ≥ on and t < off for the event interval using the
   matching T-1632 tag bounds in file seconds. Require onset < t.
   The one-second cue window thus starts after attachment. Times
   are estimates. Do not claim uninterrupted recording or hearing.
2. On the same tag take the median of the complete unflagged wearer
   call medians with a value, starting at or after on and ending
   **at least 20 ms before this cue's onset**. Require ≥3 such calls.
   The reference is frozen at that onset. Count the effect of changing
   reference separately from losing late measurements.
3. Require click three plus **20 ms strictly before t**, all first
   three pulse values in (0,20) ms, and their median more than 0.10 ms
   from the past reference in either direction. The guard gives each
   retained pulse interval time to elapse under the table's upper bound.
   Pulse extraction time, filtering delay, position of the direct
   arrival and acoustic paths are unknown. This is an availability
   calculation under the listed click times.
4. Report separately the maximum count with a third click strictly
   before t ignoring all other restrictions, and repeats of steps 1–3
   with the first one or two clicks instead of three, using the same
   guard and the median of the first k. Also repeat k=3 without the
   attachment restriction (use prior calls from file start), dropping
   tags 078c and 091a with known clock skips, and excluding a cue if
   any of its first three marks lies within 1 ms inclusive of a
   wearer click strictly before t. Each change is separate. Show
   denominator losses and an example on either side where available.

## Timing comparison and independent verification

On the same attachment restriction, remove intervals starting too
early (E−60 < on) and exclude any risk member at t ≥ off. Drop an
event if it fails either guard. Apply the three-click rule to **all**
other onsets in (t−1,t) for this comparison, without conditioning on
the full-call classification. No whole-call IPI or future reference
for the cue. The annotated roles, flags, ends and selected risk sets
remain retrospective throughout.

Use the T-737 base terms at t. These are any complete other end in
(t−2,t], log(1 + number of such ends in (t−60,t−2]), log(1 + other
starts in (t−60,t−1]) and log(1 + complete unflagged wearer ends in
(t−60,t]). Add indicators for any onset in (t−1,t), any onset with
a usable past reference and three timely readings, and the greatest
time since click three among these usable onsets (seconds, 0 if none).
Compare this model with one adding **any timely dissimilar onset**.
Exp of its coefficient compares being dissimilar given the opportunity
to measure three pulses. This differs from the published comparison
with no cue. Also give the same clocked fit with only three onset
classes (dissimilar, similar, unresolved) plus the four base terms to
show why the two comparisons can differ.

For each model maximize the sum over event sets of the event linear
score minus log-sum-exp over all members, minus half the squared
coefficient norm (unit ridge, Breslow ties, no intercept). Start
Newton steps at zero and require max absolute step <1e−9 within 100.
Train leaving each date out. Report the full-sample ratio, delete-date
range and the unpenalized log probability change per held-out event
when adding dissimilarity, by date and pooled over starts. Report
the largest contributor and the pooled change excluding that date's
test events. Gains ≤0 or a ratio ≤1 count against an incremental
positive cue. Otherwise treat the direction as exploratory only.
Dates share individuals and encounters within days. Give no nominal
independent-click p-value.

Check event and risk-member boundaries on synthetic examples, including
a new wearer onset exactly at t, a pulse exactly at the availability
cutoff, and changed unseen pulses. Independently reconstruct the
decisive counts from the source tables without the parent module or
the primary analysis. Report differences. Do not adjust the rules to
improve the score. No change to W01, the discovery table or progress
is proposed on the strength of these reused annotations.
