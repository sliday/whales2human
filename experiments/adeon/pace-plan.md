# Plan: do sperm whales that hunt at the same time click at a similar pace?

Written on 2026-12-23, before the pace of any whale of the season 2017-2018 was compared with that of another. Owner @abarsegov, with a Claude Code agent.

## Why

A hunting sperm whale clicks once every half second to second. If whales that hunt together share this pace, the clicks of one whale tell how another will click.
Known: slower clicks go with larger whales in the Gulf of Mexico ([Solsona-Berga et al. 2022](https://doi.org/10.1002/rse2.278)), but not inside Dominica units ([T-1646](../../theories/failed/size-pace.md)). Our earlier test found that whales do not follow a neighbour's *change* of pace ([#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255)). Nobody here has compared the pace itself between whales that hunt at the same time.

## Data

ADEON recorders on the seafloor. A whale is a train of clicks that keeps its direction ([`far.py`](far.py)).

| Season | Recorders | Use |
| --- | --- | --- |
| 2018-2020 | BLE AMAR384 and AMAR705, HAT AMAR378, VAC AMAR510, JAX AMAR495, CHB AMAR706 | Development, all looked at |
| 2017-2018 | BLE AMAR501 and AMAR508 | **Test 1** |
| 2017-2018 | HAT AMAR381 and AMAR509, JAX AMAR494 and AMAR504, CHB AMAR493 and AMAR507 | **Test 2** |

We already know where the whales of 2017-2018 were heading and at BLE how deep they swam, and that nearly all of them at HAT click every 0.35 to 1.2 s. We have not looked at how alike their paces are. VAC AMAR375 and AMAR506 are left out: less than half of their loud clicks fit one array shape, and they have no recording with two whales.

## Measure

[`pace.py`](pace.py), in this commit. The pace is the median of the steady intervals, 0.35 to 2 s and within a fifth of the one before, at least 60 of them. A second train that repeats the first with a fixed delay is dropped as an echo.
A pair is two whales heard together for two minutes or more, at least 12 degrees apart. Pace is taken as a logarithm, minus the mean of all whales *with company* in that season at that recorder. The score is 1 if two whales always share a pace and 0 if they are as different as whales of different days. Every station-day counts once.

- Interval: 95%, station-days drawn at random.
- Chance: one whale of every pair is replaced by a whale that had company at the same recorder in the same season, at least three days away. 2,000 draws.
- Forecast: the pace of B in the second half of a recording from its neighbours in the first half. The rival knows the mean of the season, which a real forecast would not. A second rival knows the pace of B itself in the first half. The weights are frozen in the code.

**Development** ([output](pace-development.txt)): +0.49 (0.37 to 0.60), 3,372 pairs, 113 station-days. Whales of other days -0.02. The neighbours remove 18.6% of the squared error (9.4 to 27.0). Beyond the own pace 4.7% (-1.0 to 9.6).

**Tried to break it in development.** An earlier version compared with all whales and gave +0.62, but whales of other days then gave +0.17: whales with company click faster than lone ones. Hence the stricter mean. Noise, loudness, missed clicks and the time of day taken out: +0.41 (0.28 to 0.55). At BLE, where depth is known, the likeness stays after depth is taken out and is stronger between whales at a similar depth.

## Rules

1. **They share a pace** if in test 1 the interval lies above 0 and at most 2.5% of the draws score as high.
2. **Not only at Blake Escarpment** if the same holds in test 2, with at least 8 station-days. With fewer days no verdict.
3. **A neighbour's clicks tell a whale's pace** if in test 1 the interval of the first forecast lies above 0. **They tell more than its own pace** if the second does.
4. If the interval of test 1 includes 0, the claim is not confirmed. If it also ends below +0.2, any likeness is weak.

Without a vote: by site, without the two fullest days, every pair counted once, noise and the rest taken out, by angle. Later checks will be marked as such.

## What it cannot say

- **Why.** Whales of one company may be of similar size, hunt the same prey at the same depth, or listen to each other. A pace shared for hours does not need listening.
- That the recorded whales are different individuals from one recording to the next.

## Test 3, added after tests 1 and 2 were scored

Written on 2026-12-23 after the [first score](pace-test.txt). **Test 1 did not confirm the claim**: +0.24 (-0.17 to 0.60). Test 2 met its rule: +0.63 (0.21 to 0.88), 13 of 15 station-days at Cape Hatteras. The two disagree, so we ask once more on recorders whose paces nobody has compared.

- **Data:** Savannah Deep SAV AMAR505, AMAR510 and AMAR509, Wilmington WIL AMAR379, AMAR511 and AMAR504, seasons 2017-2018 and 2018-2019. We counted the pairs without looking at a pace: 160 on 30 station-days. SAV AMAR679 and WIL AMAR532 of 2019-2020 are left out, they were in our first look.
- **Measure and code:** unchanged, the same commands.
- **Rule:** they share a pace there if the interval lies above 0 and at most 2.5% of the draws score as high. Otherwise not confirmed.
- **All unread recorders together** (tests 1, 2 and 3) are reported as well. This number has no vote, because two of its parts were known when we chose it.
- No fourth test will be added for this claim from ADEON. The verdict is written from the three as they stand.

## Outcome

Written on 2026-12-23 after all three scores. Everything above is unchanged since its commit.

| Rule | Result | |
| --- | --- | --- |
| 1. Test 1, Blake Escarpment | +0.24 (-0.17 to 0.60), 1.35% of draws as high | **not confirmed**, the interval includes 0 |
| 2. Test 2, other sites | +0.63 (0.21 to 0.88), 0.05% of draws, 15 station-days | met |
| 3. Forecast in test 1 | -28.7% (-66.0 to -2.7) against the season, +3.9% (-4.5 to 9.9) beyond the own pace | **failed** |
| Test 3, Savannah Deep and Wilmington | +0.59 (0.36 to 0.76), 0.05% of draws | met |

CHB had no pair in 2017-2018. [Page](../../discoveries/shared-pace.md), [tests 1 and 2](pace-test.txt), [test 3](pace-test-3.txt), [checks after the scores](pace-after.txt).

**Two corrections after review**, 2026-12-23, on [#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978). No verdict changes.

- The text above says "within a fifth of the one before". The code frozen in the same commit takes a fifth of the later interval. As worded, test 1 would give +0.40 (0.04 to 0.66) and pass rule 1, and the forecast would still fail. The verdict stays with the code that was scored.
- "Every station-day counts once" is not exact. Days on which whales differ more from the mean weigh more in the ratio. With the same weight for every day the tests give +0.18 (-0.01 to 0.37), +0.47 (0.11 to 0.75) and +0.54 (0.38 to 0.69), the same verdicts ([output](pace-review.txt)). "0 if they are as different as whales of different days" holds for many days. With few days those draws lie below 0 (test 2 -0.34, test 3 -0.21).
