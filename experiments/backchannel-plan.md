# T02 · Do brief intervening calls predict rhythm preservation?

@dKosarevsky with Codex. Exploratory S01 reuse after #247, #235,
#245 and other overlapping work. Saw marginal other-role counts
(34 threes, 231 fours, 1126 fives), no outcomes by cue. Unlike
#264 and #257 predict preservation of B's own full rhythm without
requiring A to copy it. Use #247's backward control.

Seven T-11 development tags only, no fitting. Within REC take
consecutive role 1 P,B,N with at least four clicks each, consecutive
starts within eight seconds and no self-overlap. Reject any triple
with disputed role 1 credit (all gaps within 2 ms on another same-day
tag of equal count). Take first other-role A starting strictly after
B onset and before N, excluding ties. At A onset + 600 ms require N
not yet started. A short cue has 3 or 4 clicks in that closed window,
control has 5. Count only the A row prefix. Exclude A prefix marks
within 2 ms of B marks. No actual end, silence or hearing assumed.

Predict N repeats B (equal count and all corresponding gap ratios
at most 1.15 in either direction). Compare short vs five in mean
forward match minus prior match (B vs P), equal weight to dates
with both. Require at least three such dates, 10 short cues, +5
percentage points net, positive forward contrast and positive net
leaving each date out. Nonpositive primary with enough support fails.
Other misses inconclusive. Require positive net also for regular
prefixes in both groups (longest gap at most 1.5 times shortest)
and when A begins after B ends. Report same-REC contrasts for shared
context, all cases and late or missing follow-up. Independently
recount. Next seek verified callers and complete coverage.
Run python3 -I experiments/backchannel.py FILE on pinned S01.

## Post-score diagnostic

Primary net +19.79 points but forward −4.09, inconclusive. A look
at final counts found 61/75 short prefixes continued, including
57/64 regular ones. Only 6/14 completed short rows in that sample
preceded repeats. To address actual short series directly, rerun
the same selection replacing the 600 ms gate by A's annotated last
mark strictly before N and using all A marks. Retrospective only,
no threshold search or promotion. Also tabulate how often the short
prefix continued. Preserve the original forecast unchanged.
