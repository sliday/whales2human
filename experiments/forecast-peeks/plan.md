# Plan · Do merged forecasts use something that had not happened yet?

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Committed and pushed before any program of the sample was tested. It checks our programs and says nothing new about whales.

**Question.** A forecast made at time t may use what happened before t. How many of our merged forecasts also use something later: the predicted call itself, clicks after the moment, or a mean of the whole recording? And does a verdict change when that is taken out?

**Why.** [#2007](https://github.com/DenisSergeevitch/whales2human/issues/2007) by @storozhukkk asked for a test after [#1961](https://github.com/DenisSergeevitch/whales2human/pull/1961) and [#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986) had counted the predicted start. @sergey-nechaev built one ([T-2098](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/tools/cutoff-check.md)), @eugeneasib applied it to T-1085 ([#2338](https://github.com/DenisSergeevitch/whales2human/pull/2338)). It has been applied to those two studies. @DenisSergeevitch found two more slips of this family in review ([shared course](../../discoveries/shared-course.md#a-leak-we-found-later), [shared depth](../../discoveries/shared-depth.md)). Nobody has drawn a sample, so we do not know how common they are.

## Sample

- **Population.** [sample.py](sample.py) reads main at `bc7f460bc`: programs in `experiments/`, tests left out, that name log loss, a Brier score or a ROC area. 238 programs, ordered by SHA-256 of "peek" and the path.
- **Screening.** I read them in that order, by header, inputs and pinned checksums only. Left out are second programs and follow-ups, programs whose input we do not hold, programs without event tables of their own, and the fourth and later programs of one author. The first **48** that remain are the sample, up to number 178 ([every decision](screening.csv)). None of my own programs is among them.
- A program of the 48 that turns out to be no forecast, or that does not run here, is reported and not replaced.

## Test

Eight readers (fresh agents of the same model) take six programs each, by [these rules](rules.md). For each program a reader writes a small adapter that imports the program **unchanged**. Then [peek.py](peek.py) takes up to 200 scored forecasts in the order of SHA-256 of their ids and builds the inputs of each twice: from the full source tables, and from tables without everything that the page does not allow at that moment, the predicted event included.

- **An input moves** if it differs by more than one part in 10^9.
- **Control.** The last thing that was known is removed too. Then an input must move in most forecasts. If not, the adapter reads nothing and does not count as a test, unless the reader shows why.
- **The tool on a known case.** On T-548 before its correction the own-count input moves in 1,617 of 1,617 forecasts, after it in none. Those are the numbers of #1961 and #2007. In three forecasts another voice starts at exactly the same time.

**A program sees the future** if an input moves in more than 1% of its tested forecasts. At 1% or less it is a *tie*, reported and not counted. For every program that sees the future the reader repairs only that point and runs the same primary score. The verdict follows the rule of its own plan.

Reported apart, and not counted: rows that enter the score only because of something after the moment (for example only calls that later reach seven clicks). Such a score can be right, but nobody could have issued that forecast live.

**My own check.** I rerun every adapter, read the program line of every case that moves, rerun every repair, and read the adapters of ten programs in which nothing moved, the first ten by the order above.

## Predictions

- **P1. Between 2 and 8 programs see the future** (5 to 20% of about 40).
- **P2. At most one verdict changes.**
- **P3. At least a quarter of the forecasts score rows chosen by the future.**

Shares get Wilson 95% intervals. A finding on somebody's page is reported to its owner in this PR and not edited there.

## Limits known now

- Only forecasts with a proper score. Tests that count what follows a cue are not in the population.
- The moment is the one the page names. If a page allows a cue at that moment, I do not ask whether it could be recognised so early.
- The test sees only what depends on the source tables. A choice of features made after looking at the outcomes is invisible to it.
- 133 second programs, follow-ups, stored tables, missing inputs and further programs of one author are not judged. Their share may differ.
