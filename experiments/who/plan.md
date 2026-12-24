# Plan: does another whale tell more about a whale's click pace than its own earlier clicks do?

Written on 2026-12-23, 17:05 UTC, before any pulse spacing of 2023 to 2025 was computed. Owner @abarsegov, with a Claude Code agent.

## Why

The aim of this project is what a whale's sound tells about another whale **beyond that whale's own past**. On our recorders nobody could say which whale was which from one recording to the next. So "another whale heard an hour ago foretells the pace of the next one" could be one whale heard twice ([#2135](https://github.com/DenisSergeevitch/whales2human/pull/2135)), and a whale's own past was unknown.

At the entrance of the Gulf of Maine this can be solved. The clicks of the large males there show the spacing of their pulses, which grows with the body ([Gordon 1991](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x)), sharply enough to know a whale again.

## Measure

[`who.py`](who.py), in this commit. All limits were set on 2022.

- **Spacing:** the mean cepstrum of up to 600 clicks of one whale, on four hydrophones, as in [`length.py`](../adeon/length.py). It is clear if the best peak between 4.3 and 9 ms is at least 12 times the scatter and twice the next one.
- **One whale:** two spacings less than 0.1 ms apart. **Two whales:** more than 0.3 ms apart, and neither shows a trace of the other's spacing. In between neither.
- **Pace:** logarithm of the usual interval between clicks, less the mean of all whales within 180 hours.
- **Forecast:** the pace of a whale from the mean pace of itself, and of other whales, heard 12 to 90 minutes earlier in other recordings. Least squares, no constant. 1 is a perfect forecast, 0 is none.
- **Weights:** every whale that is foretold counts once. Whole weeks are drawn for the 95% intervals.

## Recordings

| Northeast Channel, AEON1 | Use |
| --- | --- |
| AMAR511, 2022 | Development, all looked at |
| AMAR700, 2023, and AMAR370, 2024 to 2025 | **Test, taken together** |

**What we know already of the test seasons:** the pace of every whale. Whales of one recording are alike in pace there, and so are whales up to an hour or two apart, all taken together. No spacing has been computed, so nobody knows which whale is which. While this is written the audio is being reduced to cepstra by [`pull.py`](pull.py), unseen.

## Development, 2022 ([output](development.txt))

- 49% of 1,914 whales have a clear spacing. Two whales in one recording have the same one in 15% of pairs, recordings 12 to 90 minutes apart in 37%, 6 to 12 hours apart in 19%, days apart in 14%. So whales are known again for some hours.
- **It is no property of the place.** A layer under the sea floor would give one spacing for one direction for ever. Whales on the same bearing more than 30 days apart agree in 9%, on others in 6 to 8%. Whales with 4.9 ms were common for six weeks from August and rare before, those with 7.0 ms in July and rare after.
- Forecast: its own earlier pace +0.69 (0.60 to 0.79). Another whale's +0.38 (0.18 to 0.54). **Both together: its own +0.69 (0.44 to 0.87), another's +0.01 (-0.14 to 0.22).**

## Rules, in this order

Each is asked only if the one before it holds, so all use 95%.

1. **Whales are known again:** the share of pairs with one spacing 12 to 90 minutes apart is larger than in one recording, where there are surely two whales. Otherwise no verdict on anything.
2. **Another whale foretells the pace:** the coefficient of another whale's earlier pace alone lies above 0.
3. **A whale's own past tells more:** in the fit with both, its own less another's lies above 0.
4. **What another whale adds beyond the own past**, in the same fit. Interval above 0: it adds. Upper end below 0.2: it adds little or nothing. Otherwise open.

**We expect** 1, 2 and 3 to hold and 4 to include 0. Fewer than 80 whales with both, or fewer than ten weeks: no verdict on 3 and 4.

**Without a vote:** each season alone, every day once, the lags 12 to 48 minutes and 0.8 to 3 hours, only whales on nearly the same bearing for the own past, other limits for the spacing, whales of the same recording, mean absolute gaps.

## What it cannot say

- **Recognition is not certain.** Of the pairs with one spacing some 30% are two whales that happen to agree. They make a whale's own past look worse than it is and leave more room for others. The 17% of whales on one bearing whose spacing does not agree 20 minutes later may be one whale missed or two that swim together. Those missed would make "another whale" look better than it is.
- **A forecast is no influence.** If others add nothing, they may still have acted earlier. If they add something, both may meet the same change.
- Large males in shallow water at one place, one sort of behaviour. A coda or a call was not looked at.
