# Plan: do hunting whales swim towards a male that makes slow clicks?

Written on 2026-12-23, before any drift of 2022 or 2024 was set against the direction of a slow click. Program: [`steer.py`](steer.py). Owner: @abarsegov.

**Question.** Males make slow clicks, one every 5.5 to 7 s. One idea is that they call others or keep them off. [Hunting whales go on clicking as before](plan.md). Do they swim towards him, or away?

## What is measured

- **Caller**: a bout of slow clicks from one direction, as in [`slow.py`](slow.py). Unchanged.
- **Listener**: any whale with steady hunting clicks in the same recording, followed by direction for at least 3 minutes with [`far.py`](https://github.com/abarsegov/whales2human/blob/claude/adeon-far-bearings/experiments/adeon/far.py), unchanged. It lies 15 to 165 degrees from the caller.
- **Drift**: how fast the listener moves round the recorder, divided by its error, cut at 3.
- **Score**: +1 if every listener drifts towards the caller's direction, -1 if every one drifts away, 0 if there is no relation. A whale that swims straight at the caller always drifts towards his direction, whatever the distances. So no range is needed.
- **Chance**: every listener is changed for a whale in a similar direction (20 degrees) at least three days away. This keeps the usual drift at each direction.
- **Interval**: 95%, whole weeks drawn.

## Data

| Season | Use |
| --- | --- |
| 2023, Northeast Channel | development. Looked at: +0.15 (-0.04 to +0.34), 169 cases, 22 weeks, p 0.06 |
| 2022 and 2024-2025, Northeast Channel | **test, scored once together**. 356 cases in 225 recordings and 47 weeks |

Both test seasons were used before, for the common course and for the clicks of listeners. The two have not been put together. They are the same place and may hold the same whales as 2023.

## Rule

- **Towards** or **away**: the interval lies above or below 0, and two-sided p against whales of other days is at most 0.05.
- **No strong steering**: the interval lies within -0.25 to +0.25.
- Otherwise **open**.

[Planted](steer-plant.txt): if a tenth of the listeners swam towards the caller, the test would see it in 32% of runs, a fifth in 87%, three tenths in all.

**Without a vote:** clear bouts only, and recordings up to three hours before and after. If whales come because of the clicks, they should not come already before.

## What it cannot say

- A whale that swims towards him may follow food or a course that both share. Only a difference between before and after would speak for the sound.
- The whale may start to turn later than the recording lasts (5 or 9 minutes).
- Whales within 15 degrees of the caller are left out, so what happens close to him is not seen.

## Outcome

Scored once on 2026-12-23 ([output](steer-test.txt)). **0.00 (-0.13 to +0.13)**, whales of other days -0.01, p 0.89: **no strong steering**, towards or away.

- With an error of measurement put on top of the planted drifts, a fifth of the listeners is found in 84% of runs and a tenth in 31% ([output](steer-noise.txt), added after the score).
- Without a vote: clear bouts +0.18 (-0.05 to +0.39), 82 cases. 15 to 45 minutes before a bout +0.11 (+0.01 to +0.21), in 2023 it was -0.02. One of five looks, and before the sound, so it counts for nothing.
