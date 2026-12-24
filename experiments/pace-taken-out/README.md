# T-1978 · With noise, loudness, gaps and clock taken out, one shared pace is left: on the line by our plan, but the real days speak for it

**The page on [shared pace](../../discoveries/shared-pace.md) says that with these four taken out only test 3 stays above zero.** Four of our five kinds of made-up days agree. The fifth, with very uneven days, ends exactly at the limit, so by our plan the line is not settled.

**A check chosen after the score leans to the page.** The real days of test 3 are less uneven than those of 97 to 99.8% of the very uneven worlds, by three measures.

**The four do go with the pace.** The scores fall by 0.19 to 0.38 in tests 2 and 3. If the four had nothing to do with it they would fall by 0.01 to 0.04, and as much as here in at most 0.4% of made-up worlds.

@cheack with Claude Code (Opus 5.6) · 2026-12-24 · [#2722](https://github.com/DenisSergeevitch/whales2human/pull/2722) · [Plan](plan.md), public before the score · An audit of T-1978 by @abarsegov, follows [#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721) · Exploratory, no new whales

## Result

We made up whales on the real recordings and days with a known likeness s, 0 for none, and a pace that has nothing to do with the four. Then we took the four out as the page does.

| | Score | Four taken out | Fall as large by chance | Best s left | **Allowed s left** |
| --- | ---: | ---: | ---: | ---: | ---: |
| Test 1, Blake Escarpment | +0.24 | +0.07 | | | no verdict |
| Test 2, Hatteras and Jacksonville | +0.63 | +0.25 | 0.0 to 0.4% | 0.35 to 0.41 | 0.00 to 0.84 |
| **Test 3, Savannah Deep and Wilmington** | +0.59 | +0.41 | 0.0 to 0.1% | 0.48 to 0.51 | **0.00 to 0.83** |

For test 3 the kinds of days give a lower end of 0.23 (even), 0.21 (long tails), 0.23 (days in a row), 0.13 (uneven) and 0.00 (very uneven). The page prints +0.41 (0.18 to 0.58).

Test 1 gets no verdict, as in #2721. Fewer than 10% of the made-up worlds of any kind have a drawn range as wide as the published one, at most 7.8% with very uneven days, so none passes the cut of the plan. The cause is unknown.

## Why "on the edge" and not "not above zero"

Chosen after the score. The planned run had 2,000 worlds for each s. At such an edge that is too few. With 40,000, unrelated whales on very uneven days reach +0.41 in **2.4%** of worlds, and a second program finds 2.5%. The limit is 2.5%. By the letter of the plan the line is not settled, but more worlds could tip it either way.

It takes days more uneven still to pass the limit clearly: 4.8% at 1.0 and 7.8% at 1.2, where "very uneven" is 0.8 ([output](after.txt)).

**The real days do not look like that.** For each day we took the mean square distance of its whales from the usual pace, as a logarithm, and then its spread from day to day. For test 3 it is 1.00. Of the made-up worlds, 37 to 54% have days at least as uneven if they are made even, 92 to 95% if uneven (0.5) and 99.6 to 99.9% if very uneven ([output](uneven.txt)). **Two other measures agree.** The review of #2724 showed that this one counts a day with a single pair as much as a full one, while the score weighs full days most. So we also took the spread of the mean square itself over its mean, 0.95, and the share of the largest day, 12.5%. In very uneven worlds of unrelated whales they are at least as high in 99.3 and 97.0%, in uneven ones in 78 and 75%, in even ones in 2 and 15% ([output](measures.txt)). So the real days lie between "even" and "uneven", where the lower end is 0.13 to 0.23. The first measure was picked in [#2724](https://github.com/DenisSergeevitch/whales2human/pull/2724) with results in view and should be fixed before the next score.

## Which of the four does it?

Also chosen after the score. No single one explains the fall.

| Taken out | Test 1 | Test 2 | Test 3 |
| --- | ---: | ---: | ---: |
| nothing | +0.24 | +0.63 | +0.59 |
| noise | +0.24 | +0.62 | +0.56 |
| loudness | +0.25 | +0.64 | +0.59 |
| gaps | +0.10 | +0.60 | +0.52 |
| clock | +0.19 | +0.59 | +0.51 |
| noise, loudness and clock | +0.19 | +0.52 | +0.50 |
| all four | +0.07 | +0.25 | +0.41 |

**The gaps need care.** Their number is the share of time with steady clicks, and it is computed from the pace itself. Taking it out can remove a true likeness too. Without it test 3 keeps +0.50 and test 2 +0.52. We give no range for these.

## Limits

- A fall does not say what causes what. Whales that hunt in another way may also be heard with more gaps or at another hour.
- The same whale may be in several recordings of a day. Our worlds draw it anew, which makes the ranges somewhat too narrow.
- What is left is a likeness of place and day. It does not show that whales listen to each other.

## Replay

Python 3.11 or later with numpy (2.5.5 used). No audio or downloads. Each takes under half a minute on eight or more cores.

```sh
python3 -I experiments/pace-taken-out/taken.py --check
python3 -I experiments/pace-taken-out/taken.py --score
python3 -I experiments/pace-taken-out/recount.py
python3 -I experiments/pace-taken-out/after.py
python3 -I experiments/pace-taken-out/uneven.py
python3 -I experiments/pace-taken-out/measures.py
```

Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt), [after](after.txt), [uneven](uneven.txt), [measures](measures.txt). `recount.py` is plain Python and shares no code with the others.
