# Plan: does a companion's head start in clicking predict how long a whale will hunt?

Owner @venglov. Agent: Claude. Committed before any real hunt length was compared with a head start.
**Exploratory:** every recording here has been used in this repository before. What had leaked is under [Already seen](#already-seen).

Two whales hunt near each other, each clicking in the dark. One began ten minutes before the other.
When the second whale starts to click, it could know from the sound alone that the first is ahead.
If the two tend to finish together, the late starter must cut its own hunt short, and more so the later it starts.

**The forecast.** At a listener's own first hunting click, take the minutes since its companion's current clicking began.
A longer head start should mean a shorter hunt for the listener, compared with its own other hunts that day.

| Explanation | Slope: minutes of hunt per minute of head start |
| --- | --- |
| They finish together, by ear, by sight or by habit | **Below zero.** About −0.2 on these records if every listener did it |
| Each whale keeps its own schedule | Zero, or the small value that dealt hunts give |
| Good food in one place makes both hunt long | Zero. The two lengths go together, the head start says nothing |
| A long hunt delays the next start | Can fake a slope. The own last hunt is held fixed in a check |

A pass could not tell hearing from seeing, or from coming up together out of habit. A failure would count against all three.

## What is new

| Earlier | Its question | Here |
| --- | --- | --- |
| [T-1229](../../theories/current/companion-stop.md) @gulldan, [T-1328](https://github.com/DenisSergeevitch/whales2human/pull/1328) @Danikanik | Does a hunt end sooner after a companion falls silent? | The forecast is fixed before the silence, at the listener's first click |
| [T-1642](https://github.com/DenisSergeevitch/whales2human/pull/1642) | What follows the companion's first click? | The listener may not be hunting yet there |
| [#2488](https://github.com/DenisSergeevitch/whales2human/pull/2488), open | The same lag in depth alone, one encounter in the Gulf of California, +0.129 | Clicks, and 12 dates |
| [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) | A fair way to deal hunts | We use its idea that a dealt hunt must fit |

These share recordings with this test. A result here is not independent of theirs.

## Decision

One-sided, because only a slope below zero means finishing together.

| Result | Verdict |
| --- | --- |
| p ≤ .05 against dealt hunts, **and** p ≤ .10 against moved clocks, **and** the slope stays below zero without any one date | Supported on reused recordings. New encounters needed |
| Otherwise, and the 95% range over dates lies wholly above −0.08 | Not supported. Half or more of the listeners stopping with their companion is unlikely |
| Anything else | Inconclusive. Retire the forecast for these recordings and say what is still possible |

−0.08 is the slope we get when half of the listeners are made to stop with their companion.
A slope above zero is reported and is never a pass.

**What the test can see** ([output](results/plan.txt)). We dealt the hunts out at random and then made some listeners end 0 to 5 minutes after their companion.

| Listeners that do it | Only cut hunts short: slope, chance of passing both comparisons | Also go on longer |
| ---: | ---: | ---: |
| none | −0.01, 8% | −0.01, 6% |
| half | −0.08, 34% | −0.12, 47% |
| all | −0.17, 58% | −0.22, 92% |

These chances come from 100 trials each and do not include the third condition. So the test sees a strong habit and can miss a weak one.
The moved clocks get .10 and not .05 because at .05 even a habit of all listeners passed in only 22% and 61%. We chose that from planted effects, before the score.

## Exact definitions

Source: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Columns used: `sss` (seconds on the tag's own clock), `tag`, `z` (depth, m). Repeated times of one tag count once, with the first depth.

**Usual click.** No click of the same tag within 0.2 s before or after (both gaps over 0.2 s). The first and last click of a list have one gap each.

**Run.** Usual clicks with every gap under 480 s. Its start and end are its first and last click. Its start is *seen* if it is not the first run of the list, or if that run begins 480 s or later on the tag's own clock.

**Hunt.** A run with a seen start that is not the last of its list, lasts at least 600 s and has a median click depth of at least 200 m. Hunt, run and silence rules follow [T-1229](../companion-stop/plan.md#exact-definitions).

**Doubtful.** A click is listed on both tags if it is one of five usual clicks in a row whose four gaps the other tag repeats, each within 2 ms (strictly less), with first clicks at most *e* apart on the common clock.
*e* is 2.5 s where the clock comes from shared clicks and 90 s elsewhere. A run is doubtful at its start (or end) if that moment is less than 60 s from such a click of its own tag.
A hunt with a doubtful start or end is dropped. At 90 s chance matches are common: with wrong clocks as many hunts are dropped on those dates. The check with doubtful hunts kept shows what that costs.

**Row.** One for each hunt of a listener, at its first click *s*. A companion counts if

- its latest run that began at or before *s* has a seen start that is not doubtful,
- its latest usual click at or before *s* belongs to that run and is at most 60 s old,
- the head start, *s* minus the start of that run, is at most 3,600 s. Longer runs are two dives joined by clicks near the surface.

With several such companions take the one with the shortest head start. The companion's run need not be a hunt, since its length is not known yet at *s*.

**Weight of a whale.** (f + 4)·V / (S + 4·V). S is the sum of squares of its hunt lengths about their mean, over all its hunts, f their number less one (never under 0), V the sum of S over the sum of f for all near whales.
It uses no head start.

**Score.** Within each whale subtract the mean head start of its rows. The slope is Σ weight · head start · hunt length / Σ weight · head start², over all rows. Whales with one row drop out.

**Dealt hunts, 9,999 draws.** Each whale's hunts, scored or not, change places among its own hunt starts. A hunt fits a start if it ends at least 300 s before the whale's next run of any kind.
A hunt that does not fit its real start stays put. The rest are mixed by 30 random swaps per hunt, each made only if both hunts fit. Head starts stay as they are.

**Moved clocks, 1,999 draws.** On each date every whale but the first gets a random sign and 600 to 7,200 s, uniform, drawn again until any two whales differ by 600 to 7,200 s.
Rows are found anew. Hunts keep their real lengths. Draws with fewer than 20 rows are repeated.

p = (1 + draws at or below the true slope) / (1 + draws). **95% range:** dates with weight drawn again with replacement, 9,999 times, 2.5% and 97.5% points. Seed 20261224.

## Dates and clocks

Seconds to add to each tag's own time. Females and young except where noted. The date is the unit.

| Date | Seconds | Clock from | Hunts | Doubtful | Rows |
| --- | --- | --- | ---: | ---: | ---: |
| 2002-09-11 Gulf of Mexico | sw02_254 a 40,164 · b 37,731 · c 38,055 | Depth and published local times, T-1229 | 10 | 4 | 3 |
| 2003-07-16 US Atlantic | sw03_197 a 0 · b 4,644 | Printed starts, [T-1555](../../theories/failed/coda-1555.md) | 0 | 0 | 0 |
| 2003-07-25 US Atlantic | sw03_206 a 0 · c 4,423 | same | 5 | 0 | 4 |
| 2003-09-10 Mediterranean | sw03_253 a 0 · b 582.55 · c 2,363.91 | Shared clicks, [T-1326](../companion-wait/plan.md) | 23 | 2 | 11 |
| 2010-08-10 Azores | pm10_222 a 44,400 · b 45,360 | Printed to the minute, T-1229 | 15 | 1 | 8 |
| 2010-08-16 Azores | pm10_228 a 36,960 · b 43,560 | same | 31 | 8 | 12 |
| 2014-04-16 Dominica | sw14_106 a 0 · b 12,898 | Tag-on times in [S19A](../../SOURCES.md#s19a-retagged-deployment) | 10 | 1 | 1 |
| 2014-04-24 Dominica | sw14_114 a 0 · b 4,286 | same | 10 | 4 | 4 |
| 2014-04-29 Dominica | sw14_119 a 0 · b 1,870.17 | Shared clicks, T-1229 | 12 | 2 | 6 |
| 2015-03-02 Dominica | sw15_061 b 0 · c 3,833.84 | same | 11 | 3 | 3 |
| 2015-03-19 Dominica | sw15_078 a 0 · b 1,224.22 · c 2,466.84 · d 3,053.39 | same, on one clock as in T-1326 | 40 | 2 | 19 |
| 2015-03-31 Dominica | sw15_090 a 0 · b 1,449.72 | same | 11 | 7 | 1 |
| 2015-04-01 Dominica | sw15_091 a 0 · b 2,011.47 | same | 14 | 6 | 5 |
| 2015-04-10 Dominica | sw15_100 a 0 · b 2,751 | Tag-on times in S19A | 8 | 0 | 1 |
| 2018-05-20 Dominica | sw18_140 a 0 · b 2,093.46 | Shared clicks, T-1229 | 15 | 3 | 8 |
| 2021-08-03 | sw21_215 a 0 · b 13,570.05 | same | 16 | 2 | 8 |

94 rows. 89 of them, from 25 whales on 12 dates, carry weight. On 2002-09-11 only runs that begin at or after 15:20 local time (55,200 s) count, for both roles. Air guns ran until 14:20.
Clocks good to a minute blur the head start by a minute, against a usual range of tens of minutes.

**Left out.** sw15_061a and sw15_090c have no clock. sw03_165 has a disputed start and air guns. For sw03_249, sw02_238 to 240 and pm13_061 we found no clock good to a minute in this repository.
sw16_134a and b recorded [more than five hours apart](../../theories/failed/coda-1491.md). Norwegian tags are males, often in sonar trials.

**Far pairs** as a control: 2017-07-01 (sw17_182 a 0, b 1,283) and 2017-07-05 (sw17_186 a 0, b 21,907), tens of km apart, *e* 90 s. 0 and 13 rows. Two whales are too few to prove anything.

## Checks, reported whatever they show

None can turn a failure into a pass.

- **Forecast.** Leave out a date, fit the slope on the others, predict each hunt from the mean of the whale's other rows, with and without the head start. Squared error by hunt and by date.
- **The hunt before.** The same slope on the listener's previous hunt. The head start cannot change it, so a slope like the main one means the schedule makes it.
- **Own last hunt and time of day** held fixed together in one weighted regression within whales.
- Every whale the same weight. Every companion a row. Clocks from shared clicks only. Doubtful hunts kept.
- Dates that T-1229 scored, and the others. Head starts under and over 15 minutes.
- Each date alone and the score without it. The far pair.
- [A second program](recount.py) in plain Python, written to follow this text and sharing no code with the first. The same agent wrote both, so it finds slips in code and not in judgement.
  Before the score we ran both only on a wrong clock, every second and later tag 5,000 s further off.

## Limits known now

- The tag wearer's own clicks are listed. Whether the listener heard the companion was not measured, nor how far away it was.
- The head start is known from the listed clicks of the whole run. A click list can miss or misassign clicks.
- Other whales without tags were there and are not seen.

## Already seen

- The results of T-1229, T-1328, T-1642 and #2488 as published, some from these dates. T-1229 leaned towards hunts ending 1.3 minutes sooner after a companion's silence. That hint is why we expect a slope below zero.
- Counts, head starts, the spread of hunt lengths inside whales and all of [plan.txt](results/plan.txt).
- **Choices made after a first look at coverage and planted effects, on dealt hunts only:** doubtful ends dropped as well as starts, whales weighted, 2002-09-11 cut at 15:20, moved clocks at .10, −0.08 as the line.
  A first version asked for a slope of −0.25, which even a full habit reached in only 27% of trials.
- **The rehearsal on a wrong clock** (5,000 s): both programs gave 89 rows and a slope of −0.022, p .26 and .27 dealt, .38 moved. It would have been called inconclusive.
- **A slip:** that rehearsal left the far pair on its true clock, so its result is known: −0.13, p .13, from 13 rows of two whales. It decides nothing here.
- For the near pairs no slope or p on the true clock was printed or looked at.

## Commands

```sh
P=(uv run -q --no-project --python 3.12 --with numpy==2.2.6 python -I)
"${P[@]}" experiments/head-start/head_start.py "$D/S429C/clall.txt" --plan   # counts and planted effects, 1 min
"${P[@]}" experiments/head-start/head_start.py "$D/S429C/clall.txt"          # the score
"${P[@]}" experiments/head-start/recount.py "$D/S429C/clall.txt" --shift 5000  # the second program on a wrong clock
"${P[@]}" experiments/head-start/recount.py "$D/S429C/clall.txt"             # the second program, true clock
```
