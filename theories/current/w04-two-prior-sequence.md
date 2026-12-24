# W04 · Does history order improve forecasts beyond the sharp fourth-click flag?

@SeiOkami with Codex · [PR #1966](https://github.com/DenisSergeevitch/whales2human/pull/1966) · 2026-12-23 · [W04](../../discoveries/fourth-click.md)

**Unresolved.** With log opening gaps and the sharp fourth-click flag in
all three history models, the ordered pair gained **0.000271** in equal-date
Brier score over latest-only and **0.001723** over an unordered pair. Both
fell short of the planned +0.005 margin, and both date-bootstrap intervals
included zero. These reused S01 dates test the added value of history order
given the flag. The separate question of how the flag performs once each
history is included is addressed below as a post hoc comparison.

## Frozen comparison

The plan was committed before scoring in
[the W04 two-coda history plan](https://github.com/SeiOkami/whales2human/blob/0989fa87451ca3687d09eb0267a58aaee5359a0d/experiments/w04-two-prior-sequence-plan.md). It compares five ridge linear
probability forecasts on one common cohort: log gaps 1–3 with no sharp flag
(A0); the same predictors plus sharpness (A); then sharpness plus latest
accepted same-role visible length (B), two ordered lengths (C), or their
unordered mean and absolute difference (D). B, C and D also include the
three log opening gaps. Their primary contrasts isolate the choice of
history features with these predictors fixed. The outcome is whether the
current coda's eventual annotation reaches seven marks. Each whole calendar
date is held out. The 30-second history window uses only marks before current
onset; a prior row counts only after its last visible mark is at least 500 ms
old. The competing-mark guard stops at click four.

The pinned S01 dialogue table contains seven previously used W04 views. Of
2,490 rows, 41 lacked a fourth mark or role, 2,042 failed the W04 opening
gate, 45 failed the competing-mark guard and 53 lacked two unique-start same-role
histories. The remaining **309 calls** span six scored dates (the 24 April
view contributes zero), with **43 sharp openings** and **29 seven-mark
outcomes**. All dates and views were already used in earlier W04 work.
History was strictly cutoff at current onset and only counted visible prior
marks. One of 3,467 accepted prior-history instances later resumed; the 1 s
timeout selected the same cases and gave the same scores. These checks use
retrospective role and row assignments in partially annotated recordings.

| Forecast | Equal-date Brier | Pooled Brier |
| --- | ---: | ---: |
| A0 · pace, no sharp flag | .094434615 | .066517301 |
| A · pace + sharp flag | .089806520 | .075198974 |
| B · latest prior length + sharp | .086393639 | .072137603 |
| C · ordered two prior lengths + sharp | .086122917 | .074108370 |
| D · unordered pair + sharp | .087846369 | .076411914 |

Each row below gives the scores from training on all five other dates.

| Held-out date | Calls | Sharp | Sevens | A0 | A | B | C | D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 0 | 0 | 0.009046070 | 0.004236468 | 0.003490558 | 0.003452188 | 0.003124016 |
| 2014-04-29 | 5 | 1 | 0 | 0.010796808 | 0.027817135 | 0.025319085 | 0.024098691 | 0.031138854 |
| 2015-03-02 | 212 | 34 | 18 | 0.058234418 | 0.074026145 | 0.070818877 | 0.073983303 | 0.077154033 |
| 2015-03-19 | 18 | 2 | 3 | 0.097127381 | 0.086488214 | 0.087475043 | 0.086184476 | 0.086017548 |
| 2015-03-26 | 62 | 4 | 5 | 0.071485318 | 0.066857516 | 0.063701399 | 0.063364033 | 0.063464457 |
| 2015-03-31 | 6 | 2 | 3 | 0.319917697 | 0.279413644 | 0.267556870 | 0.265654811 | 0.266179305 |

The planned paired differences were B−C **+.000270722** (95% date-bootstrap
interval **−.001254663 to +.001375918**) and D−C **+.001723452** (interval
**−.000034006 to +.004081257**). After removing the largest date, 2 March
2015, and refitting, they were **+.007785525** and **+.015821847**. Pooled
B−C was **−.001970767**. Thus the minimum support gate passed (six dates,
43 sharp, 29 sevens), but the planned margin and interval requirements did
not. The frozen verdict is unresolved.

At probability ≥0.5, counts (TP / FP / TN / FN) were A0 `3/3/277/26`, A
`14/21/259/15`, B `14/21/259/15`, C `14/23/257/15`, and D `11/24/256/18`.
The exact per-case audit is reproducible with `--cases`; no source rows are
redistributed.

## Post hoc review checks

The [review](https://github.com/DenisSergeevitch/whales2human/pull/1966#pullrequestreview-6488403619) notes that the planned comparisons share the sharp
flag and asks how much individual dates influence their results. Each row
below removes that date entirely, fits fresh models on the remaining dates
with one held out at a time, and averages the resulting Brier differences
equally over the five remaining test dates. The March 2 exclusion was
planned as the dominant-date check. The other five exclusions are post hoc.

| Date omitted | B − C | D − C |
| --- | ---: | ---: |
| 2014-04-16 | +0.000300960 | +0.002202988 |
| 2014-04-29 | +0.000754685 | +0.001672746 |
| 2015-03-02 | +0.007785525 | +0.015821847 |
| 2015-03-19 | −0.000959121 | +0.001877354 |
| 2015-03-26 | +0.000403594 | +0.001979305 |
| 2015-03-31 | −0.000393096 | +0.002265212 |

Latest-only beats the ordered pair after omitting March 19 or March 31.
Removing March 2, which contributes 212 of 309 calls, gives the largest gain
against both rivals. The unordered comparison stays positive across these
refits. The date omissions are sensitivity checks and leave the frozen
verdict unresolved.

We also refit B, C and D with the sharp flag omitted, holding the cohort,
log gaps, history features, ridge penalty, and folds fixed. A0 versus A is
the planned flag comparison without history. The gain is Brier loss without
the flag minus loss with it.

| History features | Equal-date Brier without flag | Equal-date Brier with flag | Equal-date gain | Pooled gain |
| --- | ---: | ---: | ---: | ---: |
| None (A0 versus A) | .094434615 | .089806520 | +.004628095 | −.008681673 |
| Latest (B) | .090503729 | .086393639 | +.004110090 | −.007758632 |
| Ordered pair (C) | .091261276 | .086122917 | +.005138359 | −.003508843 |
| Unordered pair (D) | .092912727 | .087846369 | +.005066358 | −.002894215 |

In these refits the flag helped the date-weighted score with each history
and worsened the call-weighted score. The flag is a threshold on the same
three opening gaps already in every model. This is a descriptive check on
adding a binary feature to these fitted forecasts. Estimating an effect
attributable to sharpness would require evidence beyond this comparison.

## Replay and limits

Place the pinned `sperm-whale-dialogues.csv` from S01 under `$D/S01`. Both
programs verify SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
The primary script uses Decimal timestamps and a ridge normal-equation solve;
the independent checker reconstructs marks with rational arithmetic and
uses coordinate descent. They agree on all date scores, paired bootstrap
intervals, and omit-date comparisons at displayed precision. The third
command independently compares the two solvers on six date-omission and
four sharp-flag sensitivity rows.

```sh
python3 -I experiments/w04_two_prior_sequence.py "$D/S01/sperm-whale-dialogues.csv" --cases
python3 -I experiments/w04_two_prior_sequence_check.py "$D/S01/sperm-whale-dialogues.csv" --cases
python3 -I experiments/w04_two_prior_sequence_review.py "$D/S01/sperm-whale-dialogues.csv"
```

S01 is the Sharma et al. (2024), Project CETI and Dominica Sperm Whale
Project dialogue table, whose article is CC BY 4.0. The pinned repository
has no separate table license; this report publishes aggregates only. Local
`Whale` labels are caller proxies, not proof of identity. No raw audio was
available here to verify source assignments or boundaries. A useful next
test needs continuous recordings with independently resolved calls and
source labels, and new dates; this reanalysis cannot establish live
availability, causation, or a signal to another whale.
