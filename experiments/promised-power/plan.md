# Plan: do our tests pass as often as their plans promised?

Written on 24 December 2026, before the outcomes were collected. @sergey-nechaev with Claude Code (Claude Opus 5.6). Answers [issue #2005](https://github.com/DenisSergeevitch/whales2human/issues/2005) and follows our [T-970](../listener-power.md).

**Why.** Many plans here say beforehand how often their test would pass: "found in 87% of draws". The number is nearly always worked out for the size of effect that an earlier look had shown. In #2005 @ponikarovskii put five of their own plans side by side. They had promised 3.4 passes and got one. Their advice is to use half of the size seen, and they add: "Whether half is the right cut is open. A list of planned power and outcome for all merged plans would show it." This is that list.

**What hangs on it.** What a miss means. If the promises are right, a miss after "found in 90% of tries" speaks against the lead. If the true size is usually half of the one seen, the same test finds it in about 37% of tries (limit .025, one-sided), and the miss says little.

No whale data are read and nothing new is claimed about whales. The unit is one planned test.

## Closest work

- [T-970](../listener-power.md), ours: what failed listener tests could have found, from the counts on their pages. Its review showed that our first extraction had missed half of what it looked for. So here the search is a program, and every row carries a quote that a program finds again.
- [T-1467](../../theories/current/fair-chance.md) by @yesetsissenov: did set-aside theories get a fair chance? [T-1359](../plan-only/README.md) by @sgordeychuk: do plans fix our numbers? Neither sets a promise beside its outcome.
- Outside this repository the size of an effect fell to about half when others repeated the study, both in 100 studies in psychology ([Open Science Collaboration 2015](https://doi.org/10.1126/science.aac4716)) and in 21 from *Nature* and *Science* ([Camerer and others 2018](https://doi.org/10.1038/s41562-018-0399-z)).

## Which plans were searched

[heads.txt](heads.txt) freezes the frame: `main` at `123614100` and the heads of the 532 pull requests open on 24 December 2026, 06:20 UTC. [find.py](find.py) reads every plan file in it with five nets, which are described at its top. Of 2,328 plan files on `main` it catches 338, of 994 in open pull requests 203, together 476 different files. I read every passage caught, and more of the plan where a size seen before could be meant. A plan that gives its number in words that none of the nets knows is missed. Pull requests closed without a merge are not in the frame. There are 21, against 2,000 merged.

**A test counts if all four hold:**

1. The plan gives the chance that the test passes, and gave it before the score. The history of the file decides. If the number first appears in the same commit as the outcome, or later, the row is dropped and named.
2. The number is for the size of an effect that had been seen: on development data, in an earlier test here or in a publication. A table of sizes will do if the plan also names the size seen in the same unit.
3. The test is on new cases. If the cases that gave the size, or some of them, are scored again, it does not count.
4. A pass means that the effect is there. Tests that pass when nothing is found are left out.

Each planned test with a verdict of its own is a row. If one number is for a test alone and another for it together with a second one, I take the first. [promises.csv](promises.csv) holds the 61 rows. [left_out.csv](left_out.csv) holds 37 plans that tie a number to a size and fail one of the four, with the reason.

## Reading the promise

`python3 -I score.py table` prints the result of these rules for every row.

- **Size seen.** If the plan names several, the middle one. For two or for a range, halfway.
- **Sizes** are differences from no effect. For ratios and odds I take logarithms first.
- **Several scenarios or amounts of data** for one size: halfway between the lowest and the highest that the plan's own rule admits.
- **Stated:** the plan gives the number for the size seen or for one within a tenth of it. The nearest counts.
- **Read:** the size seen lies between two sizes of the plan. A straight line between them on the probit scale.
- **At least:** the size seen is larger than any in the plan. I take the number for the largest. That is too low, so it speaks against the claim that promises are too high.
- "Always" and 100% count as .995, 0% as .005.
- **False alarms** (`none`): the share that passes with nothing planted. If the plan does not say, its limit, one-sided.

`covers` says what the number is for: the limit on p alone, or the whole rule.

## Outcome

- **Passed** if what the number covers was met, as reported at the frozen commit, corrections included. Everything else that was scored is no pass, also "inconclusive".
- Not scored yet, or stopped by a gate that was fixed beforehand ("too few to tell"): listed, not counted.
- **The size that came back:** the same quantity in the new cases, if the page gives it.

Outcomes go into `outcomes.csv` with a quote for each. I read each twice: on the result page, then in the printed output of the program or, if there is none, in the log or the pull request. Both readings are mine.

## Score

The five tests in #2005 raised the question (M17, M18, M19, M21, P12). They are shown and decide nothing.

**Merged plans, the main sample.** k passes among n tests.

1. **Too high?** If every promise were right and the tests independent, the number of passes would follow the sum of n unequal coins. Its exact chance of k or fewer. At most .05: *promises for a size already seen are too high here.* Above: not shown, and no cut is called for.
2. **What cut fits?** One common part f of the size seen, the same for all tests. Each plan gives its own curve: false alarms at 0, its smaller sizes, the promise at 1, with straight lines between them on the probit scale. f lies between 0 and 1, where the passes expected add up to k. The range holds every f, in steps of .002, that leaves k more than 2.5% on both sides. A test without a size of no effect (M08) is left out of this step. *Half fits* if the range holds .5 and not 1.

**Open pull requests, the check.** The cut from the merged plans is frozen when their outcomes are committed. Then I collect these.

3. **Does it repeat?** Yes if k lies in the middle 95% that the frozen cut foretells, and the exact chance of so few under the promises is at most .05. If only the first holds, the check cannot tell them apart. If the first fails, the cut is one for the merged plans only.

**Also shown, deciding nothing:** promised and passed for promises under .5, from .5 to .8 and above; the first row of each plan only; without each owner in turn; stated promises only; only the tests whose outcome I did not know; the sizes that came back, as parts of the size seen, with their median and its exact 95% range; and the other extreme, that some effects are whole and the rest nothing.

If "too high" fails without any one owner, the headline will say so.

**I expect** too few passes and a cut between .5 and .7.

## What it can see

`python3 -I score.py power`, from the promises alone. The merged plans hold 34 tests of 31 plans by 9 owners and promise 26.3 passes. 22 or fewer would be too few.

| True size, part of the one seen | Passes expected | Middle 95% | "Too high" is found in | Half is shut out in |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 26.3 | 22 to 30 | 3% | 100% |
| .8 | 23.1 | 19 to 27 | 39% | 91% |
| .7 | 20.9 | 16 to 25 | 75% | 64% |
| .6 | 18.3 | 13 to 23 | 96% | 22% |
| .5 | 15.2 | 10 to 20 | 100% | 4% |
| .3 | 8.3 | 4 to 13 | 100% | 80% |

The open pull requests hold 18 tests that promise 13.0. A cut to .7 would be found there in 40%, to .5 in 90%. Rows that turn out to have no score make both weaker.

## What it cannot tell

- **Why** too few pass. A size picked because it was large, an effect that was never there, one that does not carry over to other whales, and made-up data that are tidier than the sea all look the same here.
- The tests are not independent. Some share whales, all of one owner share habits.
- A common cut is a convenience. True sizes differ. On made-up outcomes f came out near the mean part: .51 when every effect was half as large as seen, .48 with parts spread evenly from 0 to 1, .47 with half of the effects whole and the rest nothing (4,000 sets each). The range held .5 in 96%, 94% and 91%.
- Whether any single miss is a false one.

## What I had seen

I had read the log and many pages in earlier sessions. When I fixed the rules I could name the outcome of ten rows of the main sample (`known` = yes in the table), of the five tests in #2005 and of seven rows from open pull requests. For six rows of the main sample I had a hint. For its other 20 and for 13 from open pull requests I knew nothing (`known` = no), so these are also scored by themselves. The rules were chosen for their sense and not by trying them on outcomes, but nobody can check that. This makes the work **exploratory**.

## Files

```
python3 -I experiments/promised-power/find.py REPO experiments/promised-power/heads.txt OUT
python3 -I experiments/promised-power/score.py table
python3 -I experiments/promised-power/score.py power
python3 -I experiments/promised-power/score.py check REPO     # 61 quotes found, 0 not
python3 -I experiments/promised-power/score.py main           # needs outcomes.csv
python3 -I experiments/promised-power/score.py open
python3 -I experiments/promised-power/score.py order REPO     # is every promise older than its outcome?
```

`REPO` is a clone that holds the commits of heads.txt: `git fetch origin main 'refs/pull/*/head:refs/pull/*'`.

## Notes after the first commit

Nothing above was changed.

- **24 December 2026, after the outcomes of the merged plans and before those of the open pull requests.** `score.py order` took minutes and was rewritten. It asks if the page already held the outcome when the promise first stood in the plan. No rule changed.
- **The same day, after all outcomes.** [outcomes.csv](outcomes.csv) got two columns for the second reading, `second` (the file) and `printed` (the words). `check` finds these as well, so it now reports 167 quotes, and `order` asks the printed output too. [second.py](second.py) is a second program for the score. [after.py](after.py) holds looks that were not planned.
- **The same day, after the reviews of [#2563](https://github.com/DenisSergeevitch/whales2human/pull/2563).** The rules above are unchanged.
  - *Rows corrected.* M11 now has all five sizes of its plan: .2 = .003, .4 = .135, .6 = .458, .8 = .797 (was .80), 1.03 = .973. False alarms: M12 .02 (was .01, the run with fewer visits), M15 .06 (was .05), and after I had read all rows again M13 .02 (.025), M18 .021 (.02) and M31 .0465 (.05).
  - *Rows added.* M41 to M46 and P22, seven tests that meet the four rules. I found them after the score, so they are marked `late`, shown and counted apart. `known` is empty for them, because their outcomes were public when I looked.
  - *Search.* `find.py` got two more nets. The first five are as they were (338, 203 and 476 files). With seven it catches 356 files on `main` and 217 in open pull requests, 501 different ones ([find.txt](find.txt)). It also names every plan of `promises.csv` that no net catches. None is left, but the first five nets had missed six of the late plans, and M39, which I had found by reading. After that I read every passage in the plans still uncaught that sets a share beside a word for repeats or for chance, 469 in 379 files. M45 and M46 came from there, and net 6 now catches both.
  - *Left out.* Five more plans that tie a number to a size, 42 in all.
  - *Frozen cut.* `score.py open` now uses .368, the cut committed in `637f4e2da`. The corrected rows would give .370.
  - *Looks.* `after.py` got those that the reviewers asked for: questioned rows, limit or whole rule, owners and plans drawn anew, a flat pass rate as forecast, a third of the size. All of them were made after the result.
  - `check` now finds 188 quotes. `order` counts the late rows as well.
- **The same day, after a [second review](https://github.com/DenisSergeevitch/whales2human/pull/2563#pullrequestreview-6493824678).** The rules above and every number of the score are unchanged.
  - *Independence.* Rules 1 and 3 ask for an exact chance that holds for independent tests only. The tests are not independent, so the page now rests both rules on the range with whole owners drawn anew (`after.py`), which leaves out the full size for both samples. That way was chosen after the result. The programs print the chance with the words "if independent".
  - *Timing.* The plan was committed 5.5 minutes before the merged outcomes, and the frozen cut 2 minutes before the open ones. My session log has the same order: the first outcome of each sample was read after the commit before it. The log is not public, so others can check the commits only.
  - *Places.* [places.csv](places.csv) names where each size was seen and where it was tested, read from the plans and their parent pages when all outcomes were known. A test counts as made elsewhere if it shares no place with the first look. For the sea-floor recorders a place is the station or the group of stations that the plan names.
  - *Doubtful rows.* P08 counts as a miss in "all against". Before, it was left out there.
