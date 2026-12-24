# Plan: does a hunting whale swim toward the depth where a companion has just made a feeding buzz?

Owner @kateryna-che. Agent: Claude through Claude Code. Committed before any true buzz time was put beside the listener's movement.
Parent: [T01](../../theories/current/dive-intention.md).

A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. If a companion uses it as news of food, it should
move toward that depth soon after the buzz, more than it was already going to.

| Explanation | What it predicts |
| --- | --- |
| The listener goes to the food it heard about | In the next minute it moves toward the buzzer's depth, beyond its own forecast. Not in the minute before |
| Each whale follows its own dive | Nothing beyond its own forecast |
| Both follow one layer of prey (**strongest rival**) | Movement toward the depth as well, but already before the buzz |

## Nearest work

[T-1088](../../theories/failed/buzz-depth-pull.md), [#347](../../theories/failed/buzz-turnback.md) and
[#1038](../../theories/failed/buzz-time-direction.md) asked this off Norway from records of one minute. Their forecast began at least 30 s, mostly 66 to 114 s,
after the buzz. A quick answer would be missed. Click times let us start 5 s after the buzz, and add three places outside Norway.
[T-1445](../../theories/failed/stay-for-food.md) used the same four dates and buzz rule for how long a whale stays.

## Data

Click times and depths of tagged whales, `clall.txt` ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Baseline minutes off Norway
from [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Checksums are in the program.
These are all near dates whose lists hold buzzes and whose clocks are known. Seconds added to each tag's own time, from T-1284, T-1229 and T-1328:

| Date | Added seconds | Directions, buzzes |
| --- | --- | ---: |
| 2003-09-10 Mediterranean | sw03_253a 0, b 582.55, c 2363.91 | 6, 254 |
| 2018-05-20 Dominica | sw18_140a 0, b 2093.46 | 2, 186 |
| 2019-08-29 Norway | sw19_241a 1567067565.2, b 1567071795.2 | 2, 366 |
| 2021-08-03 Azores | sw21_215a 0, b 13570.05 | 2, 17 |
| Far pair, 2017-07-05 Norway, 40 to 54 km | sw17_186a 1499274231.0, b 1499296138.0 | 2, 79 |

823 buzzes decide. The far pair never decides. Every date was used in this project before, so the result is **exploratory** whatever it says.

## Rules

- **Buzz.** At least ten gaps in a row under 0.1 s. Runs less than 1 s apart are one. It lasts from the first click to the last.
- **Hunt.** Clicks without a silence of 480 s, lasting at least 600 s, with a median depth of 200 m or more.
- **Depth at a moment.** Straight line between the clicks on both sides, if one of them is within 10 s. Otherwise missing.
- **Moments.** Every 5 s from 70 s after both lists have begun to 130 s before the first one ends. A moment counts if, 5 s earlier (7 km of sound travel),
  the sender was in a hunt at 200 m or deeper; the listener is in one hunt at that moment and 60 s later, at least 60 s into it, and at 200 m or deeper;
  the two depths differ by at least 30 m; and every depth needed below exists. Off Norway both must be in a baseline minute at that moment.
- **Case.** For each buzz of the sender, the first counted moment from 5 s after its end, if it comes within the next 5 s. No other choice of buzzes.
- **The listener's own forecast.** Its depth change over the next 60 s by least squares on: a constant, its change over the last 60 s and over the last 20 s,
  its depth less its median depth below 200 m (and squared), and the log of minutes since its hunt began (and squared). Fitted for each whale
  on every 5 s of all its hunts, from 60 s after the start to 60 s before the end, at 200 m or deeper. The tested minutes are among them, so this is a description, not a live forecast.
  The sender is not in it.
- **Score.** Metres the listener moved toward the sender's depth in those 60 s, minus its own forecast in that direction. Mean over all cases.
- **Chance.** For each sender and listener the counted moments are joined end to end and all its buzzes are moved along by one random step
  (at least two minutes, going round), 4,999 times. This keeps the rhythm of the buzzes and of the movement. One-sided, toward.
- **The minute before.** The same score for the 60 s that end when a buzz of the sender's median length would begin, with the forecast made at its start.

## Decision

1. p ≤ .05. 2. The score stays above chance without any one date. 3. The minute after beats the minute before, p ≤ .05 on the same shuffles.

All three: supported on reused recordings, not a demonstrated response. Only the first: inconclusive. p > .05: **not supported**, retire this form and say what size it could have seen.

Reported, never deciding: each date and each direction; 30 s and 120 s in place of 60; a start 15 s after the buzz; depths 30 to 150 m apart and 150 m or more;
a listener not buzzing in the 10 s before; the far pair, which cannot have heard. A second program will recount from this text.

## What this can see

`--plan` moves the buzzes to false places and then adds a pull that fades over the minute around each. 400 worlds a row.

| Pull toward the depth | Found |
| --- | ---: |
| 0 m | 4% |
| 2 m | 33% |
| 3 m | 55% |
| 4 m | 78% |
| 6 m | 98% |

The score of a single minute spreads by 14 to 39 m.

## Already seen

Counts of moments and buzzes, the spread of scores, and the table above. Published results of the works named here. Not the score at the true buzz times.

## Limits known now

Nobody measured if a buzz reached the other whale, and buzzes are fainter than usual clicks. The clicks give depth, not horizontal distance or direction.
2003 has three whales whose six directions share the same hours, so buzzes are not independent trials. A buzz is an attempt, not a catch.
