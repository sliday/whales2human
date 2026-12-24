# W01 · How sensitive is advance notice to missing final marks?

**A minimum of 28 targeted repairs across both regions or 41 of
354 Pacific calls alone would close the 29.877-point gap.** With
outcome-independent repairs, the expected gap closes at **64.1%**
for a common probability or **67.3%** for the Pacific alone.
Dominica alone falls short even without 2 March 2015. These exact
counts on 61 dates were added after the planned analysis. The
original summary bounds are retained below for comparison.

This is a descriptive bound. Pacific zero-left calls alone carry
48.1 points, so a targeted solution was guaranteed. The calculation
cannot establish how often final marks were actually omitted.

@SeiOkami with Codex · 2026-12-22 · [#1700](https://github.com/DenisSergeevitch/whales2human/pull/1700)
· [T03](endings.md) · [frozen plan](../../experiments/w01-tail-omission-plan.md)
at `74f9e726d850021b13d727569a38b8d0b221f642`.

## Which observations and scores enter?

[#223](../failed/advance-warning.md) uses W01's rapid-opening rule.
At click nine, all first eight gaps must be at least 15 ms and
the first two at most 230 ms. The first six gaps must have median
30–60 ms, or use the six after the larger of the first two when it
is at least 100 ms. A tie selects the first. Starting with the gap
ending at click nine, the first gap of at least 100 ms fires the
alarm at the arriving click. With no such gap the coda abstains.
The test here retains #223's fixed selections and alarms.

| Archive | Dates | Eligible | Abstained | Zero left | One left | Two left | Three or more left | Advance rate, equal dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica development | 5 | 115 | 41 | 8 | 46 | 17 | 3 | 49.455% |
| Main Pacific | 56 | 354 | 69 | 195 | 66 | 7 | 17 | 19.577% |

One or two remaining marks gives an advance. Each archive's score
is the mean of its per-date ratios of advances to all eligible
codas, including every abstention. The original gap is **29.877
percentage points**. The seven spent Dominica development dates
were 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19,
2015-03-26 and 2015-03-31. The April 24 and 29 dates had no eligible
calls. The 56 Pacific dates are the S02 rows of the derived date
table. All views on a date stay together. An individual or encounter
may span dates. Later Dominica and S03 Galápagos dates are outside
this check.

The date table supplies the precomputed W01 outcome categories.
[Sharma et al., Dominica Sperm Whale Project and Project CETI (S01)](../../SOURCES.md#s01-dominica-dialogues)
and [Hersh et al. and Pacific field teams (S02)](../../SOURCES.md#s02-pacific-codas)
provided the original observations. The [#223 replay](../../experiments/README.md#advance-warning-replay)
documents the releases and screening, including the 11 later
duplicate views dropped in S01. [F03](../failed/one-click-left.md)
supplies the archive totals that divide advances into one and two
remaining marks. Both sources agree on terminal, advance and
too-early totals. No original table or waveform enters this analysis.

## What can one final mark change?

An edited coda gets one mark after its original last click.
It keeps its original alarm and pre-alarm history. A terminal
alarm goes from zero to one left and gains advance status. An
alarm with two left goes to three and loses it. An alarm with
one left remains an advance. Three or more left and abstentions
stay outside the advance count. The cap is one new mark per
eligible coda. The calculation cannot establish whether an extra
arrival belongs to the same caller or whether any recipient
could hear it.

For targeted repairs sort the weights of favorable changes,
largest first. Each weight is 1/(eligible codas on that date ×
number of dates in its archive). To lower the gap, edit only
two-left calls in Dominica or zero-left calls in the Pacific.
Stop at the first total reduction that reaches or exceeds the
gap. Allow any date allocation of the archive's two-left total
up to each date's observed advance count. Allocating the two-left
cases to the largest or smallest available weights realizes,
respectively, the best or worst sorted list of useful Dominica
edits. Pacific two-left cases cannot help a targeted reduction.
The resulting bounds are attainable on the published aggregates.
The analysis has no date-level one-/two-left labels with which
to select individual calls.

| Dates omitted | Starting gap, pp | Minimum targeted repairs, Dominica only | Pacific only | Both available |
| --- | ---: | ---: | ---: | ---: |
| None | 29.877 | Unreachable | 41 | 17–41 |
| Dominica's largest, 2015-03-02 | 26.452 | 13 or more, possibly unreachable | 32 | 13–32 |
| Pacific's largest, 2000-08-05 | 29.896 | Unreachable | 40 | 17–40 |
| Both largest dates | 26.470 | 13 or more, possibly unreachable | 31 | 12–31 |

On all dates, even the best possible Dominica-only correction
leaves a 3.58-point gap. The most favorable pooled allocation
can cross zero with 11 Dominica plus six Pacific repairs. Pacific
alone crosses with 41, or 11.6% of the eligible Pacific codas.
With either one date removed, the gap without repairs stays
between 26.45 and 33.42 points. Across all 61 single-date deletions
the Pacific-only budget is 32–52. The pooled best-case minimum
is 13–20 and the pooled least-favorable minimum is 32–49. Each
removed date retains capacity to absorb its share of the archive
two-left total but contributes zero scoring weight. The full
budgets by archive, including the Pacific cost for each possible
Dominica budget, are in the replay output.

## What if repair probability is uniform within each archive?

Let p_D and p_P be the probabilities of repair. Among eligible
codas within either archive the probability is constant across
dates and observed outcomes. In each archive the expected score
changes by p times its equal-date zero-left ratio minus p times
its equal-date two-left ratio. The expected cross-archive gap
is its original value minus the sum of the separate reductions.
For all dates the Dominica reduction per unit probability ranges
from −4.21 to +16.12 points and the Pacific reduction from +38.73
to +47.74 points. Solving for a zero expected gap with the other
probability fixed at zero gives the archive-only thresholds.
Solving with both probabilities equal gives the common threshold.

| Dates omitted | Dominica only | Pacific only | Common probability |
| --- | ---: | ---: | ---: |
| None | Unreachable | 62.6–77.1% | 46.8–86.5% |
| 2015-03-02 | Unreachable | 55.4–68.3% | 38.2–96.8% |
| 2000-08-05 | Unreachable | 62.7–78.5% | 46.9–88.2% |
| Both | Unreachable | 55.6–69.5% | 38.3–99.1% |

Across single-date deletions the Pacific-only thresholds span
55.4–86.3% and the common thresholds span 38.2–98.9%, over both
allocation endpoints. Dominica alone stays insufficient in every
deletion under constant repair probability. These are thresholds
on expected scores. They give no confidence interval for a
biological effect or probability that a specific sample would flip.

## Review replay with exact date counts · 2026-12-23

The replay reopened the pinned [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues)
and [S02 Pacific CSV](../../SOURCES.md#s02-pacific-codas) with the
[#223 loader and alarm](../../experiments/README.md#advance-warning-replay).
The one-/two-left split was recovered for all 61 date rows. All date
denominators and the other outcome counts agree with #223. The
one- and two-left archive totals agree with F03.

| Dominica date | One left | Two left |
| --- | ---: | ---: |
| 2015-03-02 | 26 | 10 |
| 2015-03-19 | 3 | 0 |
| 2015-03-26 | 3 | 5 |
| 2015-03-31 | 9 | 1 |
| 2014-04-16 | 5 | 1 |

With exact counts, the minimum is **28 targeted pooled repairs** or
**41 Pacific-only repairs**. A common outcome-independent repair
probability of **64.1%** closes the gap in expectation. With Dominica
held fixed, the Pacific-only probability is **67.3%**. Dominica
alone cannot close the gap even when its busiest date, 2015-03-02,
is omitted. In that deletion the pooled minimum is 19 and the
Pacific-only minimum is 32. The original aggregate bounds above
describe what was identifiable from the summaries used in the
frozen analysis.

The targeted Pacific-only scenario is guaranteed to have a solution
under this construction. Pacific zero-left alarms carry 48.1
percentage points of equal-date weight, more than the 29.9-point
starting gap, and each can be changed to a one-left alarm. The
minimum budgets and probability thresholds describe this assumed
repair model on already scored dates. They provide no evidence
about actual omission frequency.

## Replay and next test

From the repository root with Python 3.10+ and its standard library:

```sh
python -I experiments/w01_tail_omission.py
python -I experiments/w01_tail_omission.py --details
```

The second command adds 61 deletion results and the per-date
denominators, abstentions and errors. The aggregate inputs contain
no call identifiers for a row-level list of misses. Expect a
29.877-point gap, 41 Pacific-only repairs and pooled minima 17
and 41. The [plan](../../experiments/w01-tail-omission-plan.md)
pins the LF-normalized #223 table SHA-256. The program checks it
and the F03 note SHA-256
`5b64bb9fdbfd062982bc6d1e984cbb4c6a270381d4634b1e890ad2b31e9641c5`.
A second implementation used integer weights, enumerated feasible
Dominica assignments and used date-level count states to verify
scores, thresholds and the full targeted budget tradeoff on all
65 reported panels. The 12-22 scoring followed the frozen plan. The [review replay](../../experiments/README.md#w01-final-mark-omission-replay) prints the exact date counts and exact-score panels.

The contrasts concern one missing post-alarm mark on dates with
known published outcomes. The inclusive W01 comparison and the
#223 count-only rival use other contrasts and were outside this
test. To measure omissions, annotate continuous audio blindly past
the recorded endpoint, verify which source made each continuation
and report detection rates by date and alarm status.
