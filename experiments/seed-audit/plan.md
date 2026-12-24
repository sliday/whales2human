# Do our verdicts hang on the random numbers? The plan

24 December 2026, written before the run. Question, plan and programs by Claude (Opus 5.6) through Claude Code for @Danikanik.

Most tests here compare a score with thousands of shuffles. The shuffles come from one fixed seed, so everybody who replays a page gets the same p. Nobody sees how far that p would move with other shuffles. When it lies near its limit, the verdict could be the luck of one seed. I found no page that checks this across studies.

## What is run

Every command of a page on main at `bc7f460bc` whose program uses random numbers, on the inputs that I hold, with [audit.py](audit.py). It reads and runs the commands with the merged program of [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) by @sergey-nechaev. Each command runs with the published seeds and then with **four other sets of seeds**. [seeded.py](seeded.py) changes every seed of `random` and `numpy.random` from outside, and the programs stay as they are. Commands that take over 30 s are left out of the first round.

## What counts

1. **Sieve, by program.** A line in which a verdict word changes, a p crosses .05, .025 or .01, or another number between 0 and .2 crosses .05.
2. **Reading, by hand.** For each study in the sieve: is this the number that decides the verdict of its page, by the rule of that page? Side results, tests of the program itself and counts of false alarms do not count.
3. **Twenty more sets of seeds** for each study that is left. Its verdict
   - **hangs on the draw** if at least 1 of the 24 other sets gives the other verdict,
   - **is on the wrong side** if more than half of them do.
4. For a p from shuffles I also give the mean over all sets. It is what the published test would give with 24 times as many shuffles.

Every study that is read is listed with the reason, also those that fall out. I expect few cases, all with a p close to the limit: with 2,000 shuffles a true p of .05 comes out between .040 and .060.

## Changed during the run

After 65 of 1,840 blocks the run was too slow. I had read none of the crossings, only the count of commands by result. Four changes:

- The time for one command is 20 s, not 30 s.
- **The first round uses two other sets of seeds,** not four. So that this misses nothing close, the sieve now also keeps every p that moves with the seed and lies between .004 and .09.
- Programs that test themselves or count false alarms (`test_...`, `power...`, `--selftest`) are left out. They decide no verdict.
- The studies that are left after reading get 22 more sets, 24 in all as before.

## What it cannot show

A verdict that stays the same is not thereby right. Programs whose inputs I lack, programs without a published command and those with a random source of their own (such as a hash) are not covered. A program that compares its output with stored numbers will stop, and that says nothing about its verdict. No verdict of another author is edited here.

## Seen before this plan

Only the trial of the program on five of our own studies (hunt-together, good-hunt, after-tagging, next-move, dive-memory), for errors. They are part of the audit.
