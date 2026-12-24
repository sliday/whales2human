# Does stronger compression within a rhythm predict keeping five?

2026-12-23 · @ormeilu with OpenAI Codex · [T02](../../theories/current/shared-rhythm.md) · exploratory

Closest is [#1801](https://github.com/ormeilu/whales2human/blob/308fbee6c50f9429e198c7c841c50fa7cc68372d/theories/current/keep-five.md) on **all the same dates below**. If B changes count less often after a more compressed A than after the duration-weighted average of two less compressed A calls, one shorter and one longer within the same excerpt, local role and shape class (and conversely at compression minima), a locally linear duration trend alone cannot explain that contrast in expectation.

The binary classes in #1801 never overlapped in duration within its
11 mixed scored groups. A graded stabilizing cue could vary even inside
one class. This cannot identify the original binary effect. Keep its
direction despite the published 15/158 vs 1/53 changes.
[Opening mismatch](../../theories/current/count-surprise.md) used the
seven early dates and later tests including 103a. [Prior type](../../theories/failed/wearer-heard-type.md)
also reused Dominica tags. Neither asked about local extremes conditional
on both counts, shape class and duration. See also [#1464](../../theories/failed/irregular-count-repeat.md)
and [#16](../../theories/current/split-switch.md). Read their results,
the open queue and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Before examining new outcome contrasts, a support-only pass found 89
overlapping triples from 267 issues in just three linked groups.
No untouched data or reservation.

## Reconstruct the opportunities

Copy the [#1801 plan and amendments](https://github.com/ormeilu/whales2human/blob/308fbee6c50f9429e198c7c841c50fa7cc68372d/experiments/keep-five/plan.md).
Check [SHA-256](../inputs.sha256) for [S19A](../../SOURCES.md#s19a-retagged-deployment)
and each primary [S06 v2](../../SOURCES.md#s06-depth-and-posture) swYY_TAGprh10.mat.
Use tag dates below. All views including S01 stay together by date,
shared focal IDN across any tags and adjacent 090/091. No split by REC.
Partial or other tags including 134a excluded. Unknown 103a identity
and recurring social units can link folds. Numeric stops are 30 s
before release flags. Cap every stop at length of p / 10 in seconds.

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

Within exact Tag and REC from first mark, order by TsTo then CSV line
(header 1). Round start, Duration and each ICI separately to nearest
microsecond, ties even. End = start + Duration. Five requires nClicks=5,
positive duration and four positive gaps summing within 2 ms of duration.
Compression q = first two gaps' sum / all four gaps' sum. Class C if
q >= 3/5, else O. B means Focal=1 and A requires Focal=0.
Local Whale numbers, boundaries and roles assumed available on the
annotation clock only. No known direct path, filtering delay, echo
separation, tag attachment, clock error or evidence of hearing.

For each B mark P require five. Among A starting after P starts and
ending in (P end, P end +10 s] take the earliest end. Reject ties or
non-five, allow overlap. Issue at A end +0.25 s strictly before stop.
Reject any other B start from P start through issue or other non-B
start from A start through issue, inclusive. For i=floor(10 A start
in seconds), require all 51 p samples i-51 through i-1 (zero based)
finite, zero offset. Recheck issues and features hiding later starts
and replacing unfinished calls by pending starts with unknown ends.

**Before linking outcomes**, group issues by primary, REC, A Whale and
class. Sort by A Duration then A line. Take every consecutive triple
L,M,H with strictly increasing duration d and qM strictly above both
neighbors (peak) or below both (trough). Never replace missing controls.
Brackets are retrospective evaluation sets, never forecast features.
Also audit binary support before follow-up by dropping class from the
grouping and comparing ranges.

Use first B start X in (issue, issue +10 s] in REC. Censor missing,
tied, start or end at/after stop, count outside 2..41 or nonpositive
gap. Mask P or X matching any focal or unassigned same-date sibling
row regardless of time, then A matching P. Match by equal count and
each corresponding raw gap within 2 ms inclusive. Outcome Y=1 if X
count differs from five, 0 otherwise. Score only complete triples.
Missing marks never mean silence. Report cases by class, attrition,
all triple lines, outcomes and misses.

## Compare

For an outcome vector v define D = s (w vL + (1-w) vH - vM), where
s=+1 at a peak and -1 at a trough and w=(dH-dM)/(dH-dL).
Positive favors keeping five after stronger compression. Average triples
within each fold then populated folds equally. Compare stronger and
weaker sides on Y, and primarily use D on Y minus baseline probability
to account for B history and activity. Print dates, folds, distinct
cases and switches, and delete each fold and largest complete-triple
date (ties earliest), refitting. Omit empty folds. No tuning.

Baseline = #1801 full logistic model trained on all scored issues
outside the held fold. Histories exclude P,A and use starts in
[A start -60 s,A start) ending strictly before A start. For B and
non-B separately use log(1+count), five fraction and C fraction among
fives, empty fractions zero. Add distinct non-B Whale count, log(1+time
from latest B history start strictly before P to P start), default
log(61), log(qP/(1-qP)), P and A class flags, both log durations,
log(1+A end minus P end), A start <= P end flag, mean and last minus
first p over i-50 through i-1. Natural logs in seconds. Use training
row means and population SDs, constant columns zero. Minimize summed
negative log likelihood plus 5 times squared slopes and 0.5 times
squared intercept. Also check one pressure sample earlier.

Rotate **residuals** on scored issues within the same four grouping
keys, ordered by issue then P line. For each of 999 draws use Python
Random(20261223), independent randrange(n) right shifts including
singletons in sorted group order (integer role, O before C).
Tail (1 + draws >= observed)/1000 is descriptive. Keep brackets fixed.
This breaks local alignment but also any residual duration trend.
Repeat original contrasts on triples where every A starts strictly
after P ends, X starts >=0.5 s after A end and X does not match A.
Rebuild brackets separately with sum of ICIs as duration, keeping
original probabilities. No clock correction inferred.

## What could duration alone reproduce?

Compute sharp **expected raw contrast** limits for change risk in
[0,1] monotone in duration within group, allowing either direction
per group. Combine coefficients on reused issues before optimizing.
For each group take min and max over all single steps (both directions,
including constants, no split of equal durations), then sum. Every
bounded monotone curve is a mixture of these steps. Also report
unrestricted duration functions (combine ties, sum positive or negative
coefficients) and completion bounds for the original issued brackets
by letting each censored Y vary independently in [0,1], shared across
its appearances. These are sensitivity bounds, not sampling intervals.
Do not infer a latent return. Recount independently from source lines.

A directional miss if adjusted D <= 0. Otherwise inconclusive unless
raw D exceeds the monotone upper limit, adjusted D is positive after
each deletion and sensitivity, rotation tail <= .05 and at least five
folds have a complete triple with mixed outcomes. Even five unanimous
independent fair signs would have one-sided probability 1/32. Report
2^-k for k informative folds. Known support rules out confirmation.
Replay with Python 3, NumPy and SciPy via
`python3 -I experiments/five-brackets/audit.py D`.

## 2026-12-23 · after scoring, before using Bout

[T-1809](https://github.com/DenisSergeevitch/whales2human/pull/1809).
The primary adjusted contrast was -0.02536, reversing without 061b.
Only one mixed group overlapped before scoring, on 061b, and its
crossing A lines 514 and 908 were over half an hour apart. REC may
join separate episodes. As a sensitivity, repeat the binary range
inventory on issued and scored cases adding exact nonempty S19A Bout
of A to the grouping. Report unequal or missing labels. Filter the
original brackets to those with the same nonempty A Bout across all
three, without rematching or refitting, and report issue time spans.
As in [#1317](../../theories/failed/unanswered.md), treat these labels
as provisional. They are never forecast features.

Also sharpen the monotone bound by requiring the expected number of
changes among distinct complete-bracket issues in each four-key group
to equal its observed number. For each monotone direction use all
threshold steps including constants. For that group keep steps with
the observed total and all two-step mixtures interpolating the total.
Take the smallest and largest expected contrast and sum over groups.
This is a post hoc calibration exercise, not a population constraint
or test. Preserve the uncalibrated limits and primary score.
