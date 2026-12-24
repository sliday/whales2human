# Plan: does T-1171's 4 ms limit survive a sound delay, and does it hold for one whale?

Written 2026-12-24. The second question was added the same day on the captain's ruling. Revised after gates 1 and 2. Type: **post hoc correction** (exploratory, on spent encounters). It recalibrates a method. It is not new evidence about whales, and the listener stage stays at 0 of 4.

**Outcomes seen so far:** T-1171's published scores of the real pairs, and exploratory versions of every main number below (section 11). No statistic of a real same-minute pair with a delay is computed here.

> **This file is not for the outside author or the recounter.** It shows seen and expected results. They get `plan-outside.md` and the data file named in section 2, and nothing else: no other file of this run, no T-1171 program or page, no free group's folder, no planner's or reviewer's program. If the two files ever differ in a rule, stop and settle it before the freeze.

## 1. Two questions, two verdicts

Each question has its own cells, checks, verdict and wording. Neither verdict can change the other.

### Question 1: extra travel time

[T-1171](../../theories/current/side-by-side.md) says that one foraging whale's click moves another's next click by less than about 4 ms. Its score uses the time at which A's click reaches the array. B can answer only what reached B. Seen at the array, the click that B answers is older by

**L = (A to B + B to array - A to array) / speed of sound.**

L lies between 0 and 2 x (A to B) / speed of sound. The [frozen plan](../../experiments/beat-pace-plan.md) (section "Beat", last paragraph) says that this only rotates the phase if it stays about constant within a minute. That is not enough: A's pace must stay constant too.

| | This correction | Strongest rival |
| --- | --- | --- |
| Mechanism | A's pace wanders, so a delay blurs the phase | Little is lost. The apparent loss comes from A clicks that the array missed |
| Squared push kept at 1 and 2 s, missed clicks filled in | below 0.8 | 0.8 or more |
| Push of 4.5 ms (4 / sqrt(0.8)) made at 1 s | still open | excluded |

### Question 2: one whale only

The page says "One whale's click moves another's next click by less than about 4 ms". The planted sets behind it have **every whale heard pushing B at once**. The frozen plan and the program say so. The page does not say it beside the limit. It does warn that a stronger effect of the nearest neighbour "may be diluted".

| | This correction | Strongest rival |
| --- | --- | --- |
| Mechanism | The beat averages over all pairs. If one whale pushes, most pairs carry nothing and the push is diluted | T-1171 also published a beat with the nearest whale only (+12.1248). It is hardly diluted if the nearest whale is the one that pushes |
| Push of 5 ms from the nearest whale, no delay | missed by **both** published beats in clearly more than 2.5% of sets | caught by at least one of them |

**What "one whale" means here.** The main meaning is **the whale nearest in direction in each minute**. It is the kindest to the published limit: some whale pushes in nearly every minute that can be scored, and a published beat was made for this case. The second meaning, **one fixed partner for a whole track**, is closer to how a pair would behave. But the partner is often absent, and no published beat matches it. It is reported and never decides. Nearest in direction is not nearest in distance.

### Both questions

**Unit of independence:** the encounter. There are three, all spent, and one (16 July 2017) holds about 80% of the information. More planted sets make the arithmetic more precise. They add no whales.

## 2. Data

`experiments/beat-pace-trains.txt`, made by @lemonleks from NOAA PIFSC recordings ([S08](../../SOURCES.md#s08-hawaiian-array)).
SHA-256 `50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398`.

One line is one followed whale ("track"): date, track number, time of the first click, the times from each click to the next, then `|`, the first 10-s bin, and one direction per bin.

- Click times are in units of 10 microseconds since the start of that encounter. Divide by 100,000 for seconds.
- Directions are in units of 0.05 microseconds. Divide by 20,000 for ms. `-` means no direction in that bin.
- 10-s bin b covers 10b to 10(b + 1) seconds. Minute w holds bins 6w to 6w + 5, so a click at time t is in minute floor(t / 60).
- Tracks: 705 (16 July), 837 (18 September), 2,020 (28 October).

No split: all three encounters were used before. The development day, 31 July 2017, is not used.

## 3. The score: T-1171's, with one rule for exact ties

Copied from [`beat_pace.py`](../../experiments/beat_pace.py). All medians average the two middle values if the count is even. All inequalities are strict unless written otherwise.

### Exact ties

Recorded clicks and directions are whole numbers of small units, so exact ties happen. Without a rule, the rounding of the computer decides them. **Two values that differ by at most 1e-9, in the unit of the comparison (seconds, ms, or a plain ratio), count as equal.** This holds in every section:

| Comparison | If equal | Written out |
| --- | --- | --- |
| B's click 15 ms from a click of A | too close, the click is dropped | keep it only if the distance is above 0.015 + 1e-9 s |
| Gap in direction of 0.5 ms | it counts | the gap is at least 0.5 - 1e-9 ms |
| Two smallest gaps | a tie, the first in the file wins | the first A whose gap counts and is at most 1e-9 ms above the smallest gap that counts |
| A's last click at or before s | a click at s is "at or before" | A's last click at or before s + 1e-9 s, wherever a phase is taken, also in the filled copy |
| Whether a pair exists | touching is not overlap, no pair | A's first click + 10M < B's last click - 1e-9 s, and A's last click + 10M > B's first click + 1e-9 s |
| Minute of a click | a click on the boundary is in the later minute | floor((t + 1e-9) / 60) |
| Regular interval | not regular | \|x_k / m_k - 1\| < 0.25 - 1e-9, and 0.3 + 1e-9 < m_k < 2 - 1e-9 |
| Filling, 15% | not filled | \|x_k / (n m_k) - 1\| < 0.15 - 1e-9, with the same limits for m_k |
| Filling, rounding x_k / m_k | an exact half goes to the even number | within 1e-9 of a half counts as a half |

There is no margin for the spread v, the clipping, or the published values +9.1166 and +12.1248. These compare sums of logarithms and cosines, where an exact tie is not to be expected.

**Regular intervals.** Interval x_k runs from click k to click k+1. m_k is the median of intervals k-5 to k+5, using those that exist at the ends of a track. x_k is regular if |x_k / m_k - 1| < 0.25 and 0.3 s < m_k < 2 s.

**Changes.** For each click k of B with x_(k-1) and x_k both regular, the change is ln(x_k / x_(k-1)). It belongs to the minute of click k.

**Minutes of B.** A minute counts if it has at least 15 changes and its spread v = 1.4826 x median|change - median change| is above 0.004. Then e_k = (change - median change) / v, clipped to [-4, 4], and u = 1000 x v x (median of x_k over those clicks), in ms. The unchanged tracks have 560, 523 and 1,167 such minutes.

**Moves.** A is moved by M ten-second bins: M is 12 to 60 or -12 to -60, one value per encounter. An ordered pair (A, B) of different tracks of one encounter exists if A's first click + 10M is before B's last click and A's last click + 10M is after B's first click. Then B "hears" A. No pair is left out as an echo, because none is at its real time.

**Gap in direction, per pair and minute.** Over the bins b of B's minute in which B has a direction at b and A has one at b - M: the absolute value of the mean of (A's direction - B's direction). The pair-minute counts only if at least one such bin exists and the gap is **at least 0.5 ms**.

**Phase.** At time s, take A's last click at or before s. If the interval that starts there is regular, the phase is 2 pi x (time since that click) / interval. Otherwise, or outside the track, there is none.

**Clicks used.** Of the changes in B's minute, keep click k if A has a phase at t_k - 10M, and if each of B's clicks k-1, k and k+1, taken 10M earlier, is more than 15 ms from the nearest click of A. At least 15 must remain. This uses A's clicks as recorded, never the filled ones.

**Sums per pair-minute.** c and s are the cosines and sines of A's phase at the kept clicks, each minus its mean. P_ij = c_i c_j + s_i s_j.

- S = sum over i, j of P_ij e_i e_j
- E = sum over i, j of P_ij r(|k_i - k_j|), with r = 0 beyond 6 clicks
- I = sum over i, j of P_ij squared

r(g), for g = 0 to 6, is one value per encounter: the mean of e_i e_j over all pairs of changes of one whale in one counted minute whose clicks are g apart (g = 0: the mean of e squared).

**Beat = 2 x sum(S / u^2 - E / u^2) / sum(I / u^4)**, in ms squared, over all pair-minutes of the three encounters. Per encounter: the same sums within it.

**Published real values, used as they are:** +9.1166 pooled; +4.0460, +32.7346 and +36.8887 by date; +12.1248 pooled with only the nearest whale ([checks](../../experiments/beat-pace-checks.md)). "Nearest" keeps, for each minute of B, the scored pair-minute with the smallest gap; ties go to the first A in the file.

**These values were made without the tie rule.** The effect of the rule on the real scores is unknown and is not computed here. For scale: among 96 planted sets with the nearest whale pushing, the rule changed a beat by more than 1e-6 in 10, by at most 0.13 ms squared.

The published program groups "nearest" by track number and minute, without the encounter. Here a minute of B belongs to one encounter. In the recorded tracks this makes no difference: no two encounters share a track number and a counted minute.

### One thing the published limit does differently from the score

When T-1171 scores tracks, r comes from **those same tracks**. When it plants a push (`planted` in `beat_pace.py`, used by `--limit` in [`beat_pace_posthoc.py`](../../experiments/beat_pace_posthoc.py)), r stays that of the tracks **before** the push. Pushes from several whales change how B's own changes hang together, so the old r subtracts the wrong expectation. A real push would be in the real tracks and so in their r.

| Reading | r in E | Role |
| --- | --- | --- |
| **Recomputed** | from the pushed tracks, as the scorer does with real data | **main** |
| Published | from the tracks before the push | the anchor, and shown beside the main reading in every cell |

This choice rests on how the scorer treats real data, not on the result. It makes the correction **smaller**.

## 4. Filling in missed clicks of A

A second copy of each A is used **only as the source of pushes**, never in the score.

- Regular intervals stay.
- For any other interval, n = x_k / m_k rounded to the nearest whole number (ties: section 3). If 2 <= n <= 6, |x_k / (n m_k) - 1| < 0.15 and 0.3 s < m_k < 2 s, cut it into n equal parts and treat them as regular.
- Any other interval stays a gap with no phase, so it gives no push. This includes intervals that are too short.

**Why this rule.** All 203,858 intervals were counted without pairing whales. 78,862 are not regular by section 3. Of these, 68,003 have m between 0.3 and 2 s, and only they can be filled. Divided by m, the lengths of these 68,003 peak near 2, 3 and 4 (4,289 at 1.9 to 2.0, 663 at 2.5 to 2.6, 1,071 at 2.9 to 3.0, 358 at 3.5 to 3.6, 489 at 3.9 to 4.0), as missed clicks would. The rule fills 30,199: 15,557, 6,645, 3,858, 2,415 and 1,724 for n = 2 to 6.

We also deleted 1 to 5 clicks in a row from steady stretches and filled them again. The number was right in 98, 98, 96, 93 and 89% of cases. The filled clicks were off by 0.03 to 0.09 cycles (RMS).

**Its limits.** From n = 4 the 15% test accepts every length, so only the cap at 6 acts. The deletion test used steady stretches, which are the easy case. A wrong n adds blur and overstates the loss.

## 5. Score 1: the share of the push that is kept

No noise and no random numbers. All 98 moves are used in every encounter. Delays L: 0, 0.25, 0.5, 1, 1.5, 2, 3, 4 s.

For each pair-minute and its kept clicks (section 3, unchanged tracks), with f(t) A's phase at t in the source track and t'_k = t_k - 10M:

- yc_k = cos f(t'_k - L) - cos f(t'_(k-1) - L), and ys_k the same with sines. A term without a phase is 0.
- N = (sum c_k yc_k)^2 + (sum s_k yc_k)^2 + (sum c_k ys_k)^2 + (sum s_k ys_k)^2
- kept(L) = sum(N / u^4) / sum(I / u^4), over all pair-minutes, moves and encounters.
- **Relative kept share = kept(L) / kept(0)**, with the same source in both.

This is the push on the *interval*, as T-1171's `couple` plants it: the phase at click k lengthens x_k, and the phase at click k-1 lengthened x_(k-1). The two halves of N average over an unknown constant phase.

| Version | Source of the push | Clicks used |
| --- | --- | --- |
| **Filled in (main)** | filled copy | as in section 3 |
| Gaps are "no push" | recorded clicks | as in section 3 |
| Complete stretches only | recorded clicks | only clicks with a phase at t'_k - L and t'_(k-1) - L for **all eight** delays; at least 15 again; c and s centred again |

**Counts to reach**, summed over the 294 encounter-moves: **193,453** pair-minutes and **4,041,573** clicks for the first two versions; **21,720** and **446,992** for the third. These are with the tie rule. Left to rounding they were 193,488 and 4,042,341, 21,721 and 447,032. The relative kept shares change by at most 0.0001 in the main version.

**Where ties occur in the recorded tracks.** The 15 ms rule causes the difference in the counts. Over all 98 moves, two pairs only touch, so they are no pairs. No interval ties with the limits of "regular", of the filling or of its rounding, and no click falls on a minute boundary. Those rules are kept because rebuilt tracks mix recorded and pushed intervals.

Report pooled, by encounter, and without each encounter. Also report the main version without the 1% of pair-minutes (1,934 of the 193,453) that have the largest I / u^4.

**Complete stretches have a kept share but no limit.** They score other clicks, so +9.1166 does not belong to them. Their own real value would be a new statistic of real pairs.

## 6. Score 2: the push that stays open

**One planted data set**

1. Draw one move M per encounter.
2. For every track B, list the whales it hears, in file order. For each, draw a phase a from [0, 2 pi) and a slide q from [-0.2, 0.2) cycles per minute, as T-1171 does.
3. Rebuild B click by click. s_0 is its first click, and

   **s_(k+1) = s_k + x_k + (size / 1000) x sum over whales heard of cos(f_A(s_k - 10M - L) + a + 2 pi q s_k / 60).**

   f_A is the phase in the source copy of A. A whale without a phase adds 0. x_k is B's recorded interval. A is always taken as recorded, even though it is itself pushed when it plays B.
4. Compute regular intervals, minutes, e, u and r anew from the pushed tracks. Directions stay in their original bins. For the "published" reading, r alone is that of the recorded tracks.
5. Score all pairs at move M with section 3, which knows nothing of L. Pairs are those of the recorded tracks.

T-1171 settles its pushes in three rounds instead of step 3. That is not enough for large pushes, so every push here is exact.

**Share** = part of the planted sets with a beat **at or below +9.1166**. T-1171 calls a push excluded when this is 2.5%.

**Random numbers.** numpy `default_rng(1_000_000_000 + 10_000_000 * cell + i)`, with i from 0. The order of the draws:

1. **All three moves first**, by date: `int(rng.integers(12, 61) * rng.choice([-1, 1]))` for 16 July, then 18 September, then 28 October.
2. Then the tracks: all tracks of 16 July in file order, then all of 18 September, then all of 28 October. For each: `2*pi*rng.uniform((0, -0.2/60), (1, 0.2/60), (H, 2))` for its H whales heard, in file order. Columns: a, and the slide in radians per second (2 pi q / 60). With H = 0 nothing is drawn.
3. In the "mixed delays" cells, `rng.uniform(0, 2*L, H)` follows directly after step 2 of the same track.

This is the order of `planted` in `beat_pace.py`.

### Cells

| Cells | Delay | Pushes (ms) | Source | Sets each |
| --- | --- | --- | --- | ---: |
| 1-3 anchor | 0 | 3, 3.75, 4 | recorded clicks | 200 |
| **4 decision, question 1** | **1 s** | **4.5** | filled | **1,500** |
| **5 decision, question 1** | **2 s** | **4.5** | filled | **400** |
| 6 curve | 0 | 4 | filled | 150 |
| **7 comparison, question 1** | **0** | **4.5** | filled | **600** |
| **8 comparison, question 2:** every whale | **0** | **5** | filled | **600** |
| 9-11 curve | 0.5 s | 4, 5, 6 | filled | 150 |
| 12-16 curve | 1 s | 4, 5, 6, 8, 12 | filled | 150 |
| 17-20 curve | 2 s | 6, 8, 10, 12 | filled | 150 |
| 21 no push | 0 | 0 | filled | 50 |
| 22 reference | 0 | 12 | filled | 50 |
| **23 decision, question 2:** nearest whale | 0 | 4 | filled | 150 |
| **24 decision, question 2:** nearest whale | **0** | **5** | filled | **400** |
| 25 nearest whale | 0 | 8 | filled | 50 |
| 26 nearest whale | 0 | 12 | filled | 150 |
| 27-30 nearest whale | 1, then 2 s | 5, 8 at each | filled | 50 |
| 31-34 fixed partner | 0 | 4, 5, 8, 12 | filled | 50 |
| 35-38 mixed delays | mean 1, then 2 s | 4.5, 6 at each | filled | 50 |
| 39-40 wrong whales | 2 s | 6, 12 | filled | 50 |
| 41-42 gaps are "no push" | 1, 2 s | 4.5 | recorded clicks | 50 |

7,300 sets in all. A throwaway version (numpy with numba) took about 0.41 s per set on 8 processes, so **about 50 minutes**, recount not included. The run may stop and resume by cell. Cells, sizes and numbers of sets do not change after the freeze.

**Open, closed, unclear.** From the exact (Clopper-Pearson) two-sided 95% interval of the share:

| Sets | Open: lower end above 2.5% | Closed: upper end at or below 2.5% |
| ---: | ---: | ---: |
| 1,500 | 51 or more | 25 or fewer |
| 600 | 24 or more | 7 or fewer |
| 400 | 18 or more | 3 or fewer |
| 150 | 9 or more | 0 |
| 50 | 5 or more | cannot be shown |

Everything between is **unclear**.

**How the limit is stated.** For each delay: "open up to a ms, closed from b ms". a is the largest open size. b is the smallest closed size with every larger size of that delay also closed. If there is no b, write "no limit found up to X ms", where X is the largest size tried. Cells 4 and 5 belong to the curves of 1 and 2 s. No limit is made by dividing 4 ms by the root of a kept share.

**By encounter.** In cells 1 to 20, also give the share of sets at or below that date's own published value.

### Variants

- **Nearest whale** (question 2, main). In each minute of B (by its recorded click times), only the whale with the smallest gap of at least 0.5 ms pushes; ties go to the first in the file. If there is none, nobody pushes. All a and q are still drawn.
- **Fixed partner** (question 2, reported). Over the whole track of B, only one whale pushes: the one with a gap of at least 0.5 ms in the most counted minutes of the recorded B. Ties go to the first in the file. If no whale has such a minute, nobody pushes. The partner pushes whenever it has a phase, whatever its gap at that moment. All a and q are still drawn.
- **Mixed delays** (question 1, reported). Each pair has its own constant delay, uniform between 0 and twice the mean.

**Missed, for question 2.** A planted set misses the push if its pooled beat is at or below +9.1166 **and** its nearest-only beat is at or below +12.1248, both with r recomputed. "Open", "closed" and the limit then use the share of missed sets and the table above. Give this share for cells 6 to 8 and 23 to 34. Beside it, give each beat's own share, with both r. Compare 1 and 2 s with question 2's own zero delay, because one whale pushes less in total.

The main case of question 1 assumes that every whale heard acts, equally strongly and at one delay. T-1171's 4 ms rests on the first two assumptions too. Real delays also change slowly. The slide q stands in for that.

## 7. Is the planting right?

### Question 1: why did a larger push at 2 s not give a larger beat?

In the idea's runs, 12 ms at 2 s gave a smaller beat than 6 ms. A fault in the planting and a property of the method predict different things:

| Check | Passes if | What it catches |
| --- | --- | --- |
| **Receipt.** In cells 4, 5, 7, 12 to 20 and 22, a second function works out the pushes again from the finished track. Rebuilt interval minus x_k minus pushes must be 0 | within 1e-7 s for every interval | wrong delay, sign, order or unit |
| **Told the delay.** Score cell 20 (2 s, 12 ms) again with A's phase taken from the filled copy L earlier. The kept clicks also need a phase at zero delay, as before. Score cell 22 (no delay, 12 ms) the same way with L = 0 | the first median beat is at least 0.8 x the second, both with r recomputed | a push that is not where it should be |
| **Wrong whales.** Cells 39 and 40: the pushes come from the whales heard at move -M, the score reads move M | at 12 ms, the median beat is below that of cell 21 (no push) with the published r, and not below it with r recomputed | scatter mistaken for signal. If it passes, the old r is what pulls the beat down |

If the first or second check fails, the planting is at fault: **no verdict on question 1.** If only the third fails, the verdict stands and the page says that the cause is not known.

### Question 2: is the push there, and only diluted?

| Check | Passes if | What it catches |
| --- | --- | --- |
| **Receipt** in cells 8 and 23 to 26, as above. In cells 23 to 26 the second function also works out each minute's pusher | within 1e-7 s, and the same pusher | wrong pusher, sign or size |
| **Told the whale.** Score cell 24 again, only over the pair-minutes whose A is the pusher of that minute. Match by minute number: the pusher of minute w is chosen by the gaps in minute w, and pushed at B's **recorded** clicks of minute w. The scored minute w holds B's **rebuilt** clicks. A few clicks near a boundary differ | its median beat is at least 0.8 x the median pooled beat of cell 8 (5 ms from every whale), both with r recomputed | a push that was never made. If it passes, the push is there and the published beats dilute it |

If either fails: **no verdict on question 2.**

## 8. Controls

- **Anchor, first of all.** Cells 1 to 3 with the published r must give 20.5, 6.0 and 2.5% within **10, 6 and 4 points**. That is about 2.5 standard errors of the difference between two runs of 200, so a correct program fails about once in 30. If any fails: stop, no verdict on either question, find the fault. A repeat needs a fault found, not a new seed.
- **Same code path.** On three seeds, the program in a three-round mode with the published r must equal `beat_pace.planted` within 1e-6. For this check alone the 1e-9 margins are set to 0, because the published program has none. A building step, not scored.
- **Two programs, different arithmetic.** Before the freeze, the final program and a second one that does its sums in another way (whole numbers for recorded clicks and directions, A moved forward instead of B back) run on 24 shared seeds in each of the six recounted cases of section 8. Seeds: `1_000_000_000 + 10_000_000 * c + i` with c = 960 to 965, outside the cells of section 6. Pooled and nearest-only beats must agree within 1e-6 in every set. If not, no freeze until the difference is explained. This also covers the reviewer's gap at 2 s (section 11).
- **No push.** The mean beat of cell 21 with the published r must be within 0.88 of the published +4.2527 (3 x 2.0639 / sqrt(50)). If not: stop, no verdict on either question. For question 2 alone, the mean nearest-only beat must also be within 1.55 of the published +6.2437 (3 x 3.6555 / sqrt(50)). Catches errors in moves, pairs or r.
- **Positive control for the kept share.** Replace every A by a made-up whale that clicks every 0.55 s from A's first click on, as long as it is not past A's last, for the phase, the 15 ms rule and the source. Nothing can blur. "Complete stretches" must give 0.99 to 1.01 at all delays, and the main version at least 0.95 up to 2 s (the start of a track costs a little). Catches a loss made by the code.
- **Own past, shared situation, future cue.** Not applicable. Nothing here claims that a whale responds, and moved pairs share no moment.
- **Instrument.** Missed clicks are handled by section 4 and by the two other versions. Before A's track begins there is no phase and no push, which overstates the loss slightly. Clicks of A that the tracker took from another whale are not handled.

### Work by others, from `plan-outside.md` alone

| Part | When | What | Must agree |
| --- | --- | --- | --- |
| **Outside program** | reports before our run | section 5, all three versions | all counts exactly; the relative kept share (main version) within 0.02 at 1 and 2 s, pooled and by encounter |
| **Recount** | after our run, without seeing it | planted sets i = 0 to 99 of cells **4, 5, 7, 8, 23 and 24**, same seeds | see below |

**Tolerance of the recount.** Same generator, same seeds, so the comparison is set by set, not by shares.

- The three moves must be equal, and the pooled and the nearest-only beat, with r recomputed, must agree within **1e-6 ms squared** in every set.
- Exact ties are settled by section 3. What remains is a rebuilt click that lands by chance on the edge of a margin and flips through rounding. Then a set may differ by more, but only if that click is shown, in at most 1 of the 100 sets of a cell, and only if the set stays on the same side of +9.1166 and of +12.1248.
- 100 sets test the program, not the share. Once the recounter's report is in, the recounter also counts the misses in **all** our sets of the six cells from our one-row-per-set table. Those counts must be equal.

**If they disagree,** the captain compares both programs with the text, without looking at which reading helps.

- *The other program departs from the text:* it is corrected and run again. Both versions stay on record.
- *Ours departs from the text:* it is corrected and every cell it touches is run again with the same seeds and set numbers. The page shows both results. The verdict uses the corrected one.
- *The text allows both readings:* **no verdict** on the question concerned.

The outside program and cells 4, 5 and 7 concern question 1. Cells 8, 23 and 24 concern question 2. A disagreement in one question's cells does not stop the other question, unless the fault lies in a step that both use.

## 9. Power

### Question 1

"Full" is the delay as stated. "Half" gives half the phase rotation, which is the same as half the delay. "None" is a constant rotation, which is the same as no delay. The shares come from throwaway sets of the planner and of the reviewer of gate 1, with other seeds: moved pairs only, r recomputed. The two programs give the same beats (section 11), so their sets are pooled.

| World | Share at 4.5 ms, 1 s cell | Share at 4.5 ms, 2 s cell | Cell 4 open | Cell 5 open | Cell 7 closed | **Supported** | Not supported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Full effect** | 4.9% (23 of 472) | 24% (114 of 472) | 0.93 | 1.00 | 0.997 | **0.93** | 0.00 |
| **Half effect** | 1.5% (3 of 200) | 4.9% (23 of 472) | 0.07 | 0.63 | 0.997 | **0.04** | under 0.01 |
| **No effect** | 0.1% (1 of 800) | 0.1% (1 of 800) | 0.00 | 0.00 | 0.997 | **0.00** | 1.00, by the kept share |

The chances average over what these sets leave unknown about each share (Jeffreys prior).

- **"Full" was 0.69 before gate 1.** It rose because the reviewer's 272 sets had more misses, not because a rule was relaxed. With the planner's 200 sets alone it is still 0.69. If the true share at 1 s is exactly 4%, cell 4 is open in 90% of runs; at 3%, in 20%.
- **Requiring cell 7 to be closed costs almost nothing.** The share without a delay was 1 of 800. At a true share of 0.5% the cell closes in 99% of runs, at 1% in 74%.

**The smallest useful effect** is a limit above 4.5 ms at 1 s. `idea.md` fixed it before the r of section 3 was noticed. Half the effect moves the limit less than that, so the likely answer there is "inconclusive". Neither the size nor the delay was changed to gain power. Only the number of sets was.

### Question 2

"Full": only the nearest whale pushes. "Half": each whale heard pushes with chance one half. "None": every whale heard pushes, as in the published limit. All at 5 ms without delay, r recomputed, throwaway sets of the planner and the reviewer pooled. The chances are averaged as above.

| World | Share missed at 5 ms | Cell 24 open | Cell 8 closed | **Supported** | Not supported |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Full effect** | 63% (108 of 172) | 1.00 | 0.997 | **0.997** | 0.00 |
| **Half effect** | 2% (2 of 100) | 0.13 | 0.997 | **at most 0.13** | 0.16 |
| **No effect** | 0% (0 of 472) | 0.00 | 0.997 | **0.00** | 0.98 |

At 4 ms the full effect was missed in 69 of 100 sets, so the 4 ms condition costs no power there.

**The smallest useful effect** is a 5 ms push that escapes, 1 ms above the page's "about 4 ms". If about half of the whales push, the published limit is nearly right, and the likely answer is "inconclusive".

## 10. Verdicts

For each question, apply its rules in this order. The first that fits is the verdict.

### Question 1

All conditions use the main reading: filled in, r recomputed, every whale heard, one delay.

| Outcome | Condition |
| --- | --- |
| **No verdict** | The anchor, the no-push check of the pooled beat, the made-up whale, or one of the first two checks for question 1 in section 7 fails. Or the outside program, or the recount of cells 4, 5 and 7, disagrees beyond section 8's tolerance and the text does not settle who is right |
| **Not supported** | The **outside program** keeps **0.8 or more at both 1 and 2 s**. Or cells 4 and 5 are **both closed** |
| **Supported** | The kept share is **below 0.8 at 1 and at 2 s** in both programs, pooled and in each of the three encounters. **And** cells 4 **and** 5 are **open**. **And** cell 7 (the same 4.5 ms with no delay) is **closed** |
| **Inconclusive** | Anything else |

**What each allows us to write**

- *Supported:* "**If every whale heard pushes at once,** T-1171's limit of about 4 ms holds for sound with almost no extra travel time. At 1 and 2 s of extra travel time the same method leaves larger pushes open", with the curve. The first words stay whatever question 2 gives.
- *Not supported:* the claim that the limit needs a delay term failed this test. Publish the curve.
- *Inconclusive:* publish the curve and say which condition failed. If only cell 4 fails, write that 1 s is not settled. If only cell 7 fails, write that the push may escape without a delay too. The word "supported" is not used.

**What cannot change this verdict:** everything about question 2, the published r, the two other gap versions, mixed delays, limits by encounter, or any cell other than 4, 5 and 7 and the checks named above. They are reported whatever they show. If the published r would support the claim and the main reading does not, the page says so and the main reading decides.

### Question 2

All conditions use the main meaning: only the nearest whale pushes, no delay, filled in, r recomputed, "missed" by both published beats.

| Outcome | Condition |
| --- | --- |
| **No verdict** | The anchor, the no-push check (either beat), or a check for question 2 in section 7 fails. Or the recount of cells 8, 23 and 24 disagrees beyond section 8's tolerance and the text does not settle who is right |
| **Not supported** | Cell 24 (5 ms) is **closed** |
| **Supported** | Cells 23 (4 ms) **and** 24 (5 ms) are **open**. **And** cell 8 (5 ms from every whale) is **closed**, counted by missed sets too |
| **Inconclusive** | Anything else |

**What each allows us to write**

- *Supported:* "The limit of about 4 ms is for a push that every whale heard gives at once. If only the whale nearest in direction pushes, a push of 5 ms escapes both published beats in N% of planted sets, even without a delay." With the curve.
- *Not supported:* the published beats also exclude a 5 ms push from the nearest whale alone. The page needs only the words "from every whale heard" beside its limit.
- *Inconclusive:* publish the curve and say which condition failed. The word "supported" is not used.

**What cannot change this verdict:** everything about question 1 (its kept share, outside program, checks and verdict), the published r, either beat alone, the fixed partner, delays, or limits by encounter. If the fixed partner points the other way, the page says so.

### For both

**Reported whatever the verdicts:** T-1171's `--limit` keeps the old r when it scores pushed tracks (section 3). This is a finding about the method. Every cell shows both r. It has no verdict.

**Never written:** that any whale pushes another, a limit "at X km" (distances are unknown; only "L is at most 2 x distance / speed of sound"), that a looser limit hints at a response, or that [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624)'s limit in Norway is refuted. Its loss is unmeasured. Follow and converge are not touched.

## 11. What has already been seen

*This section, section 9 and the seen results in sections 4, 5, 7 and 12 are not in `plan-outside.md`.*

**On real pairs, by others.** T-1171's scores without a delay, their recount and post hoc variants. [#1728](https://github.com/DenisSergeevitch/whales2human/pull/1728) on false alarms. [#1720](../../theories/failed/moving-search-copy.md) looked for delayed *copies* in these tracks and did not measure a push. We found no beat score of real pairs with a delay.

**On moved pairs.** The free group and the theorist measured kept shares and limits (`idea.md`). The planner's throwaway runs (seeds from 77,000,000 to 86,000,299) gave, for question 1:

| Kept share, relative | 0.5 s | 1 s | 2 s | 1 s by date | 2 s by date |
| --- | ---: | ---: | ---: | --- | --- |
| Filled in | 0.76 | 0.57 | 0.38 | 0.58, 0.62, 0.51 | 0.38, 0.42, 0.32 |
| Gaps are "no push" | 0.66 | 0.45 | 0.27 | 0.46, 0.45, 0.40 | 0.28, 0.28, 0.23 |
| Complete stretches | 0.87 | 0.70 | 0.51 | 0.70, 0.74, 0.70 | 0.51, 0.55, 0.48 |

So our side of the kept-share condition is already known. Only the outside program can still overturn it.

| Share at or below +9.1166, filled in | Sets | Published r | **r recomputed** |
| --- | ---: | ---: | ---: |
| 0 s: 3 / 4 ms | 96 | 30 / 10% | **12 / 2%** |
| 0 s: 4.5 ms | 200 | 4% | **0.5%** |
| 0.5 s: 4 / 4.5 ms | 96 / 200 | 28 / 16% | **6 / 1.5%** |
| 1 s: 4 / 4.5 / 6 ms | 96 / 200 / 96 | 54 / 39 / 29% | **11 / 4 / 0%** |
| 2 s: 4 / 4.5 / 6 / 12 ms | 96 / 200 / 96 / 96 | 75 / 76 / 70 / 73% | **36 / 19 / 5 / 0%** |

- A first batch of 96 sets per cell had only the published r counted: 8% and 2% at 4 and 5 ms without delay, 9% at 5 ms and 0.5 s, 36, 14 and 6% at 5, 8 and 12 ms and 1 s, 77, 60 and 61% at the same sizes and 2 s.
- Anchor, recorded clicks, published r, 96 sets: 20% at 3 ms and 3% at 4 ms (published 20.5 and 2.5%).
- **The idea's "about 8 ms or more at 1 s" and "no limit up to 12 ms at 2 s" come from the published r.** With r recomputed, expect a limit of about 5 ms at 1 s and 6 to 8 ms at 2 s.
- Section 7, 2 s and 12 ms: median beat +5.5 with the published r, +53 recomputed, +115 when told the delay, against +129 without delay. Wrong whales at 12 ms: -11 with the published r, +19 recomputed. No push: +3.8.
- Mixed delays, 64 sets, 4.5 ms, r recomputed: 2% (mean 1 s) and 19% (mean 2 s).
- The made-up steady whale, 4 moves: 1.00 (complete stretches), and 0.98 and 0.97 at 1 and 2 s (main version).

**For question 2.** It was asked because of the first row below, so it is post hoc as well. Planted on moved pairs, r recomputed:

| Who pushes, no delay | Sets | Pooled beat at or below +9.1166 | Nearest-only at or below +12.1248 | **Missed by both** |
| --- | ---: | ---: | ---: | ---: |
| Nearest whale: 5 / 8 ms | 64 | 84 / 41% | 52 / 20% | not counted |
| Nearest whale: 4 / 5 / 12 ms | 100 | 89 / 82 / 11% | 72 / 58 / 1% | **69 / 57 / 1%** |
| Fixed partner: 5 / 12 ms | 100 | 93 / 68% | 88 / 64% | **85 / 55%** |
| Each whale with chance one half: 5 ms | 100 | 2% | 16% | **2%** |
| Every whale: 5 ms | 100 | 0% | 0% | **0%** |

- Nearest whale with a delay, 64 sets, pooled and nearest-only: 5 ms gave 95 and 84% at 1 s, 98 and 86% at 2 s. 8 ms gave 67 and 48% at 1 s.
- Told the whale, 5 ms: median beat +25.6, against +28.5 when every whale pushes.
- So **the answer to question 2 is all but known.** The run repeats it with frozen code and new seeds. Expect 8 ms to be open and 12 ms to be near the 2.5% line.

**At and after gate 1.** The reviewer's own program (`gate-1.md` (working file, not published)), r recomputed: 15 of 272 sets missed at 1 s and 76 of 272 at 2 s (4.5 ms, every whale); missed by both beats, 0 of 72 (5 ms, every whale) and 51 of 72 (5 ms, nearest whale), both without delay. It reached the kept shares and counts of section 5.

- **The gap at 2 s was chance.** On 24 shared seeds in each of four cases (4.5 ms at 1 and 2 s and 5 ms without delay from every whale, 5 ms without delay from the nearest), the planner's and the reviewer's programs gave the same pooled and nearest-only beats within 3e-10 in all 96 sets. Both left ties to rounding in the same way, so this check could not show the ties.
- New sets without delay, every whale: at 4.5 ms, 0 of 600 at or below +9.1166 (25 of 600 with the published r); at 5 ms, 0 of 300 missed by both.
- The planner's sets before gate 1 drew each move just before that encounter's tracks. The later ones use the order of section 6.
- After these, only the points of gate 1 were changed: cells 7 and 8 must be closed and have 600 sets, the recount, the order of the draws, the wording of question 1, the count in section 4. The first can only make "supported" harder.

**At and after gate 2.** The reviewer ran 48 new sets per case (`gate-2.md` (working file, not published)): 5 at 1 s and 10 at 2 s at or below +9.1166 (4.5 ms, every whale); missed by both without delay, 0 (5 ms, every whale), 37 (4 ms, nearest) and 26 (5 ms, nearest). They are not in the power tables of section 9. Those tables were made without the tie rule.

- **With the tie rule, two programs with different arithmetic agree.** The planner's two programs (one as described in section 8, one in seconds and floating point) differ by at most 1.3e-8 in all 192 shared sets: 48 each at 4 and 5 ms from the nearest whale, and 24 each at 4.5 ms with 0, 1 and 2 s and at 5 ms without delay from every whale. Seeds `1_000_000_000 + 10_000_000 * c + i` with c = 950 to 955. Without the rule, 10 of the 96 nearest-whale sets differed by more than 1e-6. No share was counted in these runs.
- Both programs give the counts of section 5, and so did the reviewer's.
- After gate 2, only the tie rule, its counts, the clock of "told the whale" and the check with two programs were changed. No threshold, cell or verdict rule was.

**Where the rules come from.** The bounds of 0.8 and 2.5% and the 4.5 ms at 1 s come from `idea.md` and `decision.md`. **Added after these runs:** r recomputed, the 2 s and no-delay cells as further conditions, each encounter as a condition, the pass marks of sections 7 and 8, and the number of sets. The further conditions can only make "supported" harder.

For question 2, the captain asked for 4 ms without delay. The 5 ms cell, the count of sets missed by both beats, the comparison with every whale and the main meaning of "one whale" were chosen after the 64-set rows. The 100-set rows were run after that, for the power. Each of these choices is kinder to the published limit than the pooled beat at 4 ms alone.

## 12. Steps and output

1. Build: `kept` (section 5), `limit` (sections 6 and 7) and their tests, checked on made-up tracks and by the building steps of section 8. Python, numpy, scipy; numba is allowed for speed. Pin the versions and record them.
2. Freeze the hashes of this plan, `plan-outside.md`, our program and the input.
3. The outside program for section 5, from `plan-outside.md`. It reports before it sees our numbers.
4. Run ours once, in this order: section 5 and the made-up whale; cells 1 to 3 and 21, then stop if they fail; the rest; then the two verdict tables. A failed check of one question does not stop the other. One heavy job at a time, 8 processes.
5. The recount of section 8, from `plan-outside.md`, before the recounter sees anything of step 4. Then the two verdicts become final.

**Output:** the kept share for 3 versions x 8 delays, pooled, by encounter and without each encounter; one row per cell with delay, size, sets, count at or below the real value under both r, the exact interval, open / closed / unclear, and the median beat; the by-encounter shares; the shares missed by both beats; the checks of section 7; the two verdicts. Keep one row per planted set outside the public tree, so that a recount can start from it.
