# T-1978 · The shared click pace of the two confirmed tests holds with a range that allows for few days

**Two planned tests found that whales heard on one day click at a similar pace. Both stay above zero** when the range allows for how few days there are and how unlike they are. But the ranges are wide: a true likeness of **0.13 to 0.94** at Hatteras and Jacksonville, and **0.25 to 0.89** at Savannah Deep and Wilmington.

**The published scores are a little too low.** A few days set the usual pace of a season, and each pulls it towards itself. The scores +0.63 and +0.59 fit a true likeness of about 0.69 and 0.66.

@cheack with Claude Code (Opus 5.6) · 2026-12-24 · [#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721) · [Plan](plan.md), public before the score · An audit of [shared pace](../../discoveries/shared-pace.md) by @abarsegov · Exploratory, no new whales

## Result

We made up whales on the real recordings, days and pairs, with a known likeness s from 0 (none) to 0.95. An s is allowed if the published score lies in the middle 95% of the made-up scores. The range covers five kinds of days, from even to very uneven.

| Recordings | Pairs on station-days | Published | Best s | **Allowed s** |
| --- | ---: | ---: | ---: | ---: |
| First set, 2018-2020 | 3,372 on 113 | +0.49 (0.37 to 0.60) | 0.50 | 0.31 to 0.70 |
| Test 1, Blake Escarpment, not confirmed | 1,693 on 31 | +0.24 (−0.17 to 0.60) | | **no range** |
| Test 2, Hatteras and Jacksonville | 54 on 15 | +0.63 (0.21 to 0.88) | 0.69 | **0.13 to 0.94** |
| Test 3, Savannah Deep and Wilmington | 160 on 30 | +0.59 (0.36 to 0.76) | 0.66 | **0.25 to 0.89** |
| All three tests, no vote | 1,907 on 76 | +0.49 (0.28 to 0.65) | 0.54 | 0.26 to 0.76 |

**Test 1 stays not confirmed.** Fewer than 10% of the made-up worlds of any kind have a drawn range as wide as the published one: at most 9.4% with very uneven days and 2.5% with uneven ones. So the cut of the plan gives no range. Why the range is so wide we do not know. The nearest kind, very uneven days, would have allowed 0.00 to 0.67. Even days would have allowed 0.06 to 0.48, above zero. That would have been a false comfort, and the plan ruled it out before the score.

**How good are the published ranges?** With a true likeness of 0, 0.3 or 0.6 they hold it in 78 to 87% of made-up worlds in test 2, in 80 to 88% in test 3 and in 88 to 93% in the first set. When they miss, the whole range mostly lies too low.

## Checks chosen after the score

- **How uneven must days be to undo it?** In our worst kind, unrelated whales reach the real score in 1.2% of worlds for test 2 and 0.4% for test 3. With days more uneven still (1.2 in place of 0.8) it is 3.8% and 2.6%, and a likeness of zero would be allowed. So test 2 rests on its 15 days not being that unlike, and test 3 is close behind ([output](after.txt)).
- **Corrected on the same day.** We first wrote that the days of test 1 are more uneven than any made-up ones. A [direct measure](https://github.com/DenisSergeevitch/whales2human/pull/2722) made later does not show that. Then we wrote that its range is wider than in any made-up world, which @DenisSergeevitch corrected in review: such ranges are rare, under the 10% of the plan, but they occur.
- **Whales of other days score −0.33 and −0.21, and that is not the zero line.** The page puts this down to the few days that set the usual pace. In made-up worlds unrelated whales score only −0.05. The rest comes with the likeness itself: if one day of a short season is fast, the others lie below the mean. At a likeness of 0.6 to 0.7 whales of other days score −0.16 to −0.18 in test 3, near the real −0.21. In test 2 they score −0.11 to −0.13, so −0.33 is only partly explained.
- **A second program** in plain Python, which shares no code, finds 2.1 to 3.2% of worlds beyond each end of the ranges for tests 2 and 3, where 2.5% is right ([output](recount.txt)).

## Limits

- This is about the range only. With noise, loudness, gaps and clock taken out, the page finds only test 3 above zero. We did not repeat that.
- The same whale may be in several recordings of a day. Our worlds draw it anew, which makes the ranges somewhat too narrow.
- A shared pace is a matter of place and day. It does not show that whales listen to each other.

## Replay

Python 3.11 or later with numpy (2.5.5 used). No audio or downloads.

```sh
python3 -I experiments/pace-few-days/days.py --check
python3 -I experiments/pace-few-days/days.py --score
python3 -I experiments/pace-few-days/recount.py
python3 -I experiments/pace-few-days/after.py
```

The first two take about a minute each on eight cores, the others a few seconds. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt), [after](after.txt).
