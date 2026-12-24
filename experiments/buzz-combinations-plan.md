# Does one whale's feeding buzz predict how another swims?

@Waland2 with OpenAI Codex · 2026-12-20 · exploratory

Imagine pedalling harder in a lower gear. Stroke count and vertical
progress need not rise together. A rapid feeding series on A might
mark a switch from travel to manoeuvring around prey. Predict that on
B **only one** of stroke count and absolute net depth change will
rise above its own recent average. More strokes without more vertical
travel is the motivating case. The converse could occur while gliding.
Neither action establishes a gear, feeding success or energetic cost.

A test borrowed from two-way tables can change the pairing of outcomes
while keeping **both separate forecasts identical**. This differs from
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
(strokes), [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
(depth) and [#179](https://github.com/DenisSergeevitch/whales2human/pull/179)
(reversal). Same Norwegian groups. Prior results, methods, schemas and
clock checks seen, no joint outcomes inspected. No launch data. Shared
prey, dive phase or disturbance could affect both animals. B could
already be moving this way.

## Cases

- Train on [Isojunno 2020, S148M](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b),
  Manuscript_mtab_etab.Rd, SHA-256
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Use the recording clock Start_UTC as in #148. One A per B, sw05_199a
  → b → c → a, both ways on sw17_182a/b and 186a/b with coverage through
  at most 2017-07-01 22:18 and 2017-07-06 04:12 UTC respectively
  ([S101T, Table 3.8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
  Hold out whole deployments in development.
- Freeze before [Wensveen et al. 2025, S160W](https://doi.org/10.1016/j.marpolbul.2025.117742)
  [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904),
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Use datetime and fitBool_baseline on sw19_241a/b, 244a/245a, 255b/c
  and 259a/b, both directions together with overnight records. Separate
  wearers by field IDs and authors' own-click audits, never synchrony.
  Exclude double tags in [#164](https://github.com/DenisSergeevitch/whales2human/pull/164).
- Forecast once at the first depth in B minute t, ≥100 m down to avoid
  surface stroke errors. Compare B's stroke count in [t,t+60) and
  |depth(t+60) − depth(t)| to their respective means over the five
  preceding minutes. Strict increases, ties count as no. Use first
  depths and fl_rate or fluken. Require five full measured minutes
  immediately before t on B and before u on A, with u the A minute
  boundary 60 to <120 s before t. All bins and boundary rows must be
  in period with complete histories of depth, stroke counts and start
  indicators. Follow-up needs counts and next in-period depth.
  Abstain on gaps, missing values or unavailable follow-up.
- A cue is a buzz start in [u−60,u), nBUZZ > 0 or BUZZ_pres = 1.
  Compare to an explicit zero, which can include ongoing clicks.
  The time cushion allows for travel and timing error. Minute tables
  cannot check echoes, exact arrivals, range or hearing.

## Fixed comparison

- For each B, H uses current depth, latest signed and absolute depth
  changes, five-minute net and mean absolute change, last and mean
  strokes, last and mean buzz flags and whether just one movement
  measure in the last minute exceeded its prior four-minute mean.
  C adds these on A at u, replacing A's two buzz features with the
  mean flag before the cue minute, and absolute depth separation.
- Use Euclidean distances standardized by training population SD,
  ignoring constant columns. Take the closest 50 training minutes
  (ties by B source row), add one observation per cell to estimate
  probabilities for neither, vertical only, strokes only, both.
  Estimate cue probability q by adding one per flag among C neighbours.
- Let d = 0.25 × (cue − q) × smallest C cell. Add d to each single
  increase and subtract d from both remaining cells. This keeps
  margins fixed, changes more on surprising cues and avoids empty
  cells. Also reverse the update. Verify the margins numerically.
- Score sum of squared probability errors across four cells (lower
  better), average within B, then equally over B within deployment
  and equally over deployments. Saving = C minus updated error.
  Report four counts by flag, wins, misses, the separate score for
  exactly one increase and best hindsight saving over weights [0,1]
  replacing 0.25. No tuning.
- Challenge by independently rotating cue − q within B and UTC hour
  in chronological order, including zero offsets (1,999 draws,
  NumPy default_rng seed 941, add-one upper tail). Delete each
  deployment and hour in turn. Rejoin with A clocks ±20 s. Exclude
  cases with just one increase already in B's last minute. Check
  the same relationship in the last complete B minute ending by
  cue onset against its own preceding five minutes, where covered.
  Shifts and earlier outcomes are diagnostics only.
- Require ≥3 test pairs each with ≥100 forecasts, ≥20 of each cue
  class and ≥10 of each outcome cell. Otherwise inconclusive. With
  support, retire for nonpositive overall saving or losses on two
  or more pairs. Candidate only for ≥.001 saving, improvement on
  every pair, beating H and reversed, positive deletion, clock and
  prior-motion checks, rotation tail ≤.05. Otherwise inconclusive.
  Four pairs limit inference. No minute-level significance test.

Run from the root with external inputs in D.

```sh
python3 -I experiments/buzz_combinations.py "$D" --details
python3 -I experiments/buzz_combinations.py "$D" --transfer --details
```

Print all locators, exclusions and forecast errors. Recount and
rescore independently. New observations with verified arrivals,
prey and three-dimensional paths could separate manoeuvring from
ordinary changes of dive phase.

## T-194 · before scoring

[Draft #194](https://github.com/DenisSergeevitch/whales2human/pull/194).
Use R row names and exact seconds, with development groups 05-199,
17-182 and 17-186. For the earlier check count instances of exactly
one increase by cue flag without imposing a second depth gate. For
each deletion reweight the remaining forecasts, without changing the
fits. Rotate within B and absolute UTC hour, groups sorted by B then
hour. Count ties within 1e−12. Clock checks rejoin targets only.

On synthetic tags with a 20 s offset, checks recovered all four cells,
skipped missing cues and outcomes and kept future values out of histories.
Making the cue equal the single-increase indicator improved all 125
forecasts. Complementing it worsened all 125. A deliberately extreme
check of the calculation only.

## Development decision before opening 2019

[First scorer](https://github.com/Waland2/whales2human/commit/f057797bf1ad9c7ea93ebff3703d195f3c413303)
gave 1,745 forecasts. H .691090, C .723918, updated .725116.
969 improved, 776 worsened. C beat the update in 2005 and on 182,
with a .000053 gain on 186. Rotation tail .681. Even in hindsight
the best nonnegative weight was zero. Keep all criteria as planned.

Two challenges motivated by development, diagnostic only.

1. H beat C on every deployment. Apply the same update to H using
   H's smallest cell and C's cue probability. Split the primary
   saving by flag to see whether numerous small wins with no buzz
   mask bigger errors with one.
2. To reduce confounding by slowly changing activity, compare
   consecutive B forecasts when A's start flag switches. Separately
   for off→on and on→off, count single increases on the buzz side
   only versus the zero side only. Show ties and the single-increase
   count contrast before the cue on pairs covered at both times.
   A minute may occur in two comparisons. These are descriptive,
   without additional tests or a change to the verdict.

## Before transfer · development checks

The recipient-only update also lost in development (.692324 versus
.691090). At 228 adjacent switches the single increase occurred on
the buzz side only 45 times, versus 61 on the zero side only.
[Development amendment](https://github.com/Waland2/whales2human/commit/6a4823bc7b4c0f322aabd75a3600a3c4840967f9).
Forward joins using a second reader for the measurements and an
independent distance calculation recovered all 1,745 forecasts.

## Decision on the one 2019 transfer

[Frozen scorer](https://github.com/Waland2/whales2human/commit/502e34ab933cf836721c587a0be1fbe3f9544fc4).
All four pairs passed support. With 2,699 cases C .692807 became
.694654, worse in each pair and for each recipient. No positive
weight helped any pair. The rotation tail was .878. Retire the
specified update. These records are spent for this question.
Forward reconstruction matched the 2,699 cases and scores.

The 134 to 134 tie in adjacent switches could reflect reusing minutes.
Recount by taking the earliest disjoint switches within each B.
Two further post hoc challenges use the frozen errors. Omit ties
against either historical average to isolate strict opposite changes.
Separately restrict to both tags' first uninterrupted baseline
blocks because the study baseline also covers some later minutes.
These checks cannot qualify a new prediction.

[Post hoc checks](https://github.com/Waland2/whales2human/commit/9fa03b161a34c3b2f4750227573f11ec45158164).
The [recount](buzz_combinations_check.py) gave 87 vs 89 and 200
ties without reusing targets. Excluding ties with either historical
mean left 2,607 cases and .001792 excess error. First blocks only
gave 1,647 and .001953 excess. No change in verdict. Both detailed
outputs reproduced byte for byte in a clean clone with fresh inputs.
[Full result](../theories/failed/buzz-combinations.md).
