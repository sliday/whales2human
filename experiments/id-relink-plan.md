# Blindly relinking tracks when a candidate may disappear

After #1600's fixed-lag continuation and #1608's failed spectral
rejection. Instead of supplying the target track and its lag, predict
the file-local partner from a new, temporally separated series alone.
This tests reproducibility of temporal links, not verified source ID.
No new support counts or relinking scores yet.

Use #1600 at c14b613eaa10c27ad0e2dc7a7128647687c0b849. Same -51 s
coarse shift. Nine disjoint 20 s windows per file, primary on the 14
transfer pairs. Report the six timing-screen pairs separately.
Create hidden references by the #1600 rule on [2,7) AMAR384 and
[0,10) AMAR705. Drop all collisions. Later queries need >=5 AMAR384
marks in [11.02,16), candidate tracks >=3 AMAR705 marks in [9.01,19).
Require the hidden reference and at least one other candidate for
the primary comparison. Separately report cases lacking the original
candidate but with competitors. These might be fragments of one
source. Tracks are inferred offline. File-local track IDs, early
lag and early features may not enter the later scorer.

For each candidate independently count maximum matching anchors
within 5 ms, using the same +/-2 s grid. Issue only if a unique best
has >=4 and >=70% of anchors, with a lead of >=2 over the runner-up
(zero when alone). Apply again with the correct option removed. Report
plain #1600 gate without the lead, plus a negative control reversing
the order of query intervals about the first and last query time
while preserving duration and pulse count. No cutoff tuning.

Require >=30 intact queries across >=3 dates and >=4 files, >=95%
precision on issued intact, >=40% correct per query and <=5% issues
on masked lists. Require >20 points more correct per query than
reversal and positive gain omitting each date. Report lag discrepancy
for successful links against hidden alignment, number of unique
file-local reference pairs and first observation per pair sensitivity.
Do not treat query counts as independent animals. If support fails,
report without changing the eligibility rule.

## Selection and negative controls after scoring

No natural disappearances with competitors were found. Test a
different null by associating every qualifying query against the
eight other late windows from the same 705 file (without screening
for any early link on the shifted side). Count nonempty candidate
lists separately. These windows may contain the same animal but
cannot supply the original clicks at these lags. Report any issue
regardless of label. Compare also to all eligible late queries
including those lacking an early reference, retaining >=2 candidates.
Report how many such predictions cannot be checked and count if
two late references point to one candidate. Do not equate missing
early references with negative examples.

Test sensitivity to losing a click, dropping each query and each
true-candidate mark in turn on the 64 primary intact trials.
Retain trial denominator, abstaining below the same minimum support.
Report hits and errors averaged within query, plus trials always
correct and trials with any wrong issue. No new parameter search.

## Later confirmation for unchecked outputs

Of 71 unscreened issues, 24 had no initial reference and four excess
assignments shared a candidate. Keep every issue including collisions.
For each one check whether the same two track IDs are recovered with
the same scorer in the next 20 s block, using seconds 11.02–16 there
and the same candidate rules. Repeat with the roles reversed at the
original late window, querying the 705 candidate and ranking all
eligible 384 tracks, including singleton lists. For either check
report no support, abstention, same and changed IDs separately, with
and without the initial reference. Count a missing expected track
separately. Never convert agreement into a ground truth label.
