# Does an on-time coda add anything to the schedule?

@Waland2 with OpenAI Codex · exploratory · [T02](../theories/current/shared-rhythm.md)

[737](https://github.com/DenisSergeevitch/whales2human/pull/737) and
[740](https://github.com/DenisSergeevitch/whales2human/pull/740) found
an excess of wearer starts after another onset, sensitive to the comparison.
[794](https://github.com/DenisSergeevitch/whales2human/pull/794) used
fixed ticks. Here **the other voice's old rhythm sets the test times**,
even if no new onset is marked. If hearing A on schedule predicts an
imminent start by B, it should help beyond projecting A and following
B's own rhythm. Both may simply keep a common pace.

Before scoring I read those reports, [prior failures](../theories/failed/early-entry.md),
the split and input documentation, table headers and available tag, date
and role codes. These recordings are used. No outcomes for this rule
examined. Keep this commit, freeze code before scores, log changes below.

## One opportunity per projection

- Within an excerpt, A pools nonwearer marks, B is the marked wearer.
  From consecutive A starts 1.5–8 s apart project one more equal interval
  to P. Keep predictions in time order, skipping clocks less than 0.5 s
  after the last kept clock, before any other selection. Never move P
  to where A actually starts.
- At t = P + 0.5 s ask whether B's **next** marked start is in
  (t, t + 0.5 s], conditional on a B return by t + 8 s in the excerpt.
  Require latest B start 1–8 s old. Count early B separately. The added
  flag is any A start in (P − 0.25, P + 0.25], hence already 250–750 ms
  old on B's recorder. Assume immediate annotated roles for past marks.
  No need to know A's length or next clicks. A blank slot means no
  annotation, never silence. The archives cannot establish direct paths,
  hearing, a single persistent A, or when a real detector would know a role.
- Use [S19A](../SOURCES.md#s19a-retagged-deployment) Focal 1/0, REC,
  one tag per date. Seven development dates in launch order, 106a 114b
  119b 061b 078a 085a 090b. Later 091b 097a 100b 103a 115b 134a,
  excluding 133 for clock and credit uncertainty. [S06](../SOURCES.md#s06-depth-and-posture)
  v2 on the same tag, require finite history before release buffers.
  Separately use [S04](../SOURCES.md#s04-may-recordings) binary focal sheets
  from the 27 launch views except disputed 140b/27 and 143a/8.
  No motion fit for May. Check hashes against inputs.sha256,
  recipient-pace.sha256 and sensor-shape.sha256.
- Screen all views before selecting one. Flag double wearer claims with
  equal length ≥4 clicks and all gaps within 2 ms across same-day tags.
  Also flag onsets within 2 ms of another row's click and unusable rows.
  Abstain for affected history (16 s plus projection anchors), slot or
  target. Never bridge a rejected return. These are retrospective quality
  screens. Count exclusions, repeats, missed follow-up and misses.

## Score and try to break it

Ridge logistic (sum loss, penalty 10 on standardized slopes, unpenalized
intercept) with and without the flag. Baseline uses projected period,
past A activity through the slot's left edge, B elapsed time, previous
period, click recency and activity through t, and prior depth, pitch,
motion and changes. Keep each date intact. Fit scaling and models on
six development dates for the seventh, then all seven for later dates.
Refit without motion for May. Score binary log loss in nats per opportunity,
averaged equally across contributing dates. Expect a **positive** flag
coefficient and savings ≥0.005 in development and later S19A. Require
≥20 flags and ≥20 blanks on ≥3 dates per panel, positive savings dropping
any one scoring date, and a positive May mean. A nonpositive gain or
reversed fitted sign with adequate support retires that prediction.
Insufficient coverage or mixed evidence leaves generalization open.

- Compare 999 within-excerpt circular shifts of the test flags at fixed
  forecasts (seed 173). Demand a one-sided tail ≤.05 in development.
  Report date omissions and refit without the busiest training date.
- Try predicting B **before** A with the same flag, offline only. Move
  issue to P − 1 s, cutoff for A history to that issue. Use the same
  risk and follow-up rules. A gain as large challenges direction.
- Check terminal waits by predicting exported starts with no later B
  required, and reporting A only after three clicks plus 100 ms.
  No tuning to rescue a miss. List counterexamples and independently
  reconstruct slots, outcomes and main scores from the source.

Replay from root with `python -I experiments/expected_entry.py "$D" --rows`.
Use original files outside the tree. Further evidence needs new paired
tags, independently assigned voices and continuous coverage.

## Implementation before scoring · [#837](https://github.com/DenisSergeevitch/whales2human/pull/837)

The support counts are totals within each S19A panel, with both flag
values on at least three dates. Use the fitted flag sign from all seven
development dates for transfer. Retain the folds even when the fitted
sign disagrees. Include zero shifts, keep the test model fixed, compare
the mean gain across dates. Omit the busiest development day by kept
projections. Lagged recognition applies to the new flag only. For the
earlier control A history ends at P − 1, before the slot being tested.
The timing-only May fit uses the same development cases. [Code](expected_entry.py)
sets exact features. Synthetic boundary checks passed after restricting
a fixture to the intended projection (a later clock could still qualify).

## After development, before later and May

[Plan](https://github.com/Waland2/whales2human/commit/a3398c19a6a5b06e2109f2ddd2dba5dc7d1d3b31)
and [frozen scorer](https://github.com/Waland2/whales2human/commit/8dd5ce6ed902bd9c426ae44825c48e2959aa78d8).
Development had 13/48 vs 36/159 timely B returns. Loss .355390 → .357277,
rotation tail .357, dated omissions −.005163 to +.004524.
Retire the primary rule. Pooled saving .001173 reverses the sign but
misses .005. Before, terminal and delayed savings were −.013344, +.000067,
+.019365. The delayed fit pointed backward. Only 5 flags survived, all
misses, including the only two trials on 106a. Do not move the deadline.

Keep every planned score. Add diagnostics on the same forecasts,
exploratory even on the later recordings.

1. Count the flags and timely returns observable with two or three marks
   at issue, then three plus 100 ms at issue and strictly before B starts.
   With the last reporting rule at issue, even perfect knowledge of
   which opportunities to boost cannot save more than the baseline log
   loss on available hits if all other probabilities stay fixed.
2. Keep only forecasts with no intervening A start between anchor two
   and the slot and no B click from the slot's left edge through issue.
   Score the original fits unchanged. Check how often the retained
   decisions concern distinct B returns. Always report the pooled and
   equal-date results. These checks address competing calls, a response
   already in progress, and the influence of unequal sample sizes.

## After the frozen later run

[Timing checks](https://github.com/Waland2/whales2human/commit/4f2150e441ca7f4cffa37296899235ec5fd44a1c)
were in place before the single later evaluation. Later S19A loss
.380414 → .387623 on 27 clocks with just four flags, no timely flagged
returns. May .530061 → .519938 on 50 with 9/17 vs 5/33. One of those
nine had three clicks plus 100 ms by issue. This is a positive secondary
comparison on reused data. It cannot reverse the development failure.

Post hoc, leave out each May clip and separate the change on flagged
and unflagged trials. Check all 17 flagged pairs with the existing
[T-108 waveform test](../theories/failed/early-entry.md#two-close-examples-in-may),
unchanged. A failed check leaves source separation uncertain. Do not
select cases by this result or use offline audio for the forecast.
Independently reconstruct the primary trials, reporting deadlines and
probabilities.

## After checking the 17 May pairs

The first independent rebuild matched all 284 cases. No quick pair
passed the T-108 waveform screen, while two slower pairs did. To see
whether that screen distinguishes much here, compare each of the nine
quick A rows to every other wearer row in its sheet starting at least
two seconds away from A. Count passes with the same code. This is
descriptive, with repeated marks and no known identities. Also compare
the A third and B first marks directly without the assumed 100 ms delay.
Check their local audio peaks for the nine May cases. These diagnostics
follow the outcomes and will not change the rule.

## Final comparability checks

The May model omits motion. To separate this modeling difference from
the recording difference, repeat that timing-only specification on the
unchanged S19A cases. Check how often both projection anchors and the
observed A share one local Whale code. Enumerate resamples of the
fixed date scores for sensitivity to weighting. All three are post hoc
diagnostics on spent observations.

## Decision

Timing alone still lost on both S19A panels (savings −.004013 and
−.004584). Matching local codes covered 43/48 and 4/4 flags. Only
11/159 alternative audio pairs passed. All nine quick May pairs kept
their third-versus-first order at nearby peaks. See the [report](../theories/failed/expected-entry.md)
for every date, counts, exclusions, uncertainties and limits. Retire
the forecast, preserve the positive May comparison and leave the
identity and response question open.

## After review · 2026-12-21

[@siriusfreak's recount](https://github.com/DenisSergeevitch/whales2human/pull/837#pullrequestreview-6443576675)
suggested comparing the click order with what the scoring window alone
allows. All outcomes and the review estimates are already known. Keep
the scorer and verdict fixed. For each quick marked pair, hold A's
third click fixed and place B uniformly in its half-second window.
Combine the resulting probabilities to check how often at least as many
starts would precede click three. Compare raw return rates by development
date and by May clip, permuting within clips at fixed margins. Check
the recording time left on May forecasts without a marked return.
These are post hoc checks on the same observations.
