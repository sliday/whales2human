# Plan: when one hunting whale falls silent, does another start?

Written on 2026-12-23 before any time between two events was looked at on these recorders. Owner @abarsegov, with a Claude Code agent.

## Why

In the [first test](plan.md) starts followed another whale's stop slightly more often than chance: +1.9 for every 100 stops in 2022 and 2024 to 2025 (+0.8 to +2.9). The other pairings showed nothing, nor did 2023 (+0.2). The reverse, a stop after a start, was -0.3 to 0 ([output](after.txt)). If whales took turns, or if a loud whale hid a faint one, it would look like this. Hiding should also give stops after starts. It may as well be luck: it is one of three numbers.

## Data

Thirty deployments that played no part in finding it: 28 of ADEON, November 2017 to 2020, seven places off the US east coast, and two of AEON, Wilmington 2020 to 2022 and the second site 2023 to 2024. 10,892 recordings with two whales or more, [19,715 starts and 20,255 stops](others-supply.txt).

**Seen before:** we have used these recordings for courses, depth and pace, and in [T-1523](../../theories/failed/dive-follow.md) for 64 pairs of a silence and a dive start, found in another way, with 9 against 13.8 by chance. We have not looked at the starts and stops of this measure.

## Rule

- **Events** as in the first plan. New: a whale more than 45 degrees above the horizon is left out, because the direction of a whale that passes overhead changes fast and one whale would look like two.
- **Pair:** a stop, and a start of another whale more than 30 degrees away within one minute.
- **Chance:** the start is put where the starts of other recordings of the same recorder and length lie.
- **Score:** pairs beyond chance for every 100 stops. Weeks at one place are drawn whole.
- **The lead holds** if the 95% interval lies above 0. Otherwise it is **not confirmed** and we drop it.
- **Control:** the reverse, a start and then a stop. If it is as large, one whale hides the other, or both follow something else.
- **Again:** start with start and stop with stop are **independent** if their intervals lie between -3 and +3.

**What it can see** ([output](others-plant.txt)). If 1 stop in 100 is followed by a start, 78% of trials find it, with 2 in 100 all. Without any, 2% do.

**We expect** that it shrinks and is not confirmed.

## Outcome

Scored once on 2026-12-23 ([output](others-test.txt)). Stop then start: **+0.4 for every 100 stops (-0.1 to +0.9), not confirmed**, and dropped. The control, start then stop: -0.8 (-1.4 to -0.2). Start with start +1.4 (+0.6 to +2.3) and stop with stop +1.0 (+0.3 to +1.8) stay within the limits. The two small excesses lie between whales 13 and 14 degrees apart. One whale counted as two may explain part of a start after a stop, the rest is open ([page](../../theories/failed/start-stop.md)).
