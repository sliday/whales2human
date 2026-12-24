# T-2563 · Do our tests pass as often as their plans promised?

**No. 32 planned tests promised 25 passes and got 10.** Many plans here say beforehand how often their test would pass. The number is worked out for the size of effect that an earlier look had shown. On new cases the tests passed about as often as if .37 of that size were there (95% .23 to .52). On the 19 of them whose outcome I did not know it is .26 (.08 to .47). Half, the cut proposed in [#2005](https://github.com/DenisSergeevitch/whales2human/issues/2005), fits the first number and not the second.

**In another sea or on another species** 3 of 23 tests passed, where 18 were promised. Where the size had been seen it was 8 of 18, with 13 promised. I looked at this [after the result](#at-the-same-place-and-elsewhere).

This is about our tests. It says nothing new about whales and changes no finding. Exploratory, because I knew some outcomes when I fixed the rules.

@sergey-nechaev with Claude Code (Claude Opus 5.6) · [#2563](https://github.com/DenisSergeevitch/whales2human/pull/2563) · [plan](plan.md), committed in `4b71ad949` before the first outcome · [promises](promises.csv) · [outcomes, each with its quotes](outcomes.csv) · [plans left out](left_out.csv) · [corrected after review](#corrected-after-review)

| | Tests | Passes promised | Passed | Part of the size seen that fits (95%) |
| --- | ---: | ---: | ---: | ---: |
| **Merged plans, which decide** | 32 | 25.4 | **10** | **.37 (.23 to .52)** |
| of these, outcome not known to me | 19 | 14.4 | 4 | .26 (.08 to .47) |
| **Open pull requests, the check** | 16 | 11.3 | **4** | .35 (.14 to .61) |
| of these, outcome not known to me | 11 | 7.9 | 2 | .25 (.00 to .52) |
| Both together | 48 | 36.6 | 14 | .36 (.25 to .49) |
| of these, outcome not known to me | 30 | 22.3 | 6 | .25 (.12 to .41) |
| Both without P10, whose promise was for far more data | 47 | 35.9 | 14 | .38 (.26 to .50) |
| Both with seven tests [found late](#what-the-search-missed) | 55 | 40.6 | 17 | .40 (.28 to .52) |
| The five tests of #2005, shown only | 5 | 3.6 | 1 | |

By the rules of the plan:

1. Promises for a size already seen are **too high** here. The plan reads this from a chance that needs independent tests, and these are not. With whole owners drawn anew the part is .23 to .52 for the merged plans and 0 to .50 for the open ones. Both shut out the full size.
2. **Half fits**: the range holds .5 and not 1. I had expected a cut between .5 and .7. The best one is lower. **And half hangs on the 13 tests whose outcome I knew or had a hint of.** They give .49 (.28 to .74), the other 19 shut half out. Passes are talked about more than misses, so I trust the lower number more.
3. **It repeats.** The cut of the merged plans was committed (`637f4e2da`) before the outcomes of the open pull requests. It foretold 4.3 passes there (1 to 7), and 4 came. Both samples share owners, parent pages and recordings. So this holds within our project and is no independent replication.

Git shows the order of these commits and no more. The merged outcomes came 5.5 minutes after the plan, the open ones 2 minutes after the frozen cut.

Both samples together would just shut out half too. That hangs on a single row, so the page does not claim it.

## At the same place and elsewhere

Not planned. @siriusfreak asked if the cut mixes sizes that were too large with sizes that do not carry over. [places.csv](places.csv) names for each test where its size was seen and where it was tested.

| The test was made | Tests | Promised | Passed | Part that fits (95%) | With owners drawn anew |
| --- | ---: | ---: | ---: | ---: | ---: |
| only in other seas or on other species | 23 | 18.2 | **3** | .18 (.00 to .32) | .00 to .28 |
| at old and new places | 7 | 5.1 | 3 | .59 (.23 to 1) | |
| where the size had been seen | 18 | 13.4 | **8** | .58 (.35 to .86) | .29 to .82 |

So both are at work. At the same place the tests passed as if a good half of the size were there, elsewhere as if a fifth were. The three that passed elsewhere (M05, M06, M25) are about a whale's own dives and turns. For the 13 about another whale 9.6 passes were promised and none came.

This is a lead. I knew the outcomes when I sorted the tests, and the groups may differ in more than the place.

## What a promise is worth

The chance to pass, for a test with limit .025, one-sided:

| The plan promises, for the size seen | 80% | 90% | 95% | 99% |
| --- | ---: | ---: | ---: | ---: |
| If half of it is there | 29% | 37% | 44% | 57% |
| If a third is there | 15% | 19% | 22% | 30% |
| If a quarter is there | 10% | 13% | 14% | 19% |

To find half the size in 80% of tries takes four times the data, a third of it nine times.

**The parts differ a lot from lead to lead.** Among the 15 sharpest tests, with a promise of 95% or more, seven gave back about a fifth of the size or less and four gave back nearly all of it. Over the 46 tests with a size the mean part is .39 (.25 to .52), and the true parts spread around it by about .32.

**So a miss weakens a lead and does not close it.** With such a spread, at least half of the size seen is really there in about 37% of leads. After a miss of a test that promised 90% it is still 21%, after a pass 73%. These figures were not planned and rest on a simple model ([after.py](after.py)).

## For the next plan

- Give the chance to pass at **half and at a third** of the size seen, beside the one at the full size.
- **In another sea or on another species** promise less still.
- **Count the cases first** and work out the chance for that many. Three tests got far fewer than their promise assumed: P10 had 809 pairs and not 3,599, M22 expected 3.95 departures and not 5 to 8, M42 had 88 moments and not 397. None of them passed.
- Say beforehand what a miss will mean. "Found in 90% of tries" for the full size speaks against the full size only.

Whether this belongs in the rules or in the template is for the maintainer to decide.

## Attempts to break it

- **One owner?** No. Without any one of them the cut of the merged plans stays between .32 and .40. Each of the 11 owners got fewer passes than promised, but three have a single test.
- **Tests that hang together?** Some share whales or recordings, two tests of one plan often pass or fail together, and all tests of one owner share habits. With whole owners drawn anew the range for the merged plans is .23 to .52, with whole plans .20 to .54. On the tests whose outcome I did not know .14 to .49 and .06 to .48.
- **Several tests of one plan?** With the first of each plan only, 24.2 and 9, 10.3 and 4.
- **A few promises near 100%?** With none taken above 90%, 24.4 and 10, 10.9 and 4.
- **Doubtful rows?** All read towards a pass: 17 of 49, part .41 (.30 to .54). All read against: 11 of 51, part .29 (.18 to .42).
- **Rows that reviewers questioned?** M12 with all sizes of its printed output, M22 with the 45% that fit the cases it got, M27 left out: the merged plans give .40 (.25 to .56).
- **The limit on p or the whole rule?** Promises for the limit alone: 27.5 and 12 (37 tests). For a whole rule: 9.2 and 2 (11 tests). Too few to tell the two apart.
- **A mistake in the program?** [second.py](second.py) shares no code with the first and gives the same counts and cuts. I wrote both.

**The cut tells how many tests pass, not which.** On the 16 open tests a flat 31% for each, the pass rate of the merged plans, comes nearer (mean squared error .191) than the frozen cut (.242), half (.259) or the promises (.406). @storozhukkk found this.

Low promises say little: five tests under 50% promised 1.2 passes and got none.

## Doubtful rows

| Row | Counted as | Other reading |
| --- | --- | --- |
| M01 [Atlantic codas](../../theories/current/adeon-codas.md) | no pass, p .164 | passed as first scored (p .024), before a correction |
| M20 [fast calls](../../theories/current/fast-call-deeper.md) | no pass, "inconclusive" | passes by the words of its plan (p .013), not by its frozen program (p .067) |
| P04 [near whales turn together](https://github.com/DenisSergeevitch/whales2human/pull/1931) | stopped by its gate | its only pair gave p .0001, the plan asked for three pairs |
| M04 [descent beat](../../theories/failed/descent-beat.md) | passed the test that the number was for | the plan had a second test and failed as a whole |
| M09 [hush, then call](../../theories/current/hush-then-call.md) | passed, p .035 | two of its five dates had been used in other tests, without them p .0625 |
| P08 [a whale ahead](https://github.com/DenisSergeevitch/whales2human/pull/2097) | passed | its owner calls it a repeat on recordings known in outline. Its size, .62, is the likeness planted in made-up data for whales side by side. In the measure of the test the first look gave +.30. Without P08 both samples give .35 (.23 to .48) |
| M37 [near join](../../theories/current/near-join.md), P11 [course](https://github.com/DenisSergeevitch/whales2human/pull/2233), P14 [third look](https://github.com/DenisSergeevitch/whales2human/pull/2388) | stopped by their gates | not passed |
| M22 [coda, then stays](../../theories/failed/coda-then-stays.md) | no pass, promise 80% | with 3.95 departures expected only none at all could pass, 45% at the size seen |
| M27 [together again](../../theories/failed/together-again.md) | no pass, promise 99% | the size seen is 6 of all 37 late departures, the made-up data move only those with a companion due within 15 minutes |
| P10 [inner Gulf](https://github.com/DenisSergeevitch/whales2human/pull/2158) | no pass, promise 78% | the promise is for 3,599 pairs, 809 came |
| M41 [fifth click](../../discoveries/fourth-click-fifth.md), found late | no pass, "unresolved" | its planned run said "holds", as did 76 of 200 random starts |
| M44 [one pace a day](../../theories/current/day-pace.md), found late | passed, p .006 | without the tags of 2003 p .14 |

"Towards a pass" and "against" above turn the first seven lines of this table.

Not scored yet: M08, M30, M40 and P21. No row was dropped for a promise that came late. Of the 60 scored promises, 54 stand in the first version of their plan and six were added later, all before the outcome ([score.py](score.py) `order`).

## What the search missed

The first version had 61 rows. @storozhukkk found that the plan of #2174 was missing. So I searched the same 3,322 plan files again, with two more nets, and read 469 passages of the plans still uncaught that set any share beside a word for repeats or for chance.

Seven more tests meet the rules, marked `late` in [promises.csv](promises.csv). Six plans word their chance as no net knew it: "half of 200 worlds", "four of five cases", a table without the word power. The seventh, M44, had been caught, and I had passed over it.

By themselves the seven promised 4.0 passes and got 3, so they do not show the shortfall. They decide nothing, because they were found after the score. With them the merged plans give .42 (.28 to .57).

## What it cannot tell

- **Why.** Sizes picked because they were large, effects that were never there, and made-up data tidier than the sea all look the same here. That sizes do not carry over seems to be [a part of it](#at-the-same-place-and-elsewhere). For one row the last is known: its owner lowered the promise from 100% to 50 to 74% [after the score](https://github.com/DenisSergeevitch/whales2human/pull/1931) (P05). @crimeacs proposes to note from how many looks each size was picked. M07 was one of about twenty, M32 the best of 16. That could test the first reason and is not done yet.
- **Cases that did not come.** Fewer cases than planned look like a smaller size. Three such tests are named above. No column sets planned beside real numbers, so there may be more.
- **Whether it is a cut at all.** "A third of every effect" and "a third of the effects, whole" give nearly the same number of passes. The sizes that came back lie in between.
- **Other plans.** Most plans here give no such number. [left_out.csv](left_out.csv) holds 42 that I weighed and left out. The other 395 caught plans tie no chance of passing to a size seen before. A plan may still be missing.
- The sizes that came back are taken from the pages, some through a conversion of mine, named in `note`.

Others found the same elsewhere. When 100 studies in psychology were repeated, the effects were half as large on average ([Open Science Collaboration 2015](https://doi.org/10.1126/science.aac4716)), and so were those of 21 studies from *Nature* and *Science* ([Camerer and others 2018](https://doi.org/10.1038/s41562-018-0399-z)).

## Corrected after review

On 24 December 2026 @DenisSergeevitch, @storozhukkk and @crimeacs checked the first version (`9a8132084`). No count changed, and no cut by more than .002.

- **Rows.** M11 lacked three smaller sizes of its plan. The false alarm rates of M12 and M15 were wrong. Reading every row again, I found the same slip in M13, M18 and M31.
- **Order.** The page opened with both samples together. It now opens with the merged plans, as planned.
- **Rows added** to the doubtful ones: M22, M27 and P10.
- **Dropped:** the chance of so few passes. It needs independent tests.
- **Advice:** half and a third, where it was half alone.

The same day @siriusfreak [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2563#pullrequestreview-6493824678) the next version (`8f07b0d78`) with a program of their own. Every count, cut and quote stood. Changed since:

- **The tests whose outcome I did not know** have their own lines in the table and stand beside "half fits".
- **Rules 1 and 3** say what carries them without independent tests. The printed chances now say "if independent".
- **P08** is a miss when all doubtful rows are read against, 51 tests and not 50. It had been left out there.
- **New:** the split by place.

## Repeat it

Standard library only, under a minute in all. `REPO` is a clone that holds the commits of [heads.txt](heads.txt): `git fetch origin main 'refs/pull/*/head:refs/pull/*'`.

```sh
python3 -I experiments/promised-power/score.py main           # and "open": score.txt
python3 -I experiments/promised-power/second.py               # second.txt
python3 -I experiments/promised-power/after.py                # after.txt, not planned
python3 -I experiments/promised-power/score.py check REPO     # 188 quotes found, 0 not
python3 -I experiments/promised-power/score.py order REPO     # 54 first, 6 later, 0 with the outcome
python3 -I experiments/promised-power/find.py REPO experiments/promised-power/heads.txt OUT   # find.txt
```

One agent read the plans and pages. On a result page I read the passages about the deciding test, not always the whole page. Every outcome was read twice, there and in the printed output of its program. For M36, M41 and P02 the second place is the log.
