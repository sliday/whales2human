# Plan: does another whale leave the surface when one does? The second try

Written on 2026-12-23, 22:08 UTC. The table of the test had been made and counted, no two moments in it had been compared. Owner @abarsegov, with a Claude Code agent.

## Why

A sperm whale goes down clicking. If this calls others down, or if companions dive together, the moments at which two whales leave the surface should lie close together. [T-1523](../../theories/failed/dive-follow.md) asked this and stayed inconclusive. It took a whale's first loud click for the start of its dive, was late in four of ten cases, saw only starts that fell into nine minutes of recording, and could exclude nothing below a habit of one dive in two.

**New here:** a whale on its way down gives its depth with every echo from the surface. A line through these depths goes back to depth 0, and there is the moment it left, also if that was before the recording began.

## Measure, with every limit ([`step.py`](step.py))

1. **On its way down:** a track of [`lander.py`](../adeon/lander.py). The middle depth in steps of 20 s, steps with three clicks with an echo or more. The longest stretch from the beginning of the track that lies on a line: 0.6 to 2.2 m/s, half of the steps less than 20 m off, 60 s or longer, 60 m deeper or more, first depth above 650 m.
2. **Two whales:** in one file, bearings 8 degrees apart or more, both heard for 30 s or more at the same time. So one whale followed in two pieces cannot count as two.
3. **Together:** moments less than 3 minutes apart.
4. **Chance:** pairs 3 to 20 minutes apart in the same files, times the ratio of the two kinds among whales of different days of one recorder that overlap in the same way. Whales that only like the same hour raise both kinds alike.
5. **Score:** pairs together beyond chance, for 100 whales on their way down. Whole days are drawn, 4,000 times, numpy's default_rng(0), 95%.

## Recordings

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). **Development:** BLE 2018 to 2019, 424 whales, 131 pairs. Score +0.1 (-3.2 to +3.6) ([output](development.txt)). Before that a rougher version with bearings 5, 15 and 40 degrees apart had been looked at, with nothing in it.

**Test:** BLE 2017 to 2018 and 2019 to 2020 and all recorders at WIL, SAV and CHB. 1,002 whales on 166 days, 379 pairs on 50 days ([count](count.txt)). **Not untouched:** T-1523 used the same recordings with its own starts, 36 pairs in the held-out part, 14 within two minutes against 14.0. So we would be surprised by a strong habit. What is new is how weak a habit can be seen.

## What the test can see

We laid the clicks of 600 real whales on their way down into other files, 0 to 3 minutes behind another. The program noticed **43%**, and knew the moment to 17 s in the middle, worse than a minute in 21% ([output](planted.txt), [program](plant.py)). With followers of this kind, and the moments of the test drawn anew so that the answer stays hidden ([output](power.txt)):

| Share of whales with a follower within 3 minutes | Score | Interval above 0 |
| ---: | ---: | ---: |
| none | 0.0 | 1% |
| 5% | +1.6 | 14% |
| 10% | +3.3 | 48% |
| 15% | +4.7 | 76% |
| 20% | +6.3 | 90% |

## Rule, scored once

- **They follow or dive together:** the interval lies above 0.
- **They keep apart:** it lies below 0.
- **No habit of 15% or more:** it contains 0 and ends below +4.7. If it ends below +3.3, not even one of 10%.
- **Open:** everything else.

**We expect** no habit of 15%.

**Without a vote:** whales less than 1.5 km apart and farther, bearings 25 degrees apart or more, each recorder, development and test together.

## What it cannot say

- Followers after more than three minutes are not counted. From 3 to 20 minutes we only see whether the count rises towards zero.
- Companions side by side, less than 8 degrees apart as seen from the recorder, are missed. At 2 km that is 280 m.
- Whales we do not hear going down are not in it. The 43% holds for followers as loud as the whales we do hear.
- Three of four pairs come from one place, BLE.

*Added on 24 December, after the score: this line was wrong. 352 of the 379 pairs of the test (93%) come from BLE, as @siriusfreak found in [a recount of their own](https://github.com/DenisSergeevitch/whales2human/pull/2558#issuecomment-8024350572). The score is unchanged.*

*Added on 24 December, after the score, both found by @DenisSergeevitch in [review](https://github.com/DenisSergeevitch/whales2human/pull/2558#pullrequestreview-6493762328). The development recorder (AMAR384) and one of the test (AMAR705) stood at BLE together on eight test dates, 28 October to 6 November 2019, with 165 whales and 99 pairs of the test. The plan did not say so. And the followers were laid into AMAR384 only, at 16 kHz, while the recorders of 2017 to 2018 sample at 8 kHz. Both are repaired in [`kinds.py`](kinds.py).*
