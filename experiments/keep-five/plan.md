# Does a quick ending keep the next call at five clicks?

2026-12-23 · @ormeilu with OpenAI Codex · exploratory · [LISTEN](../../theories/current/shared-rhythm.md)

Closest is [T-1741](../../theories/current/count-surprise.md) on the seven
2014 and March 2015 dates below, also used in [T-252](../../theories/failed/cross-transition.md)
and [T-1443](../../theories/failed/wearer-heard-type.md). **When both B and
A have already made five clicks**, does a compressed ending of A lower
the risk that B leaves five on its next marked call, even against a
forecast with both durations and B's own shape? Copying the count and
repeating it give exactly the same prediction throughout. This asks
whether shape stabilizes a *count*, irrespective of the next rhythm.
[Split switching](../../theories/current/split-switch.md) targeted the
rhythm itself, [T-1464](../../theories/failed/irregular-count-repeat.md)
order-free unevenness across counts and [T-1661](../../theories/failed/closing-word.md)
a missing return. [#1698](https://github.com/DenisSergeevitch/whales2human/pull/1698)
needed two distinct intervening forms. We need one.

The rival is persistence in a stable five-click bout. Both the tempo
and the prevalence of compressed calls may change with group activity.
A gain that survives replacing A by a different shape from the same
local role in the excerpt would fit that rival. Reports above,
[T-1560](../../theories/current/agreement-scale.md), [#1752](https://github.com/DenisSergeevitch/whales2human/pull/1752),
[#1759](https://github.com/DenisSergeevitch/whales2human/pull/1759),
issue #1062 and source marginals (including five-click shape by tag,
missing intervals and duration discrepancies) seen. No sequence score
for this question yet. No unspent dates.

## Recordings

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) as
pinned in [inputs.sha256](../inputs.sha256), one 10 Hz swYY_TAGprh10.mat
per primary. Date from tag below, ignoring mixed language date strings.
Keep every [view](../../tools/encounters.csv), S01, S19A, S06 and
overlapping reannotations together. Other tags screen disputes only.
As in [T-1443](../wearer-heard-type-plan.md), join dates through any
shared focal IDN including secondary views, even the one-row 114a.
Also join adjacent days 090/091 against crossing midnight. Exclude 134a
(2016-05-13, 12.5 Hz) entirely. 103a has unknown identity. Repeated
social units across folds remain possible [even years apart](../../theories/current/encounter-gap.md).

| Date | Primary | Other tags | Stop (s) | Fold |
|---|---|---|---:|---|
| 2014-04-16 | 106a | 106b | 30625 | a |
| 2014-04-24 | 114b | 114a | 23360 | b |
| 2014-04-29 | 119a | 119b | 33440 | c |
| 2015-03-02 | 061b | – | 26800 | d |
| 2015-03-19 | 078a | 078b,078c | 35570 | c |
| 2015-03-26 | 085a | – | 34230 | c |
| 2015-03-31 | 090a | 090b | end | c |
| 2015-04-01 | 091b | 091a | end | c |
| 2015-04-07 | 097a | – | end | c |
| 2015-04-10 | 100b | 100a | end | b |
| 2016-04-12 | 103a | – | end | e |
| 2016-04-24 | 115b | – | end | f |
| 2016-05-12 | 133a | 133b | end | b |

Cap stops at pressure length / 10. Numeric stops are 30 s before
[dive.py](../dive.py) flags as in [T-1741](../count-surprise/plan.md).
No flag cannot establish attachment. B means Focal=1 on this recorder,
A any Focal=0, Whale local to REC. The assignments are retrospective.
No independent direct path, echo, timing error, filtering delay, drift,
identity or audibility bound. Test annotated decisions only.

## One forecast per B call P

- Within exact Tag and REC from the first listed start, sort by TsTo
  then CSV line (header 1). Seconds on tag, zero offsets. Round TsTo,
  Duration and each ICI separately to nearest microsecond (ties even).
  End = start + Duration. Five means nClicks=5, four positive gaps,
  sum within 2 ms of Duration. Compressed means first two gaps sum
  to at least 1.5 times the last two. This tempo-free proxy does not
  use supplied type, derived pair, history or bout labels.
- Consider every B mark. Require valid five P. Take the earliest **end**
  of any A starting strictly after P starts and ending strictly after P
  ends through P end +10 s inclusive. Allow overlapping P and A.
  Abstain on tied earliest end or invalid/non-five A. Never skip to a
  preferred shape. Issue at A end +0.25 s, allowing a short completion
  guard on the marked boundary. Abstain if any other B starts from
  P start through issue inclusive or another non-B starts from A start
  through issue inclusive. No look ahead to determine whether a later
  call exists. Require issue strictly before stop.
- History consists of other marks (exclude P,A) starting in [A start
  minus 60 s,A start) and ending strictly before A starts. B history
  for prior pace must also start before P. Use **all** other B history
  for fractions. On the common assumption of pre-existing row labels,
  predictions must reproduce with the sequence cut at issue (retain
  starts through issue, hide ends later than issue as pending).
- Score the very next B start after issue in this REC through issue
  +10 s. Missing or later = unscored. Censor ties, starts at/after
  stop, ends at/after stop, or fewer than 2 or more than 41 clicks or
  nonpositive gaps in this target X. Outcome 1 if nClicks differs
  from five. Later calls never revise the issue or skip a target.
- Separate scoring mask for disputed attribution, never an input:
  drop cases where P or X matches a focal or unassigned row on another
  same-date tag (same count and all corresponding gaps within 2 ms
  inclusive, regardless of time), or A matches P by that rule (possible
  copy/echo). Report count by shape. Sensitivities on fixed forecasts:
  additionally remove X matching A, require A start after P end and X
  start at least 0.5 s after A end, and separately shift the pressure
  window one sample earlier and refit.

## Competition and decision

For each of B and non-B history take log(1+count), valid five fraction,
compressed fraction among valid fives (empty fractions zero). Add
distinct non-B Whale count, log(1+P start minus latest prior B start)
or log(61) if absent, first two vs last two log sum ratio of P, P
compressed flag, log durations P and A, log(1+A end minus P end),
overlap flag (A starts by P end), and mean depth and last minus first
depth of the 50 consecutive p samples ending at index floor(10 times
A start) minus one (zero based). Abstain if either planned window is
incomplete or nonfinite. Natural logs throughout. Full adds only the
compressed flag of A.

Leave each populated fold out once. Standardize columns by training
row mean and population SD (zero SD maps to zero everywhere). Fit
logistic regression by minimizing summed negative log likelihood plus
5 times the sum of squared slopes, plus 0.5 times squared intercept
to handle scarce switches. No tuning. Average squared probability
error over rows in each fold then equally over folds. Gain = baseline
minus full. Print by tag and fold, pooled counts, per-row probabilities,
errors and masks, and gains after deleting each fold and refitting.

Rotate the added flag among scored rows within primary tag, REC and
A Whale, chronological by issue then P line. Independent uniform cyclic
offsets including zero in sorted key order, 499 draws with Python
Random(20261223), refit. Tail = (1 + draws at least as good)/500.
Report rows movable between shapes. This is a specificity diagnostic,
since shape and duration may covary. Check also a constant repeat
forecast. Report all exclusions and the largest date's share.

Retire this forecast if gain <= 0. A lead needs gain >= .002 Brier
(roughly the variance explained by a nine-point risk gap at even mix),
negative full cue slope in all folds, rotation tail <= .05, positive
gain after each deletion and both sensitivity checks, and >=5 folds
each with both cues and at least one switch. Otherwise inconclusive.
Structural power check: count mixed folds and product of distinct
rotation counts. With k independent, equally likely non-tied signs
even unanimity has tail 2^-k. Also report the probability of >=5
positive signs out of k if each favors the cue with probability .8
as a design illustration only. Shared training and animals preclude
a formal sign test. No exclusion of small effects.

Replay with Python 3, NumPy and SciPy via
`python3 -I experiments/keep-five/score.py D` for the pinned S19A and
S06 paths under D. Independently rebuild outcomes backwards from X
and check the score. No threshold search or new reserve.

## 2026-12-23 before scoring · T-1801

Clarifications for [#1801](https://github.com/DenisSergeevitch/whales2human/pull/1801).
Each history denominator is its own side. A valid five also requires positive
Duration. Keep all other counts in history denominators. Disputes compare
raw gap vectors including invalid sibling values, without imposing a Duration
filter on siblings. Count masks in the listed order. The stricter timing and
X echo checks form one joint sensitivity on surviving rows, dropping empty
folds and averaging the other folds equally. The other sensitivity refits
with earlier pressure. Count mixed folds for the sign illustration when
both cues and a switch occur. Report deletions only if at least two folds
remain. A rotation offset i puts the flag i positions earlier in the list
at the current case (wrap around, i drawn by randrange including singletons).
