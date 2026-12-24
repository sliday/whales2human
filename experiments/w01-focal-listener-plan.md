# Plan: after a non-wearer W01 cue, does the tagged whale start sooner?

Frozen before any wearer start time, latency, start rate or W01-to-wearer
association was computed. Status: **exploratory**. The seven S01
development dates already supplied W01 ending counts, [T-78](../discoveries/closing-retagged.md)
retagged W01 counts, and [T-463](../theories/failed/w01-listener-start.md)
next-start scores under local `Whale` labels. They cannot confirm a new
listener rule. Later S19A dates are reused for other questions and are
scored only as a frozen secondary panel.

Parent: [W01](../discoveries/closing.md). Closest result:
[T-463](../theories/failed/w01-listener-start.md), which asked the same
timing question on S01 local roles and failed. Shared encounters: S19A
reannotates those Dominica deployments. The observation that can still
separate the explanations is whether the same cue forecasts a sooner
start once the listener is the tag wearer (`Focal` = 1) and the caller
is a non-wearer (`Focal` = 0). Related tests that asked different
questions: [T-253](../theories/failed/ending-following.md) (reply copies
the final slowdown), [T-359](../theories/failed/recipient-clock.md)
(last click and the next start), [T-465](../theories/current/pause-summary.md)
(pause after another coda ends).

## Question

[W01](../discoveries/closing.md) forecasts that a rapid coda with a long
gap from click nine onward often has at most two clicks left. If the
tagged whale can use that slowdown, it might start its next coda sooner
after a non-wearer trigger than after a comparable non-wearer call that
has not yet slowed.

The rival is that the wearer's own recent pace, the time already spent
in the caller's coda, and the shared exchange already predict the next
start. A second rival is annotation: `Focal` is an annotation role, not
independent proof that the tagged whale heard the call, and a recorder
hearing a sound does not show that a particular whale heard it.

- **Acoustic distinction.** At click \(k \ge 9\), the W01 trigger is the
  first gap of at least 100 ms from the gap ending at click nine. A peer
  call has reached click \(k\) and has not yet crossed that 100 ms line.
- **Caller.** A coda on that tag with `Focal` = 0.
- **Recipient.** The same tag's wearer, `Focal` = 1.
- **Prediction time \(t_0\).** Arrival of click \(k\) on the caller's
  coda, on that tag's clock. Remaining clicks after \(t_0\) are not used
  for eligibility or features.
- **Behaviour and horizon.** The wearer's next `Focal` = 1 coda that
  starts strictly after \(t_0\). Latency \(L =\) start \(-\, t_0\). Score
  only if an annotated wearer start falls in \((t_0, t_0 + 10]\) s.
- **Expected direction.** Shorter \(L\) after a W01 trigger.

## Who qualifies, abstentions and coverage

Use [S19A](../SOURCES.md#s19a-retagged-deployment)
`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Keep the file outside the public tree.

Dates are read from `Date`. Numeric `DD-MM-YYYY` is kept. Hebrew month
spellings `מרץ`, `אפר`, `אפריל` and `מאי` become 03, 04, 04 and 05.
Any other month token stops the run.

Primary panel: the seven development dates 2014-04-16, 2014-04-24,
2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. Every
S19A tag on those dates is kept. Tags on one date stay in one fold.

Secondary panel, scored once with the frozen rule: 2015-04-01,
2015-04-07, 2015-04-10, 2016-04-12, 2016-04-24, 2016-05-12 and
2016-05-13. `sw133b` is excluded from both panels because its `Focal`
field is empty on every row.

W01 eligibility follows [closing.py](closing.py): at least nine clicks,
every stored gap from `ICI1` through `ICI(nClicks-1)` present and
positive, every gap at least 15 ms, first two gaps at most 230 ms, and
an opening pace from 30 through 60 ms. The opening pace is the median
of the first six gaps, unless either of the first two gaps is at least
100 ms, in which case it is the median of the six gaps immediately
after the larger of those two. A tie keeps the first.

A coda is dropped if another same-day S19A tag, excluding `sw133b`, has
a row with the same click count and every corresponding gap within
2 ms. That screen treats a disputed credit as unusable. Duplicate views
are not collapsed by W01's first-view rule.

A **trigger opportunity** is a W01-eligible `Focal` = 0 coda whose first
100 ms gap from click nine onward occurs at click \(k\). A **peer
opportunity** is a W01-eligible `Focal` = 0 coda that has reached click
\(k \ge 9\) and has not yet crossed 100 ms from click nine through
\(k\). A peer call may contribute at more than one \(k\) while it
remains untriggered. Each `(call, k)` pair is one opportunity.

Abstain, and count each class separately, when:

1. the tag has no `Focal` = 1 coda that **ended** before \(t_0\);
2. that wearer's last coda ended more than 30 s before \(t_0\);
3. the wearer has fewer than two finished `Focal` = 1 codas before
   \(t_0\), or its last start-to-start interval exceeds 30 s;
4. a wearer coda started after the caller's coda started and at or
   before \(t_0\);
5. the wearer's last coda is still active at \(t_0\).

Coda end time is `TsTo` plus the sum of the stored gaps. If a required
gap is missing, that coda cannot supply an end time.

If no annotated wearer coda starts in \((t_0, t_0 + 10]\) s, the
outcome is **unknown**. S19A is a partial annotation, and missing
annotation at the surface is documented, so a missing start is not
silence. Unknowns are not scored as long latencies. Report their
counts by trigger versus peer. A bound that places every unknown at
\(L = 10\) s is labelled only as a bound.

## Models, split and score

Primary response \(y = \log_{10} L\). The leave-one-date-out fit uses
the **union** of scored trigger opportunities and scored peer
opportunities. All opportunities from one date stay in one fold.

Baseline features, all available at \(t_0\):

- \(\log_{10}\) of time since the wearer's last coda ended;
- \(\log_{10}\) of the wearer's last start-to-start interval;
- \(\log_{10}\) of time from the caller's first click to \(t_0\);
- click number \(k\);
- the caller's W01 opening pace.

The full model adds \(I(\text{W01 trigger at } t_0)\). Ordinary least
squares.

- **Split.** Leave one primary date out. Fit on the other primary dates.
- **Score.** Mean absolute error of \(y\) on the held-out date, then the
  unweighted mean of those date MAEs among dates that have at least one
  scored row. Gain = baseline MAE − full MAE. Positive values favour
  the closing cue.
- **Shuffle.** Permute the trigger label among eligible opportunities
  within each date and tag, keeping each tag's trigger rate, then refit
  the same leave-one-date-out pipeline. 1,000 permutations, seed
  `20261224`.
- **Matched comparison.** For each scored trigger, take up to three
  scored peer opportunities on the same date and click number whose
  elapsed time to click \(k\) is within 100 ms and whose opening pace
  is within 10 ms. Rank by elapsed-time difference plus four times the
  pace difference. Compare the trigger's \(\log_{10} L\) with the mean
  of its matched peers. Report the equal-date mean of
  (peer mean − trigger).
- **Dominant date.** Drop 2015-03-02 from training and testing, refit
  on the remaining primary dates, and report.
- **Secondary, not used for the verdict.** Brier score for a wearer
  start within 2 s, using a leave-one-date-out rate model: the baseline
  probability is the training-set share of starts within 2 s, and the
  full probability is that share among triggers or among peers. Also
  report the later-date panel with the development fit frozen, without
  refitting.

## What would make the prediction fail

The primary sample is an **evidence gap** if fewer than 24 scored
triggers remain, or if fewer than three primary dates have at least
three scored triggers.

The closing cue is **supported** on the primary dates only if all of
the following hold:

- (a) the date-averaged leave-one-date-out gain is \(> 0\) and above
  the 95th percentile of the shuffle gains;
- (b) the gain is positive on at least two thirds of the scored
  primary dates, rounding the required count up;
- (c) the fitted trigger coefficient is negative in at least two
  thirds of the scored folds, rounding the required count up;
- (d) (a) still holds after dropping 2015-03-02;
- (e) in the matched comparison, the equal-date mean of
  (peer \(\log_{10} L\) − trigger \(\log_{10} L\)) is \(> 0\).

The prediction **fails** if the date-averaged gain is \(\le 0\), or if
the shuffle \(p\)-value is \(> 0.20\). Any other miss of (a)–(e) is
**inconclusive**. A failed, inconclusive or evidence-gap result does
not change W01 and does not reopen T-463.

Even a pass would be an exploratory association on reused dates. It
would not show that the tagged whale heard the cue, that `Focal` is
identity, or that the slowdown means "finished".

The later-date panel cannot confirm the rule. If it has fewer than
eight scored triggers, report coverage only.

## Independent check

A second script, written without importing the scorer, must reproduce
the eligibility counts, the scored trigger and peer counts, the date
MAEs at printed precision, and the matched-comparison sign.
Disagreements are reported and the original analysis is corrected
openly.

## Data already examined

Before this plan: S19A column names, Hebrew date spellings, tag and
date lists, `Focal` counts, W01 eligibility and trigger counts for
`Focal` = 0 rows, including the 2 ms same-day screen, the published
W01 rule, T-78 ending counts, and T-463's published S01 scores. No
wearer start time, latency, start rate or W01-to-wearer table was
computed for this question.

## Strongest remaining limits after any score

`Focal` can mis-assign a coda. Travel time to the tag is unknown.
Partial annotation can hide a start. Matching on click number and pace
does not equalise remaining call length, which is why the primary
outcome uses a fixed clock from \(t_0\). S19A and S01 describe the
same deployments, so a pass here would not be independent of T-463.
