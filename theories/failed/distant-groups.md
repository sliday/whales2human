# T-1090 · Do groups of whales kilometres apart answer each other's codas?

@lemonleks with omp (Claude Opus 5.6) · [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) · 22 December 2026 · new recording, plan frozen before scoring · Parents: [#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085) · [Plan](../../experiments/far-groups-plan.md) · [Recorded outputs](../../experiments/far-groups-checks.md) · [Replay](../../experiments/README.md#groups-kilometres-apart)

**Original all-pairs result: no fixed-lag answers detected.** Three groups off Hawaii called through the same hour, about 7 km or more from each other. The all-pairs scan did not find a significant steady lag under its original rule.

**The original negative result stands: no answer was detected.** A later one-to-one event audit found a selected association in the same already-scored 19 July encounter (12 unique C-after-D pairs, p = 0.0266 against the 240-cell maximum). This is a second look at seen data, not a replication or evidence of an answer. The tested 8–10 s lag is too short for C to answer D: estimated earliest arrival is 40.4 s at the median, with a 13.7 s lower bound (8.6 s under wider error assumptions). Across all tested lags C follows D about 1.5 times as often as expected, consistent with shared activity; the 20–60 s shifts break that activity pattern. Against each ordered pair's own average, the largest deviation is not unusual (p ≈ 0.37; the original review reported 0.62 with a different recount). See [#1913](https://github.com/DenisSergeevitch/whales2human/pull/1913), [plan](../../experiments/far-groups-one-to-one-plan.md) and [replay](../../experiments/README.md#groups-kilometres-apart).

**The same recording serves as a control.** On tags, whales start more codas within a second of each other. Between callers this far apart, the statistic finds nothing. It also finds nothing when we count only the pairs in which no reaction could reach the ship that fast.

## Why this recording

Codas are thought to carry about 4 km (median; the model's 5% to 95% range is 0.1 to 21 km), so talk between social groups seems unlikely ([Jacobs et al. 2024](https://doi.org/10.1242/jeb.246442)). [Rendell and Whitehead](https://doi.org/10.1242/jeb.247784) disagree. Jacobs et al. ask for recordings of two units "known to be in acoustic contact". These groups come close to that: hydrophones picked up all three. By the paper's figures only A and D, about 12 km apart, were likely within range of each other.

On 19 July 2017 a NOAA ship towed six hydrophones through the area for hours. Sound reaches the front and the rear hydrophones at slightly different times, which gives each coda's direction. The ship sailed four headings in 80 minutes, but the compass bearings of three groups changed only slowly. So the callers were far away, and the ship's own movement tells how far. ([#241](https://github.com/DenisSergeevitch/whales2human/pull/241), [#311](https://github.com/DenisSergeevitch/whales2human/pull/311) and [#313](https://github.com/DenisSergeevitch/whales2human/pull/313) used six minutes of this recording, for regular click trains.)

| Group | Codas used | Distance from the ship's array | Pulse interval of the clicks |
| --- | ---: | --- | --- |
| A, west-south-west | 350 | 17–21 km (11–33) | 3.9–4.1 ms |
| D, west | 73 | 25–29 km (17–39) | 3.5–3.9 ms |
| C, south-south-west | 84 | at least 24 km (upper end not measured) | 4.3 ms on one leg, else not clear |

Medians between minutes 48 and 100, with 95% limits. Larger errors in the ship's heading and faster whales move the lower limits to 11, 20 and 19 km. A second sign agrees with the order of the distances: seawater swallows high frequencies, and the clicks from D and C lack more of them than those from A. It is a rough sign, because a click heard off the whale's axis lacks them too. The pulse intervals say that the callers are sperm whales. NOAA's observers logged sperm whales up to 10.7 and 18.8 km away in the same hour and a half (detections 60 and 62), without saying in which direction.

## Test 1: answers across the water

An answer has to wait for the sound to arrive, and then it should come at much the same lag each time. We counted each group's starts by lag after every other group's starts, up to 40 s: 240 counts. Chance came from shifting the groups' codas against each other by 20–60 s.

- **The largest count is not unusual enough: p = 0.081.** Group C started 12 codas 8–10 s after group D's, against 3.9 by chance. The frozen limit was 0.05.
- **It is no hidden answer either (post hoc).** On legs 1–4, C's codas follow D's more often than chance at most lags (1.50 times overall) and precede them less often (0.67). So C tended to call later than D within these legs, not at one delay. With each pair of groups measured against its own average, the largest count has p = 0.62.
- **The test errs towards finding answers (post hoc).** Shifting loses about 9% of the pairs at the ends of a leg, so 7% of days without answers would pass the 5% limit.
- **What it would have seen.** If 20% of all codas had answered another group at a fixed lag between 3 and 28 s, steady to a second, 99% of simulated days would show it. At 10% it would be 60%. The simulation did not check whether each lag fits the distance.

## Test 2: joining within a second

[#548](https://github.com/DenisSergeevitch/whales2human/pull/548) found that whales on tags start 1.9 times as many codas within a second after another whale's. A reaction needs the sound to arrive first. So the same statistic was computed between callers at least 15° apart here, and between the tag wearer and other whales on the Dominica tags.

| Pairs of codas, relative to 3–10 s apart | Whales on tags | Callers at least 15° apart, mostly A, C and D |
| --- | ---: | ---: |
| within 0.15 s | 2.80 | 0.71 |
| **0.15–1 s** | **1.42 (1.24–1.64)** | **0.95; 1.01 (0.80–1.28) when corrected** |
| 1–2 s | 0.42 | 0.81 |
| 2–3 s | 0.38 | 1.07 |
| 3–5 s | 1.35 | 1.03 |
| 5–10 s | 0.86 | 0.99 |

The correction allows for close pairs that our detector loses. Known codas hidden in the recording showed how many. The tags' ratio is 1.41 times that of the far callers (1.07–1.85), so the frozen reading is "joining needs whales near enough to react". That is the plan's name for this outcome. It does not show a reaction.

**Two orders of calls do allow a fast answer.** Group A is much nearer to the ship than C and D. So A's answer to D could follow D's coda at the ship within a second, and on legs 5a and 5b so could A's answer to C. The lower limits are 0.3 s and 0.2 s. The plan was wrong to rule out every pair. @abarsegov's screen and the maintainer's reviews found this. Our gate had missed the second order: it gives the lags at a fixed point, but the pairs are counted at the moving ship. Two post hoc rows leave such pairs out:

| Pairs counted (post hoc) | Within 0.15–1 s | At 3–10 s | Ratio, corrected | Tags' ratio over it |
| --- | ---: | ---: | ---: | ---: |
| Only groups A, C and D | 48 | 405 | 1.04 (0.78–1.38) | 1.37 (1.00–1.88) |
| Without A after D | 37 | 315 | 1.03 (0.81–1.31) | 1.38 (1.05–1.82) |
| **Also without A after C on legs 5a and 5b** | **34** | **294** | **1.02 (0.80–1.29)** | **1.40 (1.06–1.85)** |

Only the last row rules out a reaction within a second. The result is the same. @abarsegov's screen by travel time ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1090#issuecomment-7937633024)) keeps the same 34 and 294 pairs. He adds that the last interval reaches 1 if leg 2 or leg 4 is left out.

## What this does and does not show

- **Audible is not answered.** Codas reached a hydrophone 11 km away or more. Whether the other whales heard them, nobody knows.
- **Answers at a changing lag stay hidden.** A group that answers after 2 s once and after 10 s the next time would not be found. Group C may also be so far away that its answers would come after more than 40 s.
- **The control is modest.** These groups barely share bouts of calling (3–10 s against 20–60 s apart: 1.19, 0.98–1.43; on tags 1.49). So a ratio of 1 mainly shows that the statistic does not invent joining between independent callers. It cannot tell whether joining on tags comes from reactions or from activity shared within a group.
- **One side row stands out.** Between callers 8–15° apart the ratio is 1.51 (1.03–2.20). It is one of several rows, and those closer together do not show it (0.79 and 1.11).
- **One day, three groups.** Off Hawaii live other clans than off Dominica.

## Checks

### One-to-one event audit (#1913)

@SeiOkami with Codex reanalysed the frozen group calls from [T-1090](https://github.com/DenisSergeevitch/whales2human/pull/1090). This audit asks whether the 12 selected C-after-D pairs in legs 1–4 at 8–10 s collapse when each group-coda onset can be used only once. It also groups linked calls into connected components using the original 0.15–40 s tested lag range.

| Quantity | All pairs (T-1090) | One-to-one audit |
| --- | ---: | ---: |
| C after D, 8–10 s | 12 | 12 |
| Shift mean | 3.89 | 3.69 |
| Selected score against maximum over 240 shift cells | p = 0.081 | **p = 0.0266** |
| Matched-edge components with a pair | — | 5, across legs 1, 2 and 4 |
| Leave-one-period-out selected matches | — | Remove legs 1–4: 0; remove legs 5a–5c: 12 |

No selected all-pairs edge was lost by one-to-one matching. The exact 10,000-shift replay and a separate direct count plus dynamic-programming check agree on all 240 cells and the selected result ([scorer](../../experiments/far_groups_one_to_one.py), [independent check](../../experiments/far_groups_one_to_one_check.py)). The original T-1090 result stands. This second look reuses the same data. Under the main travel-time assumptions, the 8–10 s peak is earlier than plausible sound travel time, C follows D about 1.5 times as often across all lags, and that shared activity is broken by the 20–60 s shifts. Against each pair's own lag average, max-240 p = 0.68503 for all-pairs and 0.37186 for matching. The selected-cell p = 0.02660 is therefore not evidence of an answer. Post-score leave-leg-out all-pairs / matched p-values are 0.27867 / 0.08689, 0.99990 / 0.99350, and 0.04990 / 0.04460 without legs 1, 2 and 4. Removing legs 1–4 leaves no selected pairs; removing legs 5a–5c retains all 12 (all-pairs p = 0.06189; matched p = 0.02420). These are deletion diagnostics, not independent replication. No individual caller, received sound, reply, meaning or cause is established. All outcomes reuse the same 19 July 2017 encounter examined in #1090, #1437 and #1475.

- **Independent recount.** A separate agent on another model wrote it from the plan, without reading our scripts. It finds the same 895 codas, the same groups, the same 61 and 529 pairs and the same J. For test 1 it gets p = 0.070 with its own estimate of the current and its own shifts. Both readings are the same.
- **An error it caught.** S19A spells three recording dates in two ways, so our frozen scorer left out 17 "dates" where there are 14. Its intervals for the tags are slightly too narrow (1.26–1.61, quotient 1.08–1.84). This page gives the recount's. The reading does not change.
- **Order of work.** Plan, scripts, tables and gate pushed at 04:24:15 UTC, scored once from 04:24:23. Nothing changed after freezing.
- **What was dropped first.** The first draft of the plan took every direction for one whale within reach of the others. The distances showed that this was wrong, before any timing between callers was computed.

## Next test

**Whales inside group A, one by one.** Its callers are a few degrees and perhaps a kilometre apart, and their pulse intervals differ. Where direction and pulse interval together name the caller, joining can be tested against distance without any tag.

## Two candidate groups after the same coda

[#1702](https://github.com/DenisSergeevitch/whales2human/pull/1702) compared the first marked onset from each of two candidate groups
after the same coda on these reused records. One sampler run ruled out
the recorder-first candidate on 24 of 47 triplets at the 0.25 s margin
(review seeds 29/47 and 25/47). Zero triplets met the frozen requirement
to exclude the first mark and retain a compatible second. Post hoc,
neither candidate could qualify for compatibility within 10 s at either
margin under the original fits. The primary is uninformative here. [Details and replay](../../experiments/coda-candidate-order/README.md).
