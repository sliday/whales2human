# Plan: does a W01 closing cue predict that another voice starts sooner?

Frozen before any listener latency, start rate or W01-to-reply association
was computed. Status: **exploratory** on the S01 development dates. Those
dates already supplied the W01 ending counts. They cannot confirm a new
listener rule. Later S01 dates are spent and are not used.

Parent: [W01](../discoveries/closing.md). Related listener tests that asked
different questions: [T-189](../theories/failed/identity-reply.md) (identity
coda and reply delay), [T-253](https://github.com/DenisSergeevitch/whales2human/pull/253)
(whether the reply copies the caller's final slowdown),
[T-274](https://github.com/DenisSergeevitch/whales2human/pull/274) (coda
length and pause before a reply),
[T-359](../theories/failed/recipient-clock.md) (the caller's last click and
the next start). This plan asks whether the **W01 trigger itself**, at the
click where it becomes available, forecasts the other annotated voice's
next start.

## Question

[W01](../discoveries/closing.md) forecasts that a rapid coda with a long gap
from click nine onward often has at most two clicks left. If a listening
whale can use that slowdown, it might start its next coda sooner after the
trigger than after a comparable call that has not yet slowed.

The rival is that the other voice's own recent pace, the time already spent
in the caller's coda, and the shared exchange already predict the next
start. A second rival is annotation: local `Whale` numbers are recording
labels, not proven animals, and overlapping calls are common.

- **Acoustic distinction.** At click \(k \ge 9\), the W01 trigger is the
  first gap of at least 100 ms from the gap ending at click nine. A peer
  call has reached click \(k\) and has not yet crossed that 100 ms line.
- **Caller.** The local `Whale` label of the W01-eligible coda.
- **Recipient.** The other local role in the same `REC` whose most recent
  coda **ended** last before the prediction time, provided that ending was
  at most 10 s earlier.
- **Prediction time \(t_0\).** The arrival of click \(k\) on the caller's
  coda. For a trigger, \(k\) is the W01 trigger click. For a peer used only
  in the matched comparison, \(k\) is the trigger's click number. Features
  use only clicks and other-role endings at or before \(t_0\).
- **Behaviour and horizon.** The start of the recipient's next coda that
  starts strictly after \(t_0\). Latency \(L =\) start \(-\, t_0\). Score
  only if an annotated recipient start falls in \((t_0, t_0 + 10]\) s.
- **Expected direction.** Shorter \(L\) after a W01 trigger.

## Who qualifies, abstentions and coverage

Use [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`,
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Development dates only: 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02,
2015-03-19, 2015-03-26 and 2015-03-31. One tag per date, the same primary
tags as several earlier S01 listener tests: `sw106a`, `sw114b`, `sw119b`,
`sw061b`, `sw078a`, `sw085a`, `sw090b`.

W01 eligibility follows [closing.py](closing.py): at least nine clicks,
every gap at least 15 ms, first two gaps at most 230 ms, and an opening
pace from 30 through 60 ms. Duplicate views are **not** collapsed by the
W01 first-view rule. A coda is dropped if another same-day tag in S01 has
a row with the same click count and every gap within 2 ms. That screen
treats a disputed credit as unusable for a listener test.

A **trigger opportunity** is a W01-eligible coda on a primary tag whose
first 100 ms gap from click nine onward occurs at click \(k\). \(t_0\) is
the time of that click. The remaining clicks after \(t_0\) are not used
to decide eligibility or to build features.

Abstain, and count each class separately, when:

1. no other role in the same `REC` has a finished coda before \(t_0\);
2. that recipient's last coda ended more than 10 s before \(t_0\);
3. the recipient has fewer than two finished codas before \(t_0\), or its
   last start-to-start interval exceeds 30 s;
4. a recipient coda started after the caller's coda started and at or
   before \(t_0\) (the other voice was already in a call);
5. the recipient's last coda is still active at \(t_0\).

If no annotated recipient coda starts in \((t_0, t_0 + 10]\) s, the
outcome is **unknown**. S01 is a partial annotation, so a missing start
is not silence. Unknowns are not scored as long latencies. Report their
counts by trigger versus peer. A bound that places every unknown at
\(L = 10\) s is labelled only as a bound.

Roles stay local to a recording. Role 1 is not treated as the tag wearer.

## Models, split and score

Primary response \(y = \log_{10} L\). The LODO fit uses the **union** of
scored trigger opportunities and scored peer opportunities. A trigger
opportunity is scored at its W01 click \(k\). A peer opportunity is a
W01-eligible coda that has reached click \(k \ge 9\) and has not yet
crossed 100 ms from click nine through \(k\); it is scored at that
click's time, with the same recipient rules. A peer call may contribute
at more than one \(k\) while it remains untriggered. Each
\((\text{call}, k)\) pair is one opportunity. All opportunities from one
date stay in one fold.

Baseline features, all available at \(t_0\):

- \(\log_{10}\) of time since the recipient's last coda ended;
- \(\log_{10}\) of the recipient's last start-to-start interval;
- \(\log_{10}\) of time from the caller's first click to \(t_0\);
- click number \(k\);
- the caller's W01 opening pace.

The full model adds \(I(\text{W01 trigger at } t_0)\). Ordinary least
squares.

- **Split.** Leave one development date out. Fit on the other dates.
- **Score.** Mean absolute error of \(y\) on the held-out date, then the
  unweighted mean of those seven date MAEs. Gain = baseline MAE − full
  MAE. Positive values favour the closing cue.
- **Shuffle.** Permute the trigger label among eligible opportunities
  within each date and `REC`, keeping each recording's trigger rate, then
  refit the same LODO pipeline. 1,000 permutations, seed `20261221`.
- **Matched comparison.** For each scored trigger, take up to three
  scored peer opportunities on the same date and click number whose
  elapsed time to click \(k\) is within 100 ms and whose opening pace is
  within 10 ms. Rank by elapsed-time difference plus four times the pace
  difference. Compare the trigger's \(\log_{10} L\) with the mean of its
  matched peers. Report the equal-date mean of (peer mean − trigger).
- **Dominant date.** `sw061b` supplies most S01 rows. Drop it from
  training and testing, refit LODO on the remaining six dates, and
  report.
- **Secondary, not used for the verdict.** Brier score for a recipient
  start within 2 s, and the share of scored starts that fall before the
  caller's annotated last click.

## What would make the prediction fail

The sample is an **evidence gap** if fewer than 30 scored triggers remain,
or if fewer than four dates have at least three scored triggers.

The closing cue is **supported** on these dates only if all of the
following hold:

- (a) the date-averaged LODO gain is \(> 0\) and above the 95th percentile
  of the shuffle gains;
- (b) the gain is positive on at least 5 of 7 dates;
- (c) the fitted trigger coefficient is negative in at least 5 of 7 folds;
- (d) (a) still holds after dropping `sw061b`;
- (e) in the matched comparison, the equal-date mean of
  (peer \(\log_{10} L\) − trigger \(\log_{10} L\)) is \(> 0\).

The prediction **fails** if the date-averaged gain is \(\le 0\), or if the
shuffle \(p\)-value is \(> 0.20\). Any other miss of (a)–(e) is
**inconclusive**. A failed or inconclusive result does not change W01.

Even a pass would be an exploratory association on reused dates. It would
not show that a particular whale heard the cue, that the labels are
animals, or that the slowdown means "finished".

## Independent check

A second script, written without importing the scorer, must reproduce the
eligibility counts, the scored trigger and peer counts, the seven date
MAEs at printed precision, and the matched-comparison sign. Disagreements
are reported and the original analysis is corrected openly.

## Data already examined

Before this plan: S01 column names, the published W01 rule and Caribbean
forecast counts, the list of development dates, the primary-tag convention
used by earlier S01 listener tests, and the existence of later reply-delay
tests that used different cues. No recipient start time, latency, start
rate or W01-to-reply table was computed for this question. Earlier work in
this repository on S01 scored W01 endings, W02 dives and other listener
rules. Those runs did not test this cue.

## Strongest remaining limits after any score

Local labels can split or merge callers. Travel time to one tag is
unknown. Partial annotation can hide a start. Matching on click number
and pace does not equalise remaining call length, which is why the
primary outcome uses a fixed clock from \(t_0\) rather than "before the
last click".
