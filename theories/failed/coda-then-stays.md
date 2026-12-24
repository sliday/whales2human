# T-2139 · A whale that has just called at the surface stays up, on Azores whales

**The forecast missed its threshold. One departure on a deep dive came within four minutes after a surface coda, about four were expected by accident (one-sided p .08, the plan asked for .05).** The direction is the one seen off Dominica. No progress check moves.

Off Dominica a whale seldom started a deep dive right after a coda ([T-1577](../current/next-move.md)). Nine more tags held too few codas to repeat it ([T-1593](next-move-again.md)). A thesis from the Azores has a drawing with the depth of seven whales in August 2010 and every coda of the wearer ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), Oliveira 2014, Figure III.2). We read it by program. The [plan](../../experiments/coda-then-stays/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/042a5afa7) before any departure was compared with a coda.

## Result

At every departure we take all rests that lasted at least as long, and ask which share of them had a coda in the last four minutes. The sum of these shares is what we expect if codas mean nothing.

| | Departures after a coda | Expected | One-sided p |
| --- | ---: | ---: | ---: |
| **Seven whales, 86 departures, as planned** | **1** | **3.95** | **.081** |
| Same, [second program](../../experiments/coda-then-stays/second.txt) from the text of the plan | 1 | 4.00 | .077 |
| Compared within the same whale | 0 | 1.97 | .11 |
| Rests alike in dips below 22.5 m | 1 | 3.98 | .078 |
| Without 211 / 222 / 226 / 228 / 230 | 1 / 0 / 0 / 0 / 1 | 3.0 / 1.8 / 3.4 / 2.9 / 3.9 | .18 / .16 / .03 / .04 / .09 |
| Coda in the last 6 or 9 minutes | 3 or 4 | 5.3 or 6.2 | .21 or .24 |
| *Dominica, where the rule was made* | *1 to 2* | *9.7 to 10.4* | *.0003 to .0025* |

Expected number and halving passed. The chance did not, so by the plan the result is **not held**.

**The one exception** is a rest of 228a: up for an hour, two marks four or five minutes before it left, at the very edge of the window.

## The decision hangs on one word

The plan says "point of the line" and does not say what a point is. Both programs took the corners of the drawn line, and the count of 118 columns in the plan fits that. If every step along the line is a point, the exception falls out and the result is 0 against 3.83, p .017, which would have passed. A window of three minutes would have passed too (0 against 3.3, p .03), five would not (2 against 4.8, p .12).

[siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2139) recounted all of this without our programs and got the same 1 against 3.95, p .081. Their version with every step of the grid filled gives 0 against 4.01, p .013.

**We keep the reading that both programs used before the answer was known.** A result that turns on a word or on one minute is not a confirmed forecast.

## What this shows and what it does not

- **It is no evidence against the tie.** Only 7 of 96 rests have a coda that counts. With 4 expected, the test could pass only with 0 seen.
- **It is no confirmation either,** and it could not have named the cause. Whales call in the middle of a social rest and breathe before a dive. The drawing cannot show depths of 1 or 2 m, where that rival lives.
- The marks come from a published figure read by program, to about one minute and 15 m.
- The author of the drawing kept a coda only next to the whale's own usual clicks, because the angle of the sound was the way to tell whales apart. Whales at rest click little, so codas in the middle of a rest are missing more often than codas near a dive. That works against our forecast, and we cannot say how much.
- These rests are now used for this question. The same drawing was used once more, for codas on the way down ([#2152](https://github.com/DenisSergeevitch/whales2human/pull/2152)).

**Next:** the table of codas behind the figure, to the second, with depth at 1 m. The rule fails there if whales leave within four minutes of a coda as often as whales that have been up just as long.
