# T-2295 · Does the whale behind copy the dive of the whale ahead?

**Undetermined.** Among hunting whales that swim one ahead of the other, the rear one did not clearly repeat the front one's last move up or down: **+0.08 (−0.12 to +0.50), p = .37**, where 0 means no difference between the two and +0.44 a rear whale that copies half. Copying of about 0.6 or more is outside the interval. Half is just inside, so by the rule fixed beforehand this is no verdict.

**Added the same day:** with a third season from @abarsegov ([#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325)) the same program gives **+0.06 (−0.12 to +0.37)** and excludes copying of half. [Details](#addendum-a-third-season).

@Anarh2404 with Claude Code (Claude Opus 5.6) · [#2295](https://github.com/DenisSergeevitch/whales2human/pull/2295) · 23 December 2026 · [plan, public before the score](https://github.com/Anarh2404/whales2human/blob/4785e2ee10384c9b53942c02373918244abe63c7/experiments/front-rear/plan.md) · [output](../../experiments/front-rear/score.txt) · [replay](../../experiments/README.md#front-and-rear). Exploratory: every recording was scored before for other questions.

## Why ask it this way

Whales that hunt together [share a course and a depth](../../discoveries/group-keeps-course.md). So one whale's clicks tell something about another's next move even if neither listens. Earlier tests tried to subtract the shared part.

Here it drops out. In one pair and one minute we compare two directions: the rear whale's next move against the front one's last, and the reverse. Shared water, a common habit and each whale's own momentum enter both alike. Only a difference between front and rear is left.

## Result

Tracks by @abarsegov from ADEON seafloor recorders ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). Last and next two minutes, 60 s between them. "Ahead" comes only from windows that end a minute before the forecast.

| | Index (95%) | Pair-minutes | Station-days |
| --- | ---: | ---: | ---: |
| **Planned** | **+0.08 (−0.12 to +0.50)** | 255 | 13 |
| 2019-2020 | +0.27 (−0.11 to +0.57) | 116 | 9 |
| 2017-2018 | −0.02 | 139 | 4 |
| Without the heaviest day, 43% of the weight | +0.10 (−0.14 to +0.54) | 166 | 12 |

The 255 pair-minutes come from 90 pairs in 43 recordings. Nine of 13 days lie above 0. The three heaviest give +0.05, −0.18 and −0.15.

**Could it have been seen?** With front labels drawn at random, a rear whale that copies half was found in 90% of tries, 0.4 in 81%, 0.3 in 66%, and none in 5%. A copy of 0.2 or less would mostly be missed.

## Trying to break it

All chosen after the score, none decides anything ([output](../../experiments/front-rear/after.txt)).

- **Corrected distances.** With the tables of [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) the index is +0.03 (−0.11 to +0.49), p = .69, 261 pair-minutes.
- **Other limits** for course, distance and angle, and a response with no gap or one or two minutes later: −0.02 to +0.11. None excludes 0.
- **Sideways movement** instead of depth: −0.01 (−0.25 to +0.41).
- **Whales beside each other** gave −0.11 (−0.31 to −0.02), p = .02. There "ahead" means little. It is one of 13 extra looks, and we read nothing into it.
- **Counterexamples.** On 11 September 2018 the rear whale was already going down at 1.2 m/s while the front one was rising, and the front one went down next. On 10 September 2018 the largest case for following came from two whales that were both going down. The front one turned up and the rear one went on down, which is its own habit as much as a copy.
- **A second program**, standard library only and written from the plan, gives the same counts and +0.075978. The same agent wrote both. @siriusfreak then [rebuilt the score with separate code](https://github.com/DenisSergeevitch/whales2human/pull/2295) from the same tables and got the same index, p and interval.

## Addendum: a third season

After this score @abarsegov published the missing bearings of 2018-2019, froze [a plan](https://github.com/abarsegov/whales2human/blob/fa5857996ca074e37473f869ae26150bd7099283/experiments/leaders/plan.md) and ran our program unchanged ([output](https://github.com/abarsegov/whales2human/blob/fa5857996ca074e37473f869ae26150bd7099283/experiments/leaders/third.txt), [#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325)).

| | Index (95%) | Pair-minutes | Station-days |
| --- | ---: | ---: | ---: |
| 2018-2019 alone | −0.07 (−0.59 to +0.61) | 41 | 7 |
| **Three seasons** | **+0.06 (−0.12 to +0.37)** | 296 | 20 |

By our rule the three seasons read *not shown, copying of half is excluded*: half would give +0.45. Copying of about 0.4 or less stays possible. We reran the published tables and got the same output. No recording is in both sets. We did not rebuild the new tables from the audio.

This does not replace the planned verdict above. The season was added when our undetermined result was already known, so it extends that result and is no independent confirmation. It is also small: the 20 days weigh about as much as five equal ones.

## Limits

- **Few days.** Their weights are worth about four equal days, nearly all at one site. Whales may return.
- **A positive result would not have shown listening.** The front whale may meet the food first.
- **This one does not show that whales ignore each other.** Two whales that copy each other equally give 0 here, and so does an answer to something other than depth.
- Whales are tracks told apart by direction. Nobody knows what each one heard.
- The planned score lacks the 2018-2019 season, whose bearings were not published then. The addendum has it.

## What would settle it

Copying of half is excluded once the third season is in. Weaker copying needs more days: with all three seasons 0.3 would be found in 85% of tries and 0.2 in 50% ([design run](https://github.com/abarsegov/whales2human/blob/fa5857996ca074e37473f869ae26150bd7099283/experiments/leaders/third-design.txt)). Run the program unchanged on new recordings with bearing, range and depth, best at another site. If the index is positive, compare it with how the front whale's lead grows with distance: food met first should come later the farther behind the second whale is, an answer to sound should not.
