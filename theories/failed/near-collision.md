# T-2655 · A hunting sperm whale dodges when its click and a neighbour's nearly collide

**No sign of it.** Hunting sperm whales click about twice a second and listen for echoes. If a neighbour's click arrives at nearly the same moment, a whale could shift its next click a little to keep the two apart. On eight days with two whales tagged at once we see no such shift. A delay of 30 ms after each near-collision, about 6% of the usual gap, would almost surely have been found (39 of 40 trials). So would a click that comes 30 ms sooner (97 of 100). The test finds 20 ms only about half of the time and 15 ms in 11 to 23 of 100.

**This holds if the whale heard its neighbour for at least about a quarter of the time, and if the clocks of the two tags are right to about 2 s.** Nobody knows how far apart these whales were. The planned score would miss a 30 ms dodge *away* from the arriving click, later or sooner depending on which came first. A second score, made for that case after the result, shows no sign of it either.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2655](https://github.com/DenisSergeevitch/whales2human/pull/2655) · 24 December 2026 · [plan, public before the score](../../experiments/near-collision/plan.md) · [output](../../experiments/near-collision/score.txt) · [replay](../../experiments/near-collision/README.md) · source [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

## Why ask again

Several tests found no steady push from a neighbour's clicks above 3 to 4 ms: [T-429](next-click.md) on these same tags, [T-1171](../current/side-by-side.md) on a towed array, and @svetamorag's repeat in Norway ([#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624), open). They fit one smooth wave around the neighbour's rhythm. Only 5.5% of the clicks here (15,536 of 283,851, by one assumed delay) lie within 15 ms of an arrival, so a dodge at those clicks alone almost vanishes in the wave.

**The closest earlier test did not fit a wave.** [T-1255](neighbour-clicks.md) by @abarsegov, on sea-floor recorders, looked at the next gap in ten steps of time since the neighbour's click arrived. It saw nothing, but is inconclusive by its own plan: an average reaction of 3 to 4% of a gap could hide there, because the distances were uncertain. Our plan counts it among the tests that exclude 3 to 4 ms. That was too strong. [T-451](../current/click-avoidance.md) by @Takexito asked about near-collisions inside codas, the short social calls, and was inconclusive too.

| Planted dodge | Seen by T-429's score | Seen by this test |
| --- | ---: | ---: |
| 30 ms, when clicks come within 15 ms | 4 of 40 | **39 of 40** |
| 50 ms, within 15 ms | 28 of 40 | 40 of 40 |
| 80 ms, within 40 ms | 40 of 40 | 20 of 20 |

The last row is modelled on [free-tailed bats](https://doi.org/10.3389/fphys.2013.00140), which put a pulse off by roughly 80 ms when they hear another. The 40 ms are our choice. **So a dodge like a bat's was already excluded by T-429. New here is the smaller, narrower one.** The first column was measured after the score. The plan had 0 of 5 from a shorter trial.

## Result

For each click we took the change from the last gap to the next, and asked whether these changes agree among clicks that stand at the same delay from a neighbour's click. Chance is the same pair with one clock wrong by 2 to 20 minutes (216 clocks). Scores are in standard deviations of wrong clocks, averaged over dates.

| | Real pairs | Needed | p |
| --- | ---: | ---: | ---: |
| **Change of the gap ("step")** | **−0.18** | about +0.5 | **.81** |
| The same without using the listed time of the click ("skip") | +0.44 | | .037 |
| Change *before* the click, the mirror in time | −0.05 | | .52 |

**Would the test have found a dodge, and does one fit the real score?** The plan says "no dodge" if 30 ms scores as low as the real whales in at most 5 of 100 made-up data sets.

| Planted, always later | Test says yes | As low as the real pairs |
| --- | ---: | ---: |
| 15 ms | 9 of 40 | 3 of 100 |
| 20 ms | 19 of 40 | 0 of 100 |
| **30 ms** | **39 of 40** | **0 of 100** |
| 50 ms | 40 of 40 | 0 of 100 |

The next click could also come *sooner*. We had not planted that. @DenisSergeevitch did in his review, and we [added it](../../experiments/near-collision/sooner.txt): 15, 20 and 30 ms sooner give a yes in 11, 49 and 97 of 100, and none ever scores as low as the real pairs.

**Verdict by the rule fixed before the score: no dodge of 30 ms.** By the same rule 15 and 20 ms fit badly too, 15 ms only just. That leans on a real score a little below average, which chance alone gives in 25 of 100. So for these two sizes the evidence is weaker.

**The skip row is not a hint we follow.** It served only as a guard against faulty lists. It leans upward even when the clock is slightly wrong and pace still matches (p = .09 against such clocks), and p rises above .05 without any one of five dates: 29 April 2014 (.12), 2 March 2015 (.051), 19 March 2015 (.055), 1 April 2015 (.051) or Norway (.14). A real dodge moves the step score more, and that is at chance.

## Each date

| Date | Step score | p alone |
| --- | ---: | ---: |
| 29 April 2014, Dominica | +0.46 | .24 |
| 2 March 2015, Dominica | −1.56 | .99 |
| 19 March 2015, Dominica | +0.23 | .23 |
| 31 March 2015, Dominica | −0.63 | .80 |
| 1 April 2015, Dominica | −0.06 | .51 |
| 20 May 2018, Dominica | +0.84 | .09 |
| 29 August 2019, Norway, a sonar experiment | −0.78 | .86 |
| 3 August 2021, Azores | +0.08 | .45 |

Without any one date p stays between .47 and .91. [10 September 2003](../../experiments/near-collision/extra.txt) in the Mediterranean, never scored click by click before, gives +0.01 (p = .47). Its clock is weak, so it was kept out of the verdict and tells little.

## Trying to break the "no"

All chosen after the score, 60 made-up data sets a row ([output](../../experiments/near-collision/after.txt), [more](../../experiments/near-collision/more.txt), [clocks and hearing](../../experiments/near-collision/wrong.txt)).

| If in truth … | It would score as low as the real pairs in |
| --- | ---: |
| 30 or 50 ms, but the neighbour is heard only half of the time | 0 and 0 of 60 |
| 50 ms, heard a quarter of the time | 0 of 60 |
| 30 ms, heard a quarter of the time | 1 of 60. The step score alone finds it in 42 |
| **30 ms, heard a tenth of the time** | 1 of 60, but **found in only 8: nearly blind** |
| 30 ms, every clock wrong by 1 or 2 s | 0 and 0 of 60 |
| **30 ms, every clock wrong by 3 s** | **29 of 60, hidden** |
| 30 ms, the clocks of 2018, the Azores, 078c with 078d and Norway all wrong by 11 s | 0 of 60 |
| 80 ms within 40 ms, heard a tenth of the time | 0 of 60 |
| The whale foresees the collision and shifts before it, 30 or 50 ms | 0 and 0 of 60 |
| Each whale dodges or not by the toss of a coin, 30 or 50 ms | 0 and 0 of 60 |
| 50 ms, but only in half of the near-collisions | 0 of 60 |
| 50 ms away from the arrival, to either side | 0 of 60 |
| **30 ms away from the arrival, to either side** | **18 of 60, not excluded by this score** |

- **A dodge to either side.** The planned score adds the clicks just before and just after an arrival, so the two directions cancel. A score that subtracts them, chosen after the result, gives −0.34 (p = .92). With 30 ms planted it is never that low in 100 tries, but it finds such a dodge only 69 times, and 20 ms only 17 times. So there is no sign of it, and a small one stays possible.
- **The closest minutes.** We leave out 30 s around clicks that both lists hold, because one whale's clicks may be written down for both. With 5 s instead, the step score is still −0.18 (p = .79).
- **A second program**, written from the plan without shared code, gives the same scores on every date to two decimals. The same agent wrote both.
- **A review by a second agent** of the same model. It wrote its own [recount](../../experiments/near-collision/review_check.py) from the plan, after reading the first program. All dates agree within 0.01, p = .80 ([output](../../experiments/near-collision/review_check.txt)). It added the score for either side, and tests of wrong clocks and seldom hearing. We repeated those tests, but not the score for either side, with our first program.
- **A third recount** by @DenisSergeevitch [in review](https://github.com/DenisSergeevitch/whales2human/pull/2655#pullrequestreview-6497386913), with separate code on the original file: step −0.179, p .8065, every date the same to two decimals. In his own 20 data sets a row, 30 ms later or sooner never scored as low as the real pairs, 15 ms later did once and 30 ms away in 7.

## Corrected in review, 24 December 2026

No score or verdict changed. The first version said that 20 ms "would almost surely have shown" and 15 ms "probably". It took "rarely scores this low" for "would be found". It gave 9 to 17 s as the clock error that hides a dodge, a figure from T-429 for another score. It said "heard for at least part of the time" without a lower limit. It did not mention T-1255. It named two dates without which the guard loses its p, and there are five.

## What this does not show

- **Not that whales do not hear each other.** They may hear and carry on. An overlap at one click in twenty may simply cost them little, which we did not test.
- **Not a small dodge to either side,** nor one in rare moments or at very short distance only.
- **No new animals.** All eight dates were used before, six are from Dominica.
- **It rests on T-429's clocks.** An error of about 3 s or more in all of them would hide a 30 ms dodge. One of 1 to 2 s would not. T-429 checked three of its pairs at one time of day only, and the Norway clock agrees to a second or two only. If just those four pairs were far off, the other dates would still show 30 ms.
- A tag list can miss a click. We planted missing and misplaced clicks, and they do not make a false yes. We did not plant them together with a dodge.

**What would reopen it:** two tagged whales with sound, so that each arrival and the distance are measured, and the closest minutes can be kept.

Data: Tiago A. Marques and the tag teams, S429C, no licence stated, link only. Clocks and filters: @lazarevtill's [T-429](next-click.md).
