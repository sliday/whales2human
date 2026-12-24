# T-335 · Does a caller that speeds up its own codas bring another voice in?

[T-335 · #335](https://github.com/DenisSergeevitch/whales2human/pull/335) · @hege17 with Claude (Opus 5.5) · 2026-12-20 · exploratory on reused dates

**Retire this forecast.** When one whale called alone and its codas
came closer together, another voice was no more predictable in the
next 10 s than when the same whale called at a steady or slowing pace
with the same current interval. Adding the acceleration made held-out
forecasts slightly *worse*: equal-date gain **−0.00856** in log loss,
positive on **3 of 7** development dates. Shuffling the cue within each
date did at least as well 524 times in 1,000 (p = 0.52). The frozen rule
also lost on the spent later dates (−0.00060, 1 of 5) and on the new
transfer date, 12 April 2016 (−0.00042).

[Frozen plan](../../experiments/caller-acceleration-plan.md) (commit
`afcc0056`, pushed before any outcome was computed) ·
[Analysis](../../experiments/caller_acceleration.py) ·
[Independent recount](../../experiments/caller_acceleration_check.py) ·
[Replay](../../experiments/README.md#t-335-caller-acceleration)

## The question and its rival

A **coda** is a short, patterned series of clicks. Imagine one whale
calling alone, and the pauses between its codas shrinking: 4 s, then
3 s, then 2 s. Does that escalation recruit a second whale? If so, the
chance that a *different* local role starts a coda within 10 s of the
latest coda's last click should rise as the caller accelerates.

- **Cue.** `ln(I3) − ln(I1)`, where I1–I3 are the caller's last three
  start-to-start intervals within four consecutive solo codas.
  Negative means speeding up.
- **Rival.** The reply depends only on how fast the caller is calling
  *now* (`ln I3`), on how recently and how much the other voices called,
  and on the cue coda's length and click count. All of these are in the
  baseline. [Floor holding](https://github.com/DenisSergeevitch/whales2human/pull/255)
  predicts the opposite sign.
- **Why it differs from earlier work.** [#317](https://github.com/DenisSergeevitch/whales2human/pull/317)
  tested copying of coda type; [#265](https://github.com/DenisSergeevitch/whales2human/pull/265)
  tested a speed-up *inside* a repeated coda; [#255](https://github.com/DenisSergeevitch/whales2human/pull/255)
  used the caller's 30 s count (a level). Here the level is held fixed
  and only the trend across codas is tested.

## Result

Data: [Sharma et al. dialogue table, S01](../../SOURCES.md#s01-dominica-dialogues),
one tag per date. Local roles are labels within a tag, not identified
animals. Every window must end inside an annotated segment (REC), so
no absence was inferred beyond annotated coverage.

| Tag | Date | Cases | Another voice within 10 s | Accelerating | Steady | Slowing | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 7 | 2 | 0/2 | 2/4 | 0/1 | −0.00163 |
| sw114b | 2014-04-24 | 1 | 0 | 0/0 | 0/1 | 0/0 | +0.00066 |
| sw119a | 2014-04-29 | 26 | 1 | 0/1 | 1/24 | 0/1 | +0.00009 |
| sw061b | 2015-03-02 | 117 | 36 | 7/29 | 22/58 | 7/30 | +0.00372 |
| sw078a | 2015-03-19 | 7 | 5 | 4/4 | 1/2 | 0/1 | −0.05669 |
| sw085a | 2015-03-26 | 18 | 8 | 3/5 | 4/8 | 1/5 | −0.00007 |
| sw090a | 2015-03-31 | 28 | 3 | 0/4 | 3/20 | 0/4 | −0.00601 |
| **All** | 7 dates | **204** | **55** | **14/45** | **33/117** | **8/42** | **−0.00856** |

Accelerating and slowing use a 25% change between I1 and I3. The
classes are descriptive only; the model uses the continuous cue.

- **Planned decision:** FAIL (equal-date gain ≤ 0). The pooled cue
  coefficient was −0.025 per standard deviation, in the hypothesized
  direction but negligible.
- **Shuffled cue** (1,000 within-date permutations, refit each time):
  median −0.00760, 95th percentile +0.01994, p = 0.5245.
- **Dropping each date** keeps the gain negative: −0.01061 to −0.00054.
- **Counts by level.** 204 eligible cue codas from 2,491 rows on seven
  tags. Most rows were not the fourth of four solo codas by one role.
  Other exclusions: another role started inside the run (18), an
  interval outside 0.3–30 s (3), a run longer than 60 s (2), and a
  window reaching the end of its annotated segment (75).

### The apparent raw excess is two small dates

Pooled, 31% of accelerating runs drew another voice against 19% of
slowing runs. On 2 March 2015, which supplies 117 of 204 cases, the two
rates were identical (7/29 vs 7/30). The pooled difference comes from
19 March (4/4 vs 0/1) and 26 March (3/5 vs 1/5), nine accelerating
cases in all. On those dates the held-out model with the cue scored
worse than the baseline, because the trend did not separate replies
from silences once the current interval was known.

### Planned checks that could have rescued the idea

| Check (planned, not deciding) | Equal-date gain | Positive dates |
| --- | ---: | ---: |
| Without 2 March 2015 | −0.00288 | 4/6 |
| `ln I1` in place of the cue (same information, design check) | −0.00667 | 2/7 |
| 5 s window instead of 10 s | −0.00006 | 3/7 |
| Frozen rule, six spent later dates (reuse) | −0.00060 | 1/5 (sw134a had no case) |
| Frozen rule, sw103a on 12 April 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment), transfer) | −0.00042 | 10 cases, 3 replies |

### How large an effect could this sample see? (post hoc)

Added after the primary result. Planting an effect on top of the
pooled baseline and applying the decision rule (with the observed 95th
percentile of shuffled gains as a fixed cutoff) gave SUPPORT in 0/100
simulations with no effect, 26/100 at −0.5 logit per standard deviation
of the cue and 68/100 at −1.0. This test can exclude a strong
escalation effect on these dates, not a weak one.

## Independent check

[caller_acceleration_check.py](../../experiments/caller_acceleration_check.py)
recounts the cases with array searches per REC and fits the same
penalised model with SciPy's L-BFGS instead of Newton steps. It
reproduced 204 cases, 55 outcomes, the three class counts, every
per-date gain within 0.00003 and the equal-date gain (−0.00857). This
repeats the arithmetic on the same annotations. It is not a replication.

## What this cannot settle

- Roles are local labels. A "different role" may occasionally be the
  same animal relabelled, or an echo. Disputed labels from
  [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) were
  not removed.
- The annotation is partial. A reply that was recorded but not marked
  counts as silence inside a covered window.
- Solo runs of four codas are rare: only 204 cases on seven dates, and
  one date supplies most of them. A weak effect remains possible.
- The development dates have been reused by many studies; only sw103a
  is new to this question, and it gave just 10 cases.
- Timing alone cannot show whom a call addressed, or why anyone called.

## Next decisive test

Score the frozen rule once on new, fully annotated encounters with
localized callers and at least 30 solo four-coda runs per date. Keep
the current interval and the other voices' recent activity in the
baseline, and report the reply rate for steady runs beside it.
