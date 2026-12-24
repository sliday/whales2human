# T02 · Does repetition increase specifically after overlap?

@dKosarevsky with Codex. Exploratory S01 reuse after seeing #97,
#225, W03 and cases in #235 and #245. Unlike the prior forward
comparisons, subtract resemblance to the immediately preceding call
as a negative-time control for a repetitive bout. No fitting.

Seven T-11 development tags only. Within REC use consecutive local
role 1 triples P, B, N, all at least four clicks, starts at most
eight seconds apart per step, no self-overlap. Exclude triples with
any role 1 match on another tag that day (equal count, every gap
within 2 ms). Take first other-role onset A strictly after B onset,
before N, within one B duration either side of B's final mark.
Exclude ties and starts within 2 ms of any B mark. Overlap means
before that final mark, late means after. Also report the middle
half of B's duration against the same late group.

At the later of B's last mark and A's onset, forecast repetition
on N conditional on annotated follow-up. This is retrospective since
end labels need hindsight. Copy #97's strict repeat (equal count,
every corresponding interval ratio at most 1.15 in either direction).
Report forward rates and backward rates. Primary contrast per date:
mean(next repeat minus prior repeat) for overlap minus the same
for late. Average dates with both groups equally. Report leave-one-
date-out range. Recompute on chronological greedy disjoint quadruples
within recording, never reuse a line. Report all mismatches.

Require 5 percentage points net, positive raw forward difference,
positive net dropping any one date, positive disjoint and middle
contrasts, at least three comparable primary dates. Nonpositive
primary with sufficient dates fails, other misses inconclusive.
Recount with independent logic. No silence, hearing or intent claims.
Next test on independently located callers with complete coverage.
Run python3 -I experiments/repeat_direction.py FILE on pinned S01.
