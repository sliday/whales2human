# Plan: is a shared click pace left once noise, loudness, gaps and clock are taken out?

Owner @cheack, with Claude Code. An audit of one line of [shared pace](../../discoveries/shared-pace.md) (T-1978) by @abarsegov. Exploratory, no new whales. It can pass no check of the progress bar.

## Question

In three tests whales of one day clicked alike. The page then takes noise, loudness, gaps and clock out of the pace, and the scores fall: +0.24 to +0.07, +0.63 to +0.25 and +0.59 to +0.41. It says that only test 3 stays above zero, (0.18 to 0.58), and so does the README. Two things are open.

1. **Would the scores fall as much if these four had nothing to do with the pace?** Five numbers are fitted, and few days carry the likeness.
2. **Does test 3 stay above zero** with a range that allows for few and uneven days?

**Closest:** [#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721), our audit of the scores before anything is taken out. It names this as not done. Same recordings, same made-up days. We found no other check of this line.

**Seen before this plan:** all published numbers, #2721, and the made-up whales below. They already suggest the answer to 1: the falls are larger than chance. The answer to 2 is not foreseen. In #2721 unrelated whales on very uneven days scored up to +0.41 in test 3, and the score left is +0.408.

## Method

[`taken.py`](taken.py). Tables of T-1978, SHA-256 pinned. The six published scores come out again first.

- **Taken out**, as on the page: a least-squares fit of the logarithm of the pace on a constant, the noise, the loudness of the whale, the share of time with steady clicks (steady intervals · pace / (end − start + 60 s)), and sine and cosine of the hour of the day. All whales of the table, also lone ones. The rest is scored in the same way.
- **Made-up whales.** The real recordings, days, pairs and these five numbers stay. Pace = the real usual pace of the season + spread · (√s · part of the day + √(1 − s) · part of the whale). Spread is that of the real whales with company. Nothing in it depends on noise, loudness, gaps or clock. 2,000 worlds for each s from 0 to 0.95 in steps of 0.05, in the five kinds of #2721: bell, long tails (t with 5 degrees of freedom), days in a row (half the part of the day shared by days at most 2 dates apart), uneven days and very uneven (both parts times exp(0.5 or 0.8 · bell), mean square 1).
- **A kind counts for a test** if at least 10% of its worlds, at s = 0, 0.3 or 0.6, give a range from drawn days as wide as the real one before anything is taken out.
- **Fall.** At the s whose middle score fits the real one, worlds with a score within 0.1 of the real one. Share of them that fall as much as the real whales, or more.
- **Likeness left.** Every s for which the real score with the four taken out lies in the middle 95% of the made-up ones. From the lowest to the highest over the kinds that count.
- **For comparison, without a vote:** a world where the part of the day *is* the mean noise of that day.

## What the check shows

[Output](check.txt). If the four do not matter, taking them out costs next to nothing: at s = 0.6 the middle score goes from +0.53 to +0.49 in test 2 and from +0.53 to +0.52 in test 3. If the noise of the day makes the likeness, it goes from +0.44 to +0.02 in test 3. No kind counts for test 1, as in #2721, so it gets no verdict.

## What we will read

1. **The four do go with the pace** in a test if the fall is as large in at most 5% of worlds of every kind that counts. Else the fall may be chance.
2. **Test 3 stays above zero** if the lowest likeness left is above 0. Else the page's "only test 3 stays above zero" is not settled. The same for test 2, which already includes zero on the page.

## Limits known now

- A fall does not say what causes what. The share of steady time contains the pace itself, and whales that hunt in another way may be heard with more gaps.
- The same whale may be in several recordings of a day. The worlds draw it anew.
