# T-NEW · Does a caller that speeds up its own calling bring another voice in?

Frozen before any outcome of this question was computed. Owner @hege17.
Agent: Claude (Opus 5.5) via the bundled `$autoresearch` skill. Analysis
code: [caller_acceleration.py](caller_acceleration.py), committed with
this plan and run only after the commit.

## Question and the two explanations

When one whale (A) calls alone and its codas come closer and closer
together, does that predict that a different whale (B) starts a coda
soon after A's latest coda ends?

- **Escalation (cue explanation).** A rising calling rate recruits
  another voice. Accelerating runs are followed by another role's start
  more often than steady or slowing runs with the same current rate.
  Expected direction: a negative coefficient on the cue below (shrinking
  intervals → higher chance of a reply).
- **Rival: level and shared state, not trend.** The chance that B joins
  depends on how fast A is calling now, on B's own recent activity and
  on how long B has been quiet. The *trend* in A's intervals adds
  nothing once the current interval is known. A second rival,
  [floor holding](https://github.com/DenisSergeevitch/whales2human/pull/255),
  predicts the opposite sign: an escalating caller keeps others quiet.

This differs from the coda-type copying of
[#317](https://github.com/DenisSergeevitch/whales2human/pull/317), from
the within-coda speed-up of a repeated type (`speedup-invites`,
[#265](https://github.com/DenisSergeevitch/whales2human/pull/265)) and
from the caller's 30 s count in
[#255](https://github.com/DenisSergeevitch/whales2human/pull/255). The
acoustic distinction here is the *change* in the caller's coda-to-coda
interval over its last three intervals, with the current interval held
in the baseline.

## Data

[S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV at revision
`7228c8e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Development: one tag per date, the tag with the most rows, on the seven
[development dates](README.md#which-recordings-count): `sw106a sw114b
sw119a sw061b sw078a sw085a sw090a`. The six later dates are spent and
are scored once with the frozen rule as a reuse check only: `sw091b
sw097a sw100b sw115b sw133b sw134a`.

Transfer: [S19A](../SOURCES.md#s19a-retagged-deployment) `sw103a`
(12 April 2016), the only tag in S19A absent from S01, scored once with
the rule frozen on the seven development dates. Columns used: `Tag`,
`REC`, `TsTo`, `nClicks`, `ICI1…`, `Whale`. SHA-256 is checked.

## Units and definitions

- **Coda.** One CSV row. Start `s = TsTo`; end `e = TsTo + sum(ICI)`.
  Role = `Whale` column, local to the tag. A role number is not an
  identified animal.
- **Segment.** One `REC` value (an annotated bout). All history and all
  outcomes are taken inside one REC. Codas are ordered by `TsTo`.
- **Run.** Four consecutive codas c1..c4 in the REC, all by role A, with
  no coda by any other role starting in `[s1, e4]`, and `s4 − s1 ≤ 60 s`.
  c4 is the cue coda. Intervals `I1 = s2 − s1`, `I2 = s3 − s2`,
  `I3 = s4 − s3`, each required to lie in 0.3–30 s.
- **Prediction time.** `e4`, the last click of the cue coda.
- **Cue.** `ln(I3) − ln(I1)`. Negative means A's calling accelerated.
- **Outcome.** 1 if a coda by any role other than A starts in
  `(e4, e4 + 10 s]`, else 0.
- **Coverage gate.** Eligible only if the same REC has a coda of any role
  starting after `e4 + 10 s`. Missing annotation cannot establish
  silence, so windows that reach the end of an annotated segment are
  abstentions. The gate does not depend on the cue.
- **Overlapping runs.** Every eligible c4 is a case; consecutive cases
  in one run share codas. Codas are not treated as independent trials;
  uncertainty is by date and by within-date shuffles.

## Baseline and test model

Baseline features at prediction time:

1. `ln(I3)`, the current calling interval of A;
2. `ln(t_B)`, where `t_B` is the time from the most recent start by any
   other role in the same REC to `e4`, capped at 300 s (cap used if no
   such start);
3. number of other-role starts in the 60 s before `s1`;
4. `ln(duration of c4)` (0.01 s floor);
5. click count of c4, capped at 12.

Test model: baseline plus the cue. Logistic regression with L2 penalty
1.0 on standardized coefficients (standardized on the training fold),
free intercept, fitted by Newton iterations in plain Python.

## Score, split and decision

- **Primary.** Leave one development date out. For each held-out date,
  gain = baseline mean log loss − test mean log loss. Equal-date gain is
  the average over the seven dates.
- **Shuffled control.** Permute the cue among cases within each date
  (seed 20261220, 1,000 permutations), refit, recompute the equal-date
  gain. p = (1 + shuffles ≥ observed) / 1,001.
- **Support** requires all of: equal-date gain > 0; positive gain on at
  least 5 of 7 dates; p ≤ 0.05; pooled cue coefficient (all seven dates)
  < 0.
- **Fail** if the equal-date gain ≤ 0 **or** the pooled cue coefficient
  ≥ 0. A positive coefficient with positive gain is reported as support
  for the opposite (floor-holding) direction, not for escalation.
- **Inconclusive** otherwise.
- **Uncertainty.** Per-date gains and counts, drop-each-date range,
  shuffle distribution. Raw rates of the outcome for accelerating
  (`cue < −ln 1.25`), steady and slowing (`cue > ln 1.25`) runs, by date.
- **Disproof attempts planned in advance.** (a) Drop 2 March 2015
  (sw061b), expected to dominate. (b) A level-only rival that replaces
  the cue with `ln(I1)`, which should score identically to the cue model
  if only the level matters (algebraic check of the design). (c) Repeat
  the primary with a 5 s outcome window. These are sensitivity checks;
  only the primary decides.
- **Later dates and transfer.** Fit on all seven development dates,
  score once each on the six later S01 dates (spent, reuse) and on
  S19A sw103a (transfer). Report gain beside the baseline.

## Data already examined

Row counts per tag, the REC segment list and the time span of each REC
on the seven development tags. No outcome of this question, no run, no
cue value. Many other contributors have analysed the same development
dates; this is therefore labelled **exploratory** on reused recordings,
and only sw103a is new to this question.
