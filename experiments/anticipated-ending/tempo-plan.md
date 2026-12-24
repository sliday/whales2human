# H04 and H05 · Following a change or matching a pace?

2026-12-21 · @danissimov · Exploratory. H02 and H03 exposed both
panels, including the component gaps. No scores for these contrasts yet.
Use the [H02 sources, hashes and credit](../second-gap-surprise/README.md#repeat-it).
[T-65](https://github.com/DenisSergeevitch/whales2human/pull/65) studied
whole-call median tempo, [T-230](https://github.com/DenisSergeevitch/whales2human/pull/230)
tested who entered next and [T-271](https://github.com/DenisSergeevitch/whales2human/pull/271)
studied tempo-independent shape. Here the outcomes are the direction
and size of the wearer's change in time from click one to three.

## Shared design

At A's third marked click, measure opening span in integer microseconds.
A is the local non-wearer role. A0 is the latest **by onset** of its
clean triples completed before A started, in the same REC, using H02's
prefix screen. Abstain on tied onsets or A0 older than 30 s. B0 is
the previous wearer opening, B1 the next. Use [H03](../second-gap-surprise/rhythm-plan.md)
eligibility unchanged, including H02's one forecast per return and
0.1–5 s observed start window. No substitution. The target is conditional
on a marked return and usable B triples. No inference about silent time.

Screen the selected rows retrospectively for possible tag release. Drop
the case if any used call (including both available B histories) reaches
the [upstream cutoff minus 30 s](https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47)
on its final reconstructed click. Tags without a flag remain uncertain.
Preserve H02's conservative disputed-credit exclusions. Show attrition by
panel, counts by date and segment, and examples with source row numbers.

Use the same 7 development dates and 7 spent later dates as H02, one
recorder per date, equal date weights. For both tests show leave-one-date
score ranges and fixed-prediction sensitivities requiring leads above
300 ms, no B collisions (H03), and S01 agreement including A0.
Independently verify selection from the H02 list, targets and scores.
No choosing a different threshold or new model after seeing results.

## H04 · Direction when the forecasts disagree

Example in ms. A shortens from 400 to 350 while B0 is 300. Following
A's change predicts B1 below 300. Moving toward A predicts B1 above 300.
**Predict following the change.** Test only when A lies strictly between
A0 and B0. Score sign(A − A0) against sign(B1 − B0), with half credit
on exact outcome ties. Matching predicts the opposite. Compare with B
reverting toward its own penultimate span (half credit when unavailable,
invalid, unfinished before A started, or tied). Also report agreement trials.

On disagreement trials the sign of B0 − A0 already equals the change
forecast. A stale prediction can therefore tie it exactly. Report this
identity and score the stale rule over all cases as a check. A directional
win in this subset alone cannot establish that the current cue mattered.

Require at least 12 conflict trials across 3 dates with both directions
represented by at least 3 trials each per panel. Seek ≥55% equal-date
accuracy, higher than reversion, wins on a majority of dates and >50%
after every date deletion, in both panels. At or below 50% in a supported
panel fails the directional rule. Otherwise mixed or sparse is inconclusive.

## H05 · Does a tempo mismatch predict a larger adjustment?

Across **all** eligible cases predict |ln(B1/B0)|, irrespective of sign.
Target scale differs from H03's ratio of the two gaps. The hypothesis is
that a larger |ln(A/B0)| adds predictive value after accounting for older
differences and the wearer's own irregularity. The main rival is ordinary
reversion when B0 is unusually short or long.

Fit H02 training-standardized ridge with penalty 10, predicting nonnegative
values by clipping at zero. Compare a training mean, B history, history
plus A0, then add only |ln(A/B0)|. B features are log span in seconds,
log gap ratio and its absolute value, signed and absolute log span change
from the penultimate B (zero with missing indicator if unusable as in
H04), log time from B0 onset to A onset and count of wearer starts in
the preceding 10 s. Add signed and absolute ln(A0/B0), log A-to-A0 onset
interval and count of non-wearer starts in that 10 s. No current duration
in baseline clocks. Use H02's leave-date-and-wearer-out development fits,
development-only later fits excluding shared wearers.

Primary score is relative reduction in equal-date MSE versus history plus
A0. Require ≥2% on both panels, positive full-development slope, lower
MSE than both simpler baselines and gains on most dates. Also require
positive gain after refitting without the largest development date and
lower loss than all nonzero circular shifts averaged within REC and role,
replacing A span and recomputing mismatch against the real B0 with fixed
fits. Require 30 cases, 3 dates and 10 movable cases per panel. Nonpositive
gain on a supported panel or a nonpositive slope on supported development
fails H05. Otherwise mixed or sparse is inconclusive.

The tempo programs of this plan are not part of this folder. Only the release screen above is used here.
