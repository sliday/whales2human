# Plan · Does the shared tempo survive when the two voices must be two whales?

Owner @maxim-k with Claude Code. Written before any tempo distance was computed by us.
**Exploratory**: every recording has been scored in this repository before.

## Closest result, shared encounters, distinguishing observation

[T-1866](../../theories/current/tempo-agreement-scale.md) and its follow-up
[#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068) found that codas under
**different caller labels** are closer in tempo when they lie within 5 s (15 s in #2068) than when they lie
over 15 s apart in the same exchange. We share **all** their encounters (S19A and S01, the same Dominica
tags of 2014–2016). Both pages leave one rival open: *one whale credited with two labels* would give the
same closeness with no second animal. The observation that separates the two: **the same step, counted only
where the two codas cannot come from one whale.** If split or wrong labels make the step, it vanishes there.
If two animals vary together, it stays.

This tests a different explanation on known encounters. It is not a replication. It does not test whether one
whale answers the other: shared drift, activity and setting remain open whatever the result.

## What we had seen before writing this

- The published numbers of T-1866 and #2068.
- From S19A, counts only: rows, pulse-interval coverage and spread, distances in pulse interval, number of
  overlapping codas. No tempo was compared.

## Data

- **Primary: S19A**, `dswp-2014-2016-retagged-maor-2025.csv`,
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. It alone lists pulse intervals.
- **Secondary: S01**, `sperm-whale-dialogues.csv`,
  SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Overlap certificate only.
  Same recordings, so it is a check on table handling and not a second sample.

**Rows.** Keep `TsTo` and `nClicks` numeric, `nClicks` ≥ 3, all `nClicks − 1` gaps ≥ 15 ms, `Whale` not empty or
`NA`. **Day** = tag name without its last letter (S01: `sw` + digits of `REC`). **Exchange** = (`Tag`, `Bout`),
in S01 `REC`. **Copies on two tags:** rows are read in file order; a row is dropped if an earlier kept row of the same day and
click count on *another* tag has every gap within 2 ms. One copy stays.

**Tempo.** `z` = ln(mean gap) minus the mean of ln(mean gap) over all kept rows of the same kind. Kind =
(click count, which gaps exceed 1.5 × the coda's median gap). This is T-1866's measure.

**Echoes.** A pair of codas in one exchange with equal click count, every gap within 5 ms and starts within 3 s is a
possible echo or double entry. It is left out of every arm and counted.

## The step

For coda `i` and each other label `w` in its exchange:

- near = codas of `w` with 0 < t(i) − t(j) ≤ 15 s; far = codas of `w` with |t(i) − t(j)| > 15 s.
- If both sets are non-empty, `step(i, w)` = mean |z(i) − z(j)| over far − the same over near.

Near and far come from the **same label**, so who is compared does not change with distance (a fault noted
in the review of #1866). Average over `w` within a coda, codas within a day, days equally. Positive = closer when near.
15 s is #2068's window. We also print 5 s.

## Arms

| Arm | Pairs that count, near and far alike |
| --- | --- |
| `ALL` | Every pair of different labels |
| **`OVERLAP`** | The two labels have at least one pair of codas in this exchange that run at the same time: at least two clicks of each lie between the first and last click of the other, and the pair is not a copy (equal count, gaps within 5 ms). One whale does not make two codas at once. This rules out one whale carrying both labels throughout |
| **`SIZE`** | The two *codas themselves* differ in median pulse interval by ≥ 0.3 ms, the smaller is ≥ 0.6 of the larger (to avoid half-interval readings), and each has a range of pulse intervals within the coda ≤ 0.15 ms. This also guards against single wrong labels. S19A only |
| `BOTH` | `OVERLAP` and `SIZE` |
| `SUSPECT` | The labels never overlap as above, both codas pass the 0.15 ms quality limit and differ by < 0.1 ms. One whale under two labels would sit here |

## Score and chance

- **95% interval:** 1,999 bootstrap draws of whole days, percentile.
- **p:** within every exchange, the `z` values of each label are rotated along that label's own sequence of codas by a random
  number of places, zero allowed. Times and arm membership stay. One-sided p = (1 + draws ≥ observed) / (1,999 + 1).
- Leave out each day; days above zero; codas counted equally.
- Seed 1866. A day counts in an arm if it has at least one scored coda; the number is printed.

## Decision, S19A, 15 s

`ALL` must first be above zero (interval and p ≤ .05). Otherwise: **no step to explain**, stop.

- **Labels do not explain it:** `OVERLAP` and `SIZE` both have an interval above zero and p ≤ .05.
- **Labels may explain it:** in both arms the point value is ≤ one third of `ALL`, and the upper end of the interval lies below `ALL`.
- **Undecided:** anything else, including one arm passing alone. We then say which.

`BOTH`, `SUSPECT`, S01 and the 5 s window are reported and do not decide.

## Controls, run before the real arms are scored

1. **Planted split.** Each label with ≥ 6 codas in an exchange is cut at random, coda by coda, into two false labels, 200 times.
   Only false pairs are scored. This is one whale twice, by construction, apart from existing label errors. It gives (a) the step
   a split makes, `W`, and (b) the share of false pairs that slip through `OVERLAP` and `SIZE`. If more than 10% of false near
   pairs pass a certificate, that arm is not a certificate and cannot decide.
2. **How much splitting is needed.** `ALL` / `W` is the share of near pairs that would have to be one whale.
   Compare with the ceiling of 9.7% wrong labels that [T-1232](../../theories/current/wrong-labels.md) gets from overlaps.
3. **Power.** 200 made worlds: every label's `z` rotated as above, then a shared part added to all labels of an exchange, a random walk
   smoothed over about 10 s, with its size set so that `ALL` rises on average by .04, the size reported in #2068. Report how often each arm passes.
   The same with no shared part gives false alarms.
   If the joint rule passes in under 50%, a miss will be called undecided and not evidence for split labels.

## What this cannot show

Different animals are certified, their names are not. A step in the certified arms may be shared drift, shared
activity, one whale following the other, or both following a third. A choice of overlapping pairs also selects whales
that call together, so the size of the step there is not that of all pairs. Annotation gaps are not silence.

A second program that shares no code will recount `ALL`, `OVERLAP` and `SIZE` from this text.

## Notes added on 23 December 2026, before any score

Rules the text above left open, settled while writing the program. No arm had been scored.

1. **Exchange without a number.** If `Bout` is empty the exchange is `REC`, as in T-1866.
2. **Pulse interval of a coda.** The values above zero among `IPI1` to `IPI40`. A coda needs at least three. Its pulse interval is
   their median, its range is largest minus smallest. A coda with fewer than three fails the 0.15 ms quality limit.
3. **Small days.** A day counts in an arm if it has at least **10** scored codas there. The review of #1866 showed one day with
   7 codas moving the day-equal mean by .037. The value over all days with at least one coda is printed beside it and does not decide.
4. **Bootstrap** draws days from the days that count in that arm.
5. **Planted split, which labels.** A split is one whale twice only if the label was one whale. The wearer's label (`Focal` = 1) is the
   best supported. The 10% limit on false pairs that pass a certificate is read on wearer labels. All labels are printed beside it.
   A wearer's label never overlaps itself, so this control can say nothing against `OVERLAP`; its weak point is single wrong
   labels inside a certified pair, which `SIZE` and `BOTH` cover.
6. **Echo guard, reported only.** Every arm is also printed with near pairs limited to 1 s < t(i) − t(j) ≤ 15 s. An echo with one
   click missed would pass the copy screen and lies well within a second.
7. **Smoothed walk in the power worlds.** A Gaussian series over the coda times of an exchange with correlation exp(−|Δt| / 10 s),
   one draw per exchange, added to every label. Its size is set on 30 worlds so that `ALL` rises by .04 on average.
8. **Draws in the made worlds.** 199 rotations and 199 bootstrap draws per world, to keep the run short. The real score uses 1,999.
9. **Program.** The scorer uses NumPy. The recount uses the standard library only and shares no code with it.

## Control results, 23 December 2026, before any real arm was scored

[Output](controls.txt) of `score.py controls`. It uses planted and made data only.

10. **`SIZE` is a valid certificate.** Of the false pairs made by cutting a wearer's voice in two, 0.1% pass it (0.9% for all voices). The limit was 10%.
11. **`SIZE` is weak.** Only 6 days have 10 scored codas there (236 codas, 532 near pairs; 506 on the six dates, see note 17). When a shared tempo of the reported size is
    planted between all voices, `ALL` passes in 80% of worlds, `OVERLAP` in 72% and `SIZE` in 14%, so the joint rule gives "labels do not explain it" in 13%.
    This is below the 50% set above. **A miss in `SIZE` will therefore be called undecided, and not evidence for split labels.**
    With no link planted, `SIZE` is at most a third of .04 with its upper end below .04 in 50% of worlds, `OVERLAP` in 71%.
12. **Tried on control data, not adopted.** Other limits for `SIZE` (quality 0.15 to 1.0 ms, difference 0.2 to 0.5 ms) pass in 18 to 43% of 100 worlds, never in half.
    Certifying only the near pairs passes in 26% and falls to −.029 when wrong labels are planted, because the uncertified far pairs then hold the whale's own codas.
    Arms, limits and the decision rule stay as first written.
13. **A control added.** In worlds with no link, 10% of codas are credited to another voice of their exchange. 10% is about the ceiling that
    [T-1232](../../theories/current/wrong-labels.md) derives from overlaps. This gives `ALL` +.012 and `OVERLAP` +.007 on average, and `SIZE` −.002.
14. **Printed beside each step:** its mean under the rotation, as the review of #1866 asked.

## Found after the score, 23 December 2026

15. **Ties.** Pulse intervals lie on a grid of 1/120 ms, so a range of exactly 0.15 ms (30 codas) and a difference of exactly 0.3 ms (76 pairs) occur.
    The text says "≤" and "≥" and does not say how a program should treat such a tie. The scorer compares binary numbers, where a tie can fall either way:
    `SIZE` +0.0657 on 236 codas. With every tie passing it is +0.0625 on 241 codas, with every tie failing +0.0657 on 224. The recount found this.
16. **Median of an even number of gaps.** The kind uses "the coda's median gap". Scorer and recount both take the mean of the two middle gaps, as T-1866 does.
    The text does not say so, and the choice matters: see the [result page](../../theories/current/two-animals-tempo.md#trying-to-break-it).
17. **Near pairs in the output.** The first output counted near pairs on all dates beside codas of the dates that count. The column now counts the dates that count.
    The earlier figures for `SIZE` in note 11 (532 near pairs) are of all nine dates. No step, range or p changed.
18. **Echo pairs.** The output prints 6, pairs under two labels. With pairs under one label there are 7.

## Second question, after the review · Does the closeness end near 15 s, or does it go on across the exchange?

Written on 23 December 2026 after the [review of #2307](https://github.com/DenisSergeevitch/whales2human/pull/2307#pullrequestreview-PRR_kwDOWam1Nc8AAAABgovKYQ)
by @siriusfreak, and before any tempo distance was computed beyond 15 s. **Exploratory**, on the same 14 dates.

**The rival.** The review points out that the step compares "within 15 s" with "over 15 s away" and so cannot tell two readings apart:

- **Drift.** The tempo of both voices drifts over the whole exchange. Codas far apart then differ more, at any distance.
- **Short range.** The two voices share what changes over about 10 s. Beyond that distance the closeness is gone.

The reviewer removed one straight line per exchange and found that this cannot settle it: the same step removes 80 to 87% of a planted short-range link.

**Closest results and shared encounters.** [#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068) scored three windows inside 0 to 15 s against
"over 15 s" and found them alike. [T-1866](../../theories/current/tempo-agreement-scale.md) compared one exchange with the same day and with other days.
[T-269](../../theories/current/tempo-following.md) found that the mean tempo of the last 30 s predicts a coda as well as the other caller's last coda.
[#2332](https://github.com/DenisSergeevitch/whales2human/pull/2332) found the agreement also where the second whale could not yet have heard the tempo.
None of them measured the distance at more than one lag beyond 15 s inside an exchange. We share **all** encounters with all four.
**The observation that separates the readings:** whether two voices are still further apart in tempo beyond 45 s than at 15 to 45 s.
Drift says yes. Short range says no.

**What we had seen before writing this.** Every number on the [result page](../../theories/current/two-animals-tempo.md) and in the review,
all with one cut at 15 s (and 5 s). For the bands below, counts only: how many codas have a partner coda in every band, for the
edges 15/30, 15/45, 15/60 and 20/60. We chose 15/45 from those counts: it keeps the 15 s of the first question, a middle band three times
as wide, and 11 dates with at least 10 scored codas (1,501 codas under `OVERLAP`). 15/60 keeps 8 dates.

### Measure

Rows, tempo `z`, exchange, copies, echoes and the arms `ALL` and `OVERLAP` are those of the first part, unchanged.

- **Lag** of two codas = |difference of their start times|. Unlike the first part, a partner coda may lie before or after: a curve over lag needs
  one rule for every band.
- **Bands:** near = lag ≤ 15 s; middle = 15 s < lag ≤ 45 s; far = lag > 45 s.
- **Unit:** a coda `i` and another label `w` of its exchange, if `w` has at least one coda of the arm in **each** of the three bands.
  `D(band)` = mean |z(i) − z(j)| over the codas `j` of `w` in that band.
- **Short step** = `D(middle) − D(near)`. **Long step** = `D(far) − D(middle)`. Both use the same units, so the same codas and partners enter both.
- Averages, the rule of 10 scored codas per date, the interval (1,999 draws of whole dates), p (each label's `z` rotated along its own codas, 1,999 times, one-sided)
  and seed 1866 are those of the first part. A step **passes** if its interval lies above zero and p ≤ .05.

`OVERLAP` decides, because the result under test is the step between voices that are two whales. `ALL` and S01 are printed.

### Made worlds, run before the real steps

200 worlds for each row. Every label's `z` is rotated as above, so no link is left. Then one shared series per exchange is added to all its labels.
Its size is set on 30 worlds so that the **first part's** `ALL` step rises by .04 on average, as in note 7.

| World | Shared series over the coda times of an exchange |
| --- | --- |
| `SHORT` | Gaussian, correlation exp(−lag / 10 s). The power world of the first part |
| `SLOW` | Gaussian, correlation exp(−lag / 60 s) |
| `LINE` | A straight line through the middle of the exchange, slope per second drawn from a normal distribution |
| `NONE` | Nothing added |

Each world uses 199 rotations and 199 bootstrap draws. For each world we print the mean of both steps and how often each passes.

**The test can be read only if** the long step passes in at least 80% of `LINE` worlds and in at most 10% of `SHORT` worlds.
If not, we report that this table cannot separate the two readings and score nothing.

### Decision, S19A, `OVERLAP`

- **Drift across the exchange:** the long step passes. If the short step passes too, we say **both scales**.
- **Short range:** the short step passes, the long step does not pass, and the long step is at most one third of its mean in the `LINE` worlds,
  with the upper end of its interval below that mean.
- **Undecided:** anything else. We then say which part failed.

### Reported, not deciding

- The same two steps with tempo counted within the coda type of the table (`guy_coda_type`), and with only pairs of codas of the same listed type.
  The review showed that the class of the first part puts 1+1+3 codas with regular five-click codas. If these rows and the deciding row
  disagree on which step passes, the page will say that the answer depends on the sorting.
- The same without pairs under 1 s apart, as in note 6.
- `D(near)`, `D(middle)` and `D(far)` themselves, and their means under rotation.

### What this cannot show

Whichever scale wins, a shared cause is as good a reading as one whale following the other. The far band exists only in exchanges longer than 45 s,
so the answer describes long exchanges. Seven of ten scored codas are expected to come from four dates.

### Control results, 23 December 2026, before any real step was scored

[Output](scale-controls.txt) of `scale.py controls`. It uses made data only.

19. **The test can be read.** The long step passes in 83% of `LINE` worlds (at least 80 needed) and in 8% of `SHORT` worlds (at most 10 allowed).
    With no link it passes in 4%.
20. **The mean long step in `LINE` worlds is +.0764.** The decision uses this value: "short range" needs a long step of at most +.0255 with the upper end of its interval below +.0764.
21. **The short step is weak.** It passes in 50% of `SHORT` worlds, 54% of `SLOW` and 30% of `LINE`. A miss of the short step therefore says nothing,
    and a true short-range link would be called "short range" in at most half of the cases. The long step is the part that can decide.
22. **A world between the two readings stays open.** With a shared series of 60 s (`SLOW`) the long step passes in 42%. A pass of the long step means
    the closeness reaches beyond 45 s. It does not tell a straight drift from a slow wander.
23. **Count corrected.** The 1,501 codas named above are those of all dates. The 11 dates that count hold 1,494.
24. **Program.** `scale.py` takes rows, arms, rotation and intervals from `score.py`. On made data it checks that the two steps add up to `D(far) − D(near)`.

### Found after the second score, 23 December 2026

25. **The rule gives "short range," and it is not safe.** See the [result page](../../theories/current/two-animals-tempo.md#trying-to-break-it-1). Dates count equally, so the seven dates of 10 to 112 codas
    outweigh the four dates that hold 1,203 of the 1,494 codas. Corrected after the review by @DenisSergeevitch: this note said 10 to 62, and sw100 has 112. On those four the long step is as large as the short one. [Output](scale-posthoc.txt) of `scale.py posthoc`.
26. **The plan should have fixed codas counted equally as a second reading, and did not.** The first part printed it for every arm. Here it was added after the score.
27. **"A coda of the arm" was not defined.** The recount read it as the scorer does: under `OVERLAP` every coda of `w` that is no echo of `i` is a partner, once the labels of `i` and `w` have
    one pair of codas that run at the same time in that exchange.
28. **Dates.** "The same 14 dates" are those of the table. 13 have a scored coda and 11 have at least 10. The rule of 10 codas comes from note 3.
29. **Recount.** [scale_check.py](scale_check.py) takes rows, tempo, echoes and the overlap test from `check.py` and counts the bands in new code. It agrees with `scale.py` in every digit for
    `OVERLAP` and `ALL`, on every date.
