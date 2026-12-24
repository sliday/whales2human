# Plan. Does a clicking whale steer towards a neighbour that is far, and away from one that is near?

Written on 2026-12-23, before any score of this question existed. Owner @apodgaiko, with Claude Code (Claude Fable 5.2), which chose the question, wrote the plan and the program.
Track ID to follow the pull request number. Parent: [side by side](../../discoveries/side-by-side.md) (T-1256, @abarsegov).

## Question

Sperm whales that click at depth near one seafloor recorder are [spread side by side](../../discoveries/side-by-side.md) and [share a course](../../discoveries/shared-course.md).
The side-by-side page ends with: "A whale can keep its place by ear, but the rank alone does not show that it does. The next test is what happens when a gap between neighbours grows or shrinks."
Nobody has run that test. **If a whale keeps its place by listening, it should move towards a neighbour when the gap is wide and away when it is narrow.**
If the whales only share a course and each hunts on its own, the gap should not tell which way a whale moves next.

| Item | Choice |
| --- | --- |
| Acoustic distinction | Where the neighbour's ordinary clicks come from: the gap between the two whales across the line of sight of the recorder. Not what the clicks are. |
| Caller | The neighbour, one click train of the same recording. |
| Recipient | The listener, another click train of the same recording. Each pair counts in both directions. |
| Prediction time | The end of a 30 s window `w`. |
| Behaviour and horizon | The listener's sideways speed towards the neighbour's bearing, mean of the next two windows (0 to 60 s after prediction time). |
| Expected direction | Positive slope: more approach per km of gap. |
| Unit of comparison | Station-day (`station_day` in the tables). Events of one day are not independent. |
| Strongest rival | A shared course and independent hunting. It predicts a slope of 0. |

**Closest results.** [T-1256](../../discoveries/side-by-side.md) measured where neighbours are, [T-1254 part 4](../adeon/heading-plan.md) found no copying of changes in sideways speed at 30 to 120 s,
and [T-1255 test 4](../adeon/neighbours-plan.md) looked for an approach to the spot where a neighbour paused. This test shares **all** their 2019-2020 recordings and the 2017-2018 recordings of [T-1522](../../discoveries/group-keeps-course.md).
None of them related a whale's movement to the size of the gap. The observation that separates the two explanations: approach rises with the gap for real pairs and not for decoy neighbours taken from other recordings.

## Status of the data

**Planned test on reused recordings.** Every recording was scored before for other questions, so this is not an independent encounter set, and I have read the result pages listed above.
For this question I have seen only what [`design.txt`](design.txt) shows: counts, the spread of the gap, how often a whale moves towards a neighbour whatever the gap, and the precision of the test **with each neighbour put on a random side**.
The random side removes any link between gap and movement, so the real slope was never computed before this commit. No audio was opened.

## Inputs

Four tables of this repository at commit `34b0f71dc9aac10e38dd2038a55dcc5b49c02f14`, made by @abarsegov's `scan.py`, `lander.py`, `heading_tables.py` and `season_tables.py` from the
[ADEON archive](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, [doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90)).
The archive keeps its own terms, stated on its NCEI landing page. The derived tables are contributor work under the repository's MIT licence. No audio is used or copied.

| File in `experiments/adeon` | Season | SHA-256 |
| --- | --- | --- |
| `heading-windows.csv` | 2019-2020 | `e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f` |
| `heading-pairs.csv` | 2019-2020 | `3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d` |
| `season-windows.csv` | 2017-2018 | `824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8` |
| `season-pairs.csv` | 2017-2018 | `3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0` |

A windows table has one row per whale and 30 s window: `window` k covers seconds 30k to 30k+30 of the recording. I use `speed` (sideways speed in m/s, bearing rate times horizontal range, positive when the bearing grows),
`bearing` (rad, at the middle of the window) and `range` (horizontal, m). A "whale" is one click train in one recording. The same animal can return in another recording under another number.
A pairs table lists the whales of one recording that count as two animals: at least 5 degrees apart and not two echo paths of one whale (rule of `neighbours.py`, [T-1254](../adeon/heading-plan.md)).
The 2018-2019 season has no such table in the repository and is left out.

## Who qualifies

Take every row of a pairs table in both directions: listener L and neighbour N. For every window `w`:

1. L has a row at `w`, `w+1` and `w+2`. N has a row at `w`. Otherwise no event. N need not be heard afterwards.
2. d = bearing of N minus bearing of L at `w`, wrapped: d − 2π·floor((d + π) / 2π). φ = |d|. Keep the event only if π/12 ≤ φ ≤ π/2 (15 to 90 degrees).
   Below 15 degrees the 5-degree rule of the pairs table could select on what happens next. Beyond 90 degrees the neighbour is on the other side of the recorder.
3. side = +1 if d > 0, else −1.

The event ID is `recording|L|N|w`. For each event:

- **gap** = φ × (range of L at `w` + range of N at `w`) / 2 / 1000, in km. This is the cue.
- **approach** y = side × (speed of L at `w+1` + speed of L at `w+2`) / 2, in m/s. Positive means that L's bearing moves towards N's bearing. This is the outcome.
- **own movement now** x0 = side × speed of L at `w`. **Neighbour's movement now** x1 = side × speed of N at `w`.

No weights, no clipping, no other exclusion. Overlapping events of one listener all count. The station-day resampling carries that dependence.

## Score

Ordinary least squares over all events: y = a + b0·x0 + b1·x1 + k·gap. **The score is k**, in m/s per km. The baseline is the same model without the gap.
x0 is the listener's own earlier behaviour. x1 and the intercept carry the shared situation: a common course moves both whales, and x1 is the neighbour's part of it.

**Interval.** Sort the station-days by name, D of them. A generator gives all random numbers: state₀ = 20261223, and for every draw state = (state × 6364136223846793005 + 1442695040888963407) mod 2⁶⁴, index = (state >> 33) mod D.
One resample is D draws in a row and the events of the drawn days, repeated days counted as often as drawn. 4,000 resamples follow each other without resetting the state.
A resample whose equations have a pivot below 10⁻¹² is dropped. Sort the n slopes. The interval runs from item floor(0.025·n) to item ceil(0.975·n) − 1, counted from 0.

**Decoy neighbours** (the structural null). Group the recordings of each windows table by site, the first three letters of `station_day`, and sort each group by recording name.
A slot is a listener and window (table, recording, L, w) that has at least one real event. In rotation j, 1 to 200, the slot of the recording at position i takes as neighbours **every** whale of the recording at position (i + j) mod n of its group,
n being the size of the group. Skip the slot when j is a multiple of n. Rules 1 to 3 and the formulas apply unchanged, with the decoy whale's row at the same window number.
Each rotation gives one slope from all its decoy events. p = (1 + number of rotations with a slope at or above the real one) / (number of rotations + 1).
The decoys keep every listener's movement, the site, the season and the way positions are measured. They cannot keep a real neighbour's position. Neighbouring recordings are often from the same day, so many decoys share the group's course.

**Each station-day left out.** The slope from all other days, for each day. Also the slope without the two days with most events (ties by name), with its interval from the same generator.
**Forecast.** For each station-day, fit both models on all other days and predict that day's events. Gain = 1 − (sum of squared errors with the gap) / (sum without it).

## Decision

K* = 1000 / 5400 = 0.1852 m/s per km. With that slope a gap that is 1 km too wide closes at 0.19 m/s, so an error is repaired within about 1.5 hours.
That is how long whales near this recorder [swim alike](../../discoveries/group-keeps-course.md#tried-to-break-it). A rank kept by ear for that time needs at least this much.

- **CONFIRMED** if all five hold: (1) the interval of k lies above 0; (2) p < 0.025 against the decoys; (3) k > 0 without the two heaviest station-days;
  (4) k > 0 in each season alone; (5) the forecast gain is above 0.
- Otherwise **REFUTED** if the interval ends below K*, or if (1) holds and (2) fails, which would mean that geometry alone makes the slope.
- Otherwise **INCONCLUSIVE**.

A refutation rules out place keeping as fast as K* at the scale of this test. It does not rule out slower correction, a response along the line of sight, or a preferred gap that differs from pair to pair.
A confirmation would show that the neighbour's position goes with the listener's next move beyond its own movement and the neighbour's. It would not show hearing: a prey patch between two whales could draw both.

## Reported without a vote

- Seasons alone, and each site with at least 50 events on 3 station-days. Each station-day with 20 events or more alone, as a count of positive slopes.
- **Two classes.** Median gap = item floor(0.5·(n − 1)) of the sorted gaps. Wide is above it. Towards is y > 0. The four counts.
- **Thirds.** Order events by gap, then ID. Mean approach of the first n // 3 and of the last n // 3. Place keeping predicts a negative mean in the narrow third and a positive one in the wide third.
- `no_baseline`: y = a + k·gap. `bearing_only`: speeds divided by the range of their own row and multiplied by 1,000, gap = φ in rad, so that no range enters the slope.
  `ahead_30s`: outcome is window `w+1` only, and L needs `w` and `w+1`. `ahead_30_to_90s`: outcome is the mean of `w+2` and `w+3`, a gap of 30 s after the cue. `opposite_sides`: φ above π/2 + 10⁻¹², up to π.
- **Was it already under way?** `before_the_cue`: y from windows `w−2` and `w−1`, model y = a + k·gap. `after_same_events_as_before`: the same model on the planned outcome, for events whose listener has all of `w−2` to `w+2`.
  A wide gap must have opened earlier, so a negative slope before the cue is expected from movement alone. A positive slope before and after alike would be a standing pattern, not a response that starts at the cue.

## Power, checked without the real score

`python3 -I experiments/gap-keeping/gap_keeping.py design` ([output](design.txt)). 3,162 events from 949 ordered pairs in 155 recordings on 35 station-days: 2,056 in 2019-2020 and 1,106 in 2017-2018.
**Blake Escarpment gives 3,140 of them on 31 station-days**, SAV 7, CHB 12 and WIL 3. Fifteen station-days have 20 events or more. The two heaviest hold 42%.
The gap runs from 0.56 km (5%) to 3.84 km (95%), median 1.72 km. Whatever the gap, a whale moved towards its neighbour in 1,679 events and away in 1,483.
With each neighbour on a random side, 100 times: slope +0.002, sd 0.021, and a 95% half-width of 0.044 (largest 0.074). The interval ended below K* in 100 of 100. A planted slope of K* was found in 100 of 100, and half of K* in 100 of 100.
So the test should end as CONFIRMED or REFUTED unless the slope lies close to K*.

## Limits known in advance

- **One site.** Nearly all events come from Blake Escarpment. Whales may return from day to day and year to year.
- One recorder sees a gap only across its line of sight. Range carries an error of 10 to 20%, which scales gap and speed of an event alike and cannot make a sign.
- If groups are mostly heard while they come nearer, bearings spread and wide gaps seem to open. That works against a confirmation, and could hide a weak effect.
- A bearing is a running median of 15 clicks ([leak found in T-1254](../adeon/heading-plan.md#fault-found-after-scoring-2026-12-22)), so the speed of window `w` reaches a few seconds past the prediction time. It is a baseline term, and `ahead_30_to_90s` leaves a full window between.
- The pairs table drops pairs whose median separation is under 5 degrees over their whole overlap. The 15-degree floor keeps that away from the events.

## Changes before scoring

- 2026-12-23. My first draft set K* at 1000 / 1800 (30 minutes). The random-side run then showed a half-width of 0.044, so the test can bound a much slower correction. I set K* to 1.5 hours and ran `design` again. No real slope existed at either time.

## Found after scoring

- 2026-12-23, **after the score**. This plan says that a window is 30 s in both tables. That is true for 2019-2020 only. In `season-windows.csv` a window is 60 s: [`season.py`](../adeon/season.py) sets it so, because bearings are poorer at 8 kHz.
  I found it when I checked the sign of `speed` against the change of `bearing` between two windows (`gap_keeping.py after`): the change is 0.885 times speed / range × 30 s in 2019-2020 and 1.715 times in 2017-2018.
  The program follows the rules above by window number, so **the score is as planned and stands.** What changes is its description: in 2017-2018 the own and neighbour's movement cover the last 60 s and the outcome the next 120 s.
  Under the other reading, with an outcome of 60 s in both seasons (window `w+1` only in 2017-2018): −0.0118 (−0.0534 to +0.0396) on 3,577 events, and +0.0367 (−0.0024 to +0.1561) for 2017-2018 alone. Both intervals end below K*. No rule, constant or verdict was changed.
- 2026-12-24, **after the score**. The distances in the two window tables were too short. `lander.locate` returns a horizontal range, and `heading.py` turned it into a horizontal range a second time, so `range` and `speed` came out too small.
  @GusevV1987 [found the fault](https://github.com/DenisSergeevitch/whales2human/pull/2150#issuecomment-7996838637), @abarsegov corrected the tables in [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), and @DenisSergeevitch pointed to it in the review of this pull request.
  This plan takes `range` as it stands and does not project it again, so no rule changes. The same rules, constants and seeds on the corrected tables (`gap_keeping.py corrected`, SHA-256 `e27b557b…` and `3bf9c468…`, the pair tables unchanged):
  −0.0155 (−0.0533 to +0.0354) on 3,173 events from 956 ordered pairs on 35 station-days. Decoys −0.0009, sd 0.0567, 121 of 200 as high. Each station-day left out −0.0265 to +0.0079. Without the two heaviest days +0.0089 (−0.0531 to +0.0526). The verdict is `REFUTED` as before.
  The first score above stays as scored. Two of its statements do not hold with the right distances: no station-day left out gave a slope above 0, and the slope without the two heaviest days was negative.
