# Plan: do hunting whales of the Gulf of Mexico share a click pace, and do they take it up from each other?

Written on 2026-12-24, 01:35 UTC, while the test recordings were still being searched for clicks. No whale of them had been followed yet. Owner @abarsegov, with a Claude Code agent.

**Why.** Off the Atlantic coast and off California whales that hunt at the same time click at a similar pace ([#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978), [#1979](https://github.com/DenisSergeevitch/whales2human/pull/1979), [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022)). Those recordings last 5 to 20 minutes. So we could never see whether the pace of one whale follows that of another within a hunt. In the Gulf of Mexico two vertical arrays recorded without a pause. A whale can be followed there for 17 minutes in the middle, and the whales are another population, mostly females with young.

**Recordings.** Source S1812G: two arrays of the Woods Hole Oceanographic Institution, four hydrophones at 175 to 275 m, files of 3.8 hours.

- *Where the questions were shaped:* Canyon, May to October 2018, 321 of 957 files drawn at random ([output](development.txt)).
- *Test:* Canyon and Slope, September 2019 to February 2020, all 1,830 files. Nobody in this project has reported a result from them. We have not looked at any sound or whale of them.
- *Left out beforehand:* Slope 2018, where the deployment report names a damaged hydrophone.

**Whales** ([`tracks.py`](tracks.py)). Steady clicks from one angle above or below the array, followed from minute to minute for 8 minutes or more. Two whales are at once if they are heard together for 5 minutes at angles that differ by 0.04 in sine. The array gives no compass direction and no distance.

**One whale and its echo** would look like two whales with one pace. The echo off the sea floor comes at a lag that drifts as the whale moves. So a pair goes if more than a quarter of the clicks of one repeat the other at one lag, drifting by up to 3 ms/s. Among trains of different files 99% stay below 0.264.

**Three predictions, scored once by [`pace.py`](pace.py)**, 95% by drawing calendar days, 4,000 draws, seed 0. Paces are logarithms, less the mean of the site.

| | Prediction | It holds if | 2018 |
| --- | --- | --- | --- |
| A | Whales heard at once click at a similar pace | the likeness lies above 0, also without the heaviest day | +0.40 (0.12 to 0.62), without +0.50 (0.18 to 0.66) |
| B | They do not take up each other's changes from five minutes to the next | the likeness of the changes lies below +0.20 | +0.04 (-0.03 to 0.13) |
| C | The pace of the others tells something about a whale 15 minutes ahead beside its own past | their coefficient lies above 0 | +0.20 (0.04 to 0.28) |

With fewer than 15 days that have two whales at once there is no verdict.

**We expect** A and B to hold. C is a toss-up.

**What each would mean.** A: the shared pace is a habit of a fourth population too. B: a whale that takes up a fifth of another's change is excluded at this time scale. C is no sign of listening. The own past is measured with noise and leaves room for anything the whales share, such as the food of the hour.

**How sure is the test?** With paces drawn anew for the 2018 whales A holds in 82% of draws if 0.40 of the spread belongs to the day, in 55% if 0.25 does, and in 2% if nothing does. B holds in 49% if nobody follows, and in 5% if each whale takes up 0.3 ([output](power-development.txt)). The test has more recordings, so this should be better. The numbers of whales will be counted before the score and added below, without changing anything above.

**Without a vote:** whales of one site that are half an hour to days apart, and the forecast 5, 10 and 20 minutes ahead.
