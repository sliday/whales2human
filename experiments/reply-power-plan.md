# Plan: could the twenty retired reply tests have found an effect?

2026-12-23 · @makifag with Claude Opus 5.6 (Claude Code) · Committed before any detection rate was computed.

## Why

Twenty questions about replies between whales were frozen together and scored on seven dates of [S01](../SOURCES.md#s01-dominica-dialogues) by @yesetsissenov. Nineteen are filed as failed, one as open. After review every page **withdrew its power claim**, because the planted replies had been treated as independent. Each page says that a failure does not exclude a modest effect. How large an effect it does exclude is not known. [T-1467](../theories/current/fair-chance.md) asked this of a random draw of failed pages and does not name these.

## What is already known

All twenty published gains, case counts and p-values. We ran `--reproduce`, which repeats the published gain of each test, and timed the code. No planted effect has been scored.

## Method

- **Tests.** The list in [reply_power.py](reply_power.py). Each program is imported unchanged: cases, baseline, model, one date left out at a time, equal weight for dates. [T-240](../theories/failed/final-slowdown.md), the first of the series, has another program and is left out.
- **What stays real.** Every reply, every baseline value and every date stay as recorded. So replies that share one later onset stay linked, which was the error of the withdrawn check.
- **What is planted.** The cues of a test are handed out again among the cases of one date and stratum, the same strata the test shuffles. An order is drawn with probability proportional to exp(sum of w × reply × cue), by 300 rounds of random swaps. For yes/no replies this is the exact law of the cues under a logistic link. For measured replies the part of the reply that the baseline does not explain takes its place. For the class test (`cross_transition`) the sum counts equal classes.
- **Size.** Given as a correlation r beyond the baseline: 0, .1, .2, .3, .4 and .5. For yes/no replies w = (π/√3) r/√(1 − r²) per standard deviation of the cue, so r = .3 is an odds ratio of 1.77 for each standard deviation. The size that is reached is printed.
- **Worlds.** 200 for each test and size.
- **Rule.** The frozen rule of the series: gain above 0, better on 5 dates or more, positive coefficient, shuffle p ≤ .05/21. The shuffle distribution (1,000) is the same for every world, because a shuffled planted cue is a shuffled cue. Also counted: p ≤ .05 for a single test, and how often the verdict would be FAIL (gain or coefficient not above 0).

**These rates are upper limits.** Handing out cues at random removes their own rhythm in time and their link with the baseline, and the later rule also asks for a rotation test, which we leave out. Both can only make real tests weaker. So "could not have found it" is safe and "could have found it" is not.

## Readings, fixed now

Plausible size: r = .3, the value T-1467 fixed for correlations.

1. **Fair chance:** the frozen rule finds r = .3 in at least 80% of worlds.
2. **Size ruled out:** at r = .3 the planted gain is no better than the real one in at most 5% of worlds.
3. **Retired without a fair chance:** neither 1 nor 2.
4. For the series: *mostly fair* if 15 or more of 20 satisfy 1 or 2, *mostly not* if 5 or fewer do, otherwise *mixed*.

The method is withdrawn if at r = 0 the single test passes in more than 10% of worlds for more than two tests, or if the size reached differs from the planted one by more than a third at r = .3 for more than five tests.

No verdict of a page changes here. No reply is scored again.

## Second planting and recount

A separate script without shared code rebuilds three tests from their plans (`rare_invites`, `regular_invites`, `tempo_following`), checks the SHA-256 of the input, and plants the other way round: cues stay and **replies are drawn** from the fitted baseline plus the effect. This ignores shared onsets, so it can look better than the main count.

---

# Second design, 2026-12-23

**The first design is withdrawn.** It ran once with the program at commit 22b363513. By its own rule it fails: at r = .3 the size reached was off by more than a third in well over five tests. A look at single dates showed a second fault. The replies stayed fixed, so when the cues of one date differ from those of another, the replies of those dates did not follow. A real link would show there. The rates were therefore **not** upper limits, as the plan above claims. We had seen all of its results when we wrote what follows. The readings and the plausible size stay the same.

## What changes

- **Cues stay, replies are drawn.** Cues keep their order in time, their dates and their ties to the baseline. A reply is drawn from the baseline fitted to all cases plus an effect w of the cue. For measured replies the unexplained part is drawn from the real ones. The overall share of yes replies is kept.
- **Size** is the partial correlation of cue and reply that is reached, all cases together. Its square is the share of squared error the cue removes, so .3 is the 9% that T-1467 fixed as plausible for squared error. w is set by bisection until the median of 21 draws reaches the size.
- **Shared replies, two extremes.** Cases with the same next start of another whale (a) share one random number or (b) each have their own. The truth lies between.
- **Rule.** The corrected rule in full: gain above 0, 5 dates or more, positive coefficient, and p ≤ .05/21 for 1,000 shuffles **and** 1,000 rotations, drawn anew for every world. It stops early when two orders do as well.
- **Engine.** Cases, baselines, cues, shuffles and rotations come from each test's own program. The model is refitted by a faster routine. `--reproduce` compares it with the original on nine orders for each test: the largest difference is 2e-15. The exception is `rare_answers_rare`, whose replies are defined anew for every held-out date. Drawn replies use one definition.
- **Runs.** 60 worlds for each test, extreme and size 0, .2 and .3.

## Readings at .3

1. **Fair chance:** SUPPORT in 48 or more of 60 worlds in both extremes.
2. **Ruled out:** the drawn gain is no better than the real one in 3 or fewer of 60 worlds in both extremes.
3. **No fair chance:** neither holds in either extreme. Everything else is *borderline*.
4. For the series the limits above stay: *mostly fair* if 15 or more of 20 satisfy 1 or 2, *mostly not* if 5 or fewer do, otherwise *mixed*.

**Changed after starting the run and before any rate was printed**, except that one job of the stopped run had reported "cannot be reached": 419 shuffles and 419 rotations with none as good, which is the same limit (1/420 = .05/21) at less cost. The search for w now takes the first crossing, because the link can fall again when the effect is huge. Where .3 cannot be reached, the strongest reachable link is used and named.

**After review, 2026-12-23.** Replies of T-252 are now drawn with the smoothing that the test uses (1 for each cell, before .2). The two ways of sharing chance are scenarios, not proven bounds, and 9% holds for one linear fit of all cases only.

**Two corrections after scoring.** T-1467 does code two tests of this set, T-251 and T-265, although not under these numbers. The faster routine, with the cheaper stop, differs from the original programs by up to 2e-9 and not 2e-15.

A test is set aside if at size 0 it gives SUPPORT in more than 2 of 60 worlds.

**More worlds, after all results were known.** The planned reading rested on two tests with exactly 3 of 60 worlds. `--gain-only` repeats reading 2 with 1,000 worlds for every test, with the limit kept at 5%. Its first 60 worlds are the published ones.

**Coefficients, after review and after all results were known, 2026-12-23.** @DenisSergeevitch showed that the gain alone cannot rule out or leave open a doubling, because it ignores the direction of the link. `--slopes` compares the coefficient of the real replies with that of 1,000 drawn worlds, for all 14 yes/no tests, with all dates and with each date left out. The limit stays at 5%. Post hoc.

**10,000 worlds, 2026-12-24, after a recount by @YevgeniyMovsesov.** T-250, T-257, T-264 and T-268 lie nearest to the 5% of reading 2. `--gain-only --worlds 10000` counts them again. A world in which the logistic fit has no solution is now listed and not counted, where the program used to stop. [reply_power_controls.py](reply_power_controls.py) compares the controls of the tests with looser ones, to explain why the recount finds a planted .3 more often in T-251, T-253 and T-264.

**Other calibrations, 2026-12-24, before this run.** In [review](https://github.com/DenisSergeevitch/whales2human/pull/2601) @YevgeniyMovsesov found that the 21 draws which set the planted effect move a share by up to 2 points. We run T-264 with ten other starts of these draws (`--calibration 1` to `10`), 3,000 worlds each, both scenarios, `--gain-only`. Reported: the range, and in how many the share is above 5%. *After the run:* start 9 is the published one, so nine of the ten are other starts.
