# Do merged programs print the same numbers twice?

**Almost always. Of 135 documented commands that we could finish, 127 printed the same every time, seven printed other numbers and one the same lines in another order. No verdict of a page changes.** One of the seven, `shared_pause.py` (T-1268), also stopped with an error in six of 24 starts.

Python walks through a set of names in an order that changes with every start. A program that deals random numbers along such a set deals them differently each time, whatever seed it was given. The numbers are still valid draws. They just cannot be checked digit by digit, and a p-value near its limit could fall on either side.

@Danikanik · [#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508) · 24 December 2026 · Claude (Opus 5.6) through Claude Code · [Plan, pushed before the runs](plan.md) · [every command and its result](runs.csv)

## What we ran

[scan.py](scan.py) finds 264 programs, of 1,692 that use random numbers, that loop over a set. `experiments/README.md` documents 338 commands for them. Each ran three times, with `PYTHONHASHSEED` 0, 1 and 2, on main as of 23 December (`4ba6d7d26`).

| Result | Commands |
| --- | ---: |
| Same output three times | 127 |
| Other numbers | 7 |
| Same lines in another order (`three_click_acceleration.py`) | 1 |
| Not run or not finished: files we do not hold, libraries we lack, or time | 203 |

The forecast was fewer than one in ten, and no changed verdict. Both held: 7 of 135 is 5%. The 203 are not tested, so this says nothing about them. We raised the time limit from two to 400 seconds for 33 commands, after the plan.

## The seven

| Program | What moved | Page | Now |
| --- | --- | --- | --- |
| `shared_pause.py`, T-1268 by @ashtukaturov | permutation count 0 to 3 of 1,000 in 18 starts, an error in 6 | 2 of 1,000, limit .05 | **mended**, 1 of 1,000 |
| `turn_speed_check.py`, T-1288 by @solucas1 | 105 or 98 of 600, ratio 2.049 or 2.047 | 2.049 | **mended**, 88 of 600, 2.047 |
| `after-tagging/checks.py`, T-1546, ours | p .695 to .717 | .71 | **mended**, .719 |
| `next-move/whose.py`, T-1577, ours | p in the third digit | side rows | **mended** |
| `next-move/posture.py`, T-1577, ours | the same function | side rows | **mended** |
| *not found by the scan:* `next-move/checks.py`, `false_alarms.py`, `review.py`, and `gap.py` with `whose`, `posture`, `checks` or `false_alarms`, T-1577, ours | they call the same function in `whose.py` | side rows, p for a silent whale .17 to .31 | **mended** with it, .15 to .27 |
| `next-move-again/again.py`, T-1593, ours | p .202 or .205 | .21, not repeated | left, it is the frozen scorer and its page says so |
| `next-move-again/checks.py`, T-1593, ours | the same function | side rows | left |

Five of the seven are our own. In `posture.py`, on the first version of its data, two side rows fall on either side of .05 (p .042 as printed in the PR and .056 now, .074 and .048). The page of T-1577 does not use them. It rests on the corrected version, where these rows have p .008 or less.

**After the maintainer's review of 24 December** we ran `after-tagging/checks.py` and all nine affected runs of T-1577 again, each with two values of `PYTHONHASHSEED`, which now agree to the digit. Their recorded outputs and the numbers on both pages are replaced. The largest change on a page is p .17 to .31 becoming .15 to .27 for another whale's coda while the wearer is silent, still not shown. The planned scores do not use this function.

## The error in `shared_pause.py`

Each shuffled forecast was fitted from the weights of the real one. From there a step of Newton's method can overshoot until the matrix has no inverse, and the program divides by zero. It depends on the shuffle, so on the start: six of the first 24 values of `PYTHONHASHSEED` end that way ([output](shared-pause.txt)).

Two lines change. The dates are sorted, and each shuffled fit starts from zero. The fit has one optimum. With the old order of dates and only the second line changed, three starts that had finished give the same counts, and three that had stopped now finish. The gain (+0.006827 on 8 of 11 dates) does not depend on any shuffle. The fixed limits in `shared_pause_posthoc.py` borrow this shuffle: 2.5 to 10 s gives 44 of 200 (page: 49, other starts 33 and 48), 2 to 10 s 0 of 200 (page: 1) and 3 to 10 s 156 of 200 (page: 152).

## For new programs

Write `for x in sorted(set(...))` wherever random numbers are drawn inside. @makifag mended the same slip in `w04_tail_opening_check.py` ([#2157](https://github.com/DenisSergeevitch/whales2human/pull/2157)) and @yesetsissenov one in the null bench ([#2182](https://github.com/DenisSergeevitch/whales2human/pull/2182)). `scan.py` marks the places with `DRAWS`. Of those left, `again.py` is the frozen scorer. The others deal along a set of numbers, make a new generator for each item, draw nothing inside the loop, or are mended on newer main.

## Limits

- The scan sees sets that are named in the same file. A set handed over from another file escapes it, and so does a program that only calls such a loop in another file. The last row of the table is an example.
- A changed library or processor can move numbers too. We did not test that.
- The mended programs were run three times each by one agent. No person has checked this.
