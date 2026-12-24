# W04 · Does the ordered two-coda history explain the sharp fourth click?

2026-12-23 · @SeiOkami with Codex · [W04](../discoveries/fourth-click.md)

## Question and closest result

Can the lengths of a same-role caller's two most recent completed codas, in
their observed order, account for the W04 sharp-fourth-click association with
reaching seven marks better than the latest coda alone or an unordered pair?
This is a structural history rival: recent sequence state may determine both
the fourth-click rhythm and the current call's length. It does not test a
continuation-stage interaction, reserved for #1910. The closest result is
[#1358](https://github.com/DenisSergeevitch/whales2human/pull/1358): the
W04 cue's equal-date Brier gain over recent-length and pace history was
`+0.007523` on 337 calls with 37 sevens from six reused S01 dates, with a
descriptive date interval crossing zero. Those outcomes and #1358's features
are known exploratory results. This is a new, retrospective reanalysis of
the same annotations, not a replication or held-out encounter test.

## Source and scope

Use only the pinned S01 `sperm-whale-dialogues.csv` view, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`,
from the already-used W04 launch views: sw106a (2014-04-16), sw114b
(2014-04-24), sw119b (2014-04-29), sw061b (2015-03-02), sw078a
(2015-03-19), sw085a (2015-03-26) and sw090a (2015-03-31). Keep one
source-table view per event; do not join S19A, `DominicaCodas.csv`, or other
overlapping views. The source article is CC BY 4.0, but the pinned table has
no separate explicit license. Publish aggregate results and synthetic or
derived code only; do not redistribute source rows. No raw-audio access or
independent boundary/source validation is assumed.

The unit is an eligible annotated coda in its source `REC`; the local `Whale`
label is only a caller proxy. Use the W04 #1358 opening gate: positive gaps
1–3, gaps 1 and 2 each at least 220 ms, gap 3 in `[15,160)` ms, and sharp
when `6 × gap3 < gap1 + gap2`. The binary outcome is whether the current
annotated row reaches at least seven marks. Do not use any current-call mark
after click four to determine eligibility, features or exclusions. A row
with a mark from another row within 2 ms of any of the first four current
marks is excluded; stop this guard at click four. Report missing/invalid
prefixes, rejected competing marks, absent history, ties and all date counts.

## Prospective history and comparisons

At the current call's onset, inspect only source marks timestamped strictly
before onset, within the preceding 30 seconds and in the same `REC`. A prior
row contributes a visible mark count only when its latest visible mark is at
least 500 ms before current onset. Count only those visible marks; do not use
the prior row's final count, later marks, or whether it resumes. This is an
as-of mark-stream cutoff on retrospective row/role assignments, not evidence
that unannotated time was silent. Require two distinct accepted prior rows
with the same `Whale` label, unique latest starts and positive visible counts.
Order those rows by their onset before the current call. Keep all models on
the identical two-history eligible cohort. Do not borrow across `REC` or
across local caller labels.

Fit forecasts of reaching seven with log gaps 1, 2 and 3: (A0) no prior
length and no W04 sharp indicator; (A) no prior-length feature plus sharpness;
(B) latest accepted same-role visible length plus sharpness; (C) the two
lengths as separate ordered features (older, latest) plus sharpness; (D)
their unordered mean and absolute difference plus sharpness. The fixed
unordered summary preserves pair level and spread but removes which length
came first. Standardize each feature using training-fold mean and population
standard deviation (constant features become zero); fit ordinary squared
loss with an L2 penalty of 1 on standardized slopes and an unpenalized
intercept; clip predictions to `[0,1]`. Hold out each complete
actual calendar date in turn; fit only on the other dates. Do not combine
dates or use random call splits. All comparisons use the same rows and folds.

Primary scores are paired Brier losses, first equal-weighted over held-out
dates and also pooled by call. Report A's W04 gain over the same model without
sharpness as a descriptive calibration check; primary rival comparisons are
`B − C` and `D − C` Brier loss (positive means ordered two-call history is
better). Give every fold and all case predictions. Use 10,000 paired
whole-date bootstrap resamples, seed `4031`, nearest-rank 2.5th/97.5th
percentiles, for both primary differences. The evidence gate is at least
four scorable dates, 20 sharp calls and 20 seven-mark outcomes. With the gate
met, support the ordered-history claim only when both differences are at
least `+0.005`, both interval lower bounds are above zero, and both remain
positive after deleting and refitting without the date with most eligible
calls (earliest date breaks ties). With the gate met and either difference
nonpositive, reject the claim; otherwise mark it unresolved. These are
descriptive within-sample rules, not population-level inference. No
confidence interval treats calls as independent.

Report whether prior rows later resume after the 500 ms cutoff strictly as a
diagnostic, without changing any feature or eligibility. A 1 s timeout is a
descriptive sensitivity only and cannot replace the primary verdict. No
threshold changes or alternate feature definitions after seeing new scores.

## Replay and limitations

The independent checker must rebuild the cases directly from source marks,
repeat role/history/cutoff and exclusion decisions, and independently
recalculate the fold predictions and date bootstrap. Expected command pair:

```sh
python3 -I experiments/w04_two_prior_sequence.py "$D/S01/sperm-whale-dialogues.csv" --cases
python3 -I experiments/w04_two_prior_sequence_check.py "$D/S01/sperm-whale-dialogues.csv"
```

The table gives incomplete annotations and retrospective labels. Therefore
the result can compare these recorded histories but cannot establish a
live-available sequence, stable caller identity, independent coda boundaries,
causation, or communication to another whale. If the two-history cohort is
too small, report that concrete gap and do not loosen the eligibility rule.
