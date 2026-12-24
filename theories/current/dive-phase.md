# T-373 · Does a whale time its next dive by another whale's dive rhythm?

[T01](dive-intention.md) · @ildarshidullin-png · [#373](https://github.com/DenisSergeevitch/whales2human/pull/373) · inconclusive

**Nothing showed one whale adjusting its dive timing to another's, and
the main test was too weak to rule it out.** On 137 cases from seven
dates, knowing where a whale stood in the other whale's cycle did not
improve the forecast of its next cycle length. The skill was −0.0037,
against −0.0141 on the same days with the other whale's record rotated
(p = .33). Phase moved the forecast farther from the truth in 84 cases
and closer in 53. The 137 cases are 106 distinct dive cycles, because in
the two trios one cycle is scored against each of two other whales, and
all of them come from seven dates. The date is the unit, so this is
seven observations and not 137. A planted pull of 12 minutes per cycle
was found in only 71% of trials. By the rule fixed in advance the answer
is inconclusive.

A simpler check listed in advance points the same way. In the three
minutes after the other whale began to submerge, the listener started
its own dive in 11 of 207 minutes at the surface (5.3%), against 202 of
3,222 otherwise (6.3%). That is no different from rotated days. A
control added afterwards found a planted follow rate of 30% in nine
trials out of ten. Lower rates are not excluded.

Revised after review by @siriusfreak, @vezmenov and @DenisSergeevitch.
Their points and what changed are in the
[decision log](../../experiments/dive-phase-plan.md#decision-log), entry 6.

## Session-boundary sensitivity

[A frozen reanalysis](../../discoveries/dive-phase-session.md) restricted
the same seven dates to cycles and histories contained in one supplied
baseline episode per tag. The 106 ordered-pair cases represented 78
recipient cycles; equal-date skill was −0.140, and 52 of 199 within-episode
phase rotations matched or exceeded it (add-one fraction .265). Two of four
supported dates had positive skill. This does not support a partner-phase improvement within
the retained episodes, but the analysis is exploratory and cannot exclude
small effects. For S160W, “episode” means a contiguous baseline-mask run,
not an official session identifier. See [#1957](https://github.com/DenisSergeevitch/whales2human/pull/1957).

[Plan and decision log](../../experiments/dive-phase-plan.md) ·
[replay](../../experiments/README.md#dive-rhythm) ·
[scorer](../../experiments/dive_phase.py) ·
[independent recount](../../experiments/dive_phase_check.py)

## What was asked

Sperm whales feed in long dives with a short rest at the surface between
them. T-339 ([#339](https://github.com/DenisSergeevitch/whales2human/pull/339))
noticed that some pairs of separately tagged whales off northern Norway
dived in step for hours and one pair stayed half a cycle apart. Two
explanations fit that.

- **Independent clocks.** Each whale keeps its own cycle. Two cycles of
  similar length stay in step for a while and then drift. How far ahead
  or behind a whale is tells nothing about its next cycle.
- **Coupling.** A whale shortens or lengthens its next cycle according to
  where it stands relative to the other, so the gap is held.

The test asks which one the recordings favor. A **dive** is at least ten
consecutive minutes at 20 m or deeper. A **cycle** runs from one dive
start to the next. At each dive start of whale B, take its own clock (the
median of its last three cycle lengths) and the **phase**: the time since
whale A last began a dive, as a fraction of A's own recent cycle. Fit how
B's next cycle departs from its own clock as a smooth function of phase on
six dates and predict the seventh. **Skill** is the share of squared error
removed by adding phase. Zero means A's timing adds nothing.

Depth comes from the [2005 and 2017 minute tables](../../SOURCES.md#s148m-norwegian-minute-records)
and the [2019 minute table](../../SOURCES.md#s160w-norway-2019-paired-tags).
Only baseline periods count. No sound is measured at the listener. The
2005 and 2017 table also gives the share of each minute spent in regular
clicking. The seven tags of those years made 149 dives over all sessions.
For 137 of them that value is known in both the start minute and the
next, and 129 of those show clicking. This 137 is not the 137 cases
below. Among the 57 distinct dive starts behind the 2005 and 2017 cases,
54 show clicking. One whale, sw17_186b, clicked at only 7 of 14 starts.
So most dive starts could in principle be heard. Whether any whale heard
one is unknown.

## The cases

A cycle of B counts once for each A. There are 22 ordered pairs and 428
such cycles. The table gives the first check each one failed.

| Date | Fewer than two earlier cycles | A not recording | A has no dive yet | A's period unknown | A off its rhythm | Not baseline | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 12 | 29 | 3 | 5 | 12 | 0 | 59 |
| 2017-07-01 | 4 | 10 | 0 | 0 | 7 | 16 | 11 |
| 2017-07-05 | 4 | 6 | 0 | 1 | 0 | 17 | 6 |
| 2019-08-29 | 4 | 0 | 0 | 1 | 2 | 18 | 24 |
| 2019-09-02 | 4 | 20 | 0 | 1 | 1 | 15 | 4 |
| 2019-09-12 | 12 | 54 | 1 | 3 | 0 | 2 | 28 |
| 2019-09-16 | 4 | 21 | 0 | 1 | 1 | 0 | 5 |
| All | 44 | 140 | 4 | 12 | 23 | 68 | **137** |

No depth value was missing. "Off its rhythm" means A's last dive began
more than one and a half of its periods ago. The largest loss is the 140
cycles during which A's tag was not recording, 54 of them on
12 September 2019.

**The cases are not independent.** In a trio one cycle of B is scored
once against each of the two other whales, with the same outcome and a
different phase.

| Date | Cases | Distinct cycles of B | Cycles scored twice |
| --- | ---: | ---: | ---: |
| 2005-07-18 | 59 | 40 | 19 |
| 2019-09-12 | 28 | 16 | 12 |
| Five dates with two whales | 50 | 50 | 0 |
| All | 137 | 106 | 31 |

Cycles of one whale on one day also resemble each other. That is why
each date is held out whole and why the rotated comparison keeps each
day together. Overlapping cycles cannot add independent days.

**A shared date is not a shared place.** The
[cruise report](../../SOURCES.md#s164f-double-deployments) (Tables 3.1
and 3.8) assigns sw19_254a to one experiment and sw19_255b and sw19_255c
to the next. sw19_254a was tagged on the afternoon of 11 September. The
other two were tagged the next morning, 52 and 59 km from that spot.
Their records overlap for hours on 12 September, and nothing shows that
sw19_254a was near the other two. sw19_255b and sw19_255c were tagged
6 km and 52 minutes apart. @vezmenov raised this. The
[sensitivity table](#the-frozen-score) drops the pairs that include
sw19_254a.

**sw19_255d** was left out by the plan. Table 1, note 2 of the
[2019 article](../../SOURCES.md#s160w-norway-2019-paired-tags) says the
tag "suffered a depth sensor failure during the baseline period". The
file still holds 4.3 hours from it, with four regular dives of 52 to 58
minutes down to 1,547 m. Leaving it out was my choice and the released
rows did not force it. The sensitivity table puts it back.

Before the coverage rule the scorer counted 144 cases and @siriusfreak
counted 145. The extra one appears if a submergence of A that is cut
short by the end of its record is treated as still under way. The scorer
treats it as ended. The 137 scored cases are the same either way.

## The frozen score

| Date | Cases | Error with own clock, min | Error with phase added, min | Closer / farther | Skill |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 59 | 47.66 | 47.65 | 24 / 35 | +0.0005 |
| 2017-07-01 | 11 | 6.34 | 6.41 | 5 / 6 | −0.0196 |
| 2017-07-05 | 6 | 7.61 | 7.91 | 2 / 4 | −0.0817 |
| 2019-08-29 | 24 | 9.11 | 9.69 | 7 / 17 | −0.1308 |
| 2019-09-02 | 4 | 14.00 | 14.03 | 2 / 2 | −0.0034 |
| 2019-09-12 | 28 | 5.63 | 6.57 | 9 / 19 | −0.3615 |
| 2019-09-16 | 5 | 8.23 | 7.69 | 4 / 1 | +0.1281 |
| All | 137 | 31.83 | 31.89 | 53 / 84 | **−0.0037** |

Errors are root mean squares. Mean absolute error went from 13.38 to
13.78 minutes.

| Comparison | Skill |
| --- | ---: |
| Whales tagged on other dates, same time of day (1,134 cases from the 198 of 299 such pairs that had any) | −0.0001 |
| Same day, A's record rotated by at least 30 minutes (2,000 draws) | −0.0141, SD 0.0215, 95th percentile +0.0145 |
| Same day, true timing | −0.0037, p = .33 |

A useless predictor fitted on other dates costs a little, which is why
the rotated days average below zero. Four dates reach the floor of eight
cases and one of them has positive skill. With each of those dates left
out in turn the skill is −0.0629, −0.0049, +0.0010 and −0.0030, never
with p below .16. The two dates below the floor, with four and five
cases, still enter the pooled skill, because the plan defines it over
all held-out cases.

Reviewers asked how much the result depends on the doubled cycles, on
sw19_254a and on sw19_255d. These runs were added after review and are
post hoc, with 500 rotations each.

| Variant | Cases | Distinct cycles | Skill | p |
| --- | ---: | ---: | ---: | ---: |
| Frozen score | 137 | 106 | −0.0037 | .33 |
| Each cycle of B weighted once, in the fit and in the error | 137 | 106 | −0.0058 | .35 |
| Without the four ordered pairs that include sw19_254a | 119 | 100 | −0.0025 | .34 |
| Both of the above | 119 | 100 | −0.0061 | .37 |
| With sw19_255d as a caller | 146 | 106 | −0.0039 | .34 |
| With sw19_255d as a caller and a recipient | 149 | 107 | −0.0040 | .35 |

None of them moves the skill away from zero.

## Why the main test could not decide

The [plan](../../experiments/dive-phase-plan.md#comparisons) required a
positive control. Rotate A so that it carries no information, then
rebuild B's dives with a pull toward diving together of up to `k` minutes
per cycle, and score that.

| Planted pull, minutes | Mean skill | Detected |
| ---: | ---: | ---: |
| 0 | −0.0154 | 3.4% |
| 1 | −0.0136 | 3.8% |
| 2 | −0.0139 | 4.0% |
| 3 | −0.0112 | 9.8% |
| 5 | −0.0047 | 18.8% |
| 8 | +0.0079 | 44.6% |
| 12 | +0.0332 | 71.2% |

No value reaches the 80% the rule needs, so nothing can be refuted and
the verdict is **inconclusive**.

The reason was found after scoring. The cycle length differs from the
whale's own clock by a median of 2 to 6 minutes on every date. But in
2005 the whales sometimes stopped diving for hours, and there the 90th
percentile is 97 minutes and the largest value 164. With squared error
pooled over cases, **that one date carries 96.5% of the score**. I did
not foresee this when freezing the plan. Two repairs, both post hoc:

| Variant | Skill | Null mean | p | Detected at 3 / 5 / 8 / 12 min | Grid bound in this run |
| --- | ---: | ---: | ---: | --- | --- |
| Each scoring date weighted equally | −0.128 | −0.328 | .35 | 12% / 29% / 50% / 74% | Above the grid |
| Without 2005 (78 cases; subset listed in advance) | −0.063 | −0.072 | .50 | 21% / 45% / 76% / 93% | 12 min |

**Neither row gives a bound worth quoting.** When the test was frozen its
power against a 3-minute pull was about 10%. @siriusfreak rebuilt the
planted control independently and found a 12-minute pull in 84% of
trials under equal-date weighting, where this scorer finds 74%, and in
67% of trials pooled, where this scorer finds 71%. The reviewer puts
the gap down to how the rebuilt dive starts are discretized. This scorer
keeps each rebuilt start as an exact time, `C'[n] = max(C[n] − k sin φ', 1)`
minutes after the previous one, and does not round it to the minute
rows. A figure that moves this much with a detail of the planted control
is not a measurement of the whales. The earlier text read the six-date row as
"the records can only exclude a pull above about 12 minutes". I withdraw
that reading.

Detection grows roughly with the square of the pull times the number of
cases. On that rough scaling a 3-minute pull would need on the order of
1,200 clean baseline cycles. All public paired records together gave 137
cases from 106 cycles.

## Does a whale dive right after the other does?

This check was listed in advance and never part of the verdict. The
plan described it in three lines, and a recount from that text did not
match the scorer everywhere. The definitions the scorer used are these.

- **Rows.** Every minute in which B is shallower than 20 m between two
  of its dives. The gap must have no missing depth. The row and the next
  must be baseline. A's record must cover the row and the three minutes
  before it. That gives 3,429 rows.
- **Outcome.** B's next dive starts at the following row.
- **Cue.** A's reference began less than three minutes before the row.
  The reference is A's latest submergence that lasted ten rows or is
  still under way. One that is still under way counts even if it later
  turns out short, because B cannot know that yet. 207 rows have the
  cue.
- **Backward cue.** A's next dive that lasted ten rows starts within the
  three minutes after the row ends. A's record must cover the four
  minutes after the row begins. 176 of 3,430 rows have it. B cannot have
  followed this one.
- **Comparison.** The Mantel–Haenszel risk difference at the same time
  since B surfaced, in seven bands. The scorer also kept each ordered
  pair as its own stratum. The plan's text names the bands only, and
  @siriusfreak's recount from the text, +0.0067, matches that reading.

| Cue | B dived in the next minute | Otherwise | Difference, pair and band (as scored) | p | Difference, bands only (as the plan reads) | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A began to submerge in the last 3 minutes | 11 of 207 (5.3%) | 202 of 3,222 (6.3%) | +0.0004 | .49 | +0.0066 | .29 |
| A's next dive begins in the 3 minutes after | 9 of 176 (5.1%) | 203 of 3,254 (6.2%) | +0.0065 | .32 | +0.0143 | .17 |
| Cue only from starts that lasted ten rows | 11 of 199 (5.5%) | 202 of 3,230 (6.3%) | +0.0036 | .39 | +0.0088 | .24 |

No row differs from rotated days under either reading. The third row and
the bands-only columns were added after review.

After scoring I added a planted control for this check. Surface minutes
were removed so that, with a chosen probability, B dived one to three
minutes after a dive start of a rotated A that fell in B's time at the
surface.

| Planted follow probability | Detected, pair and band | Detected, bands only |
| ---: | ---: | ---: |
| 0 | 3.0% | 4.4% |
| 5% | 13.8% | 15.8% |
| 10% | 28.8% | 30.6% |
| 20% | 68.8% | 69.0% |
| 30% | 90.6% | 91.8% |
| 50% | 100% | 100% |

The observed difference lies below the 5th percentile of the planted
values from 20% upward with pair and band, and from 30% upward with
bands only. An earlier version of this page put "at most one start in
five" in its lead. That figure depended on a stratum the plan did not
name, and I withdraw it. What both readings support is weaker:
**following at 30% of the other whale's dive starts would very likely
have shown, and lower rates are not excluded.** The control is post hoc
and plants one behavior only.

## Other checks listed before scoring

| Variant | Cases | Skill | p |
| --- | ---: | ---: | ---: |
| All rows, sonar periods included | 205 | −0.0169 | .71 |
| At surfacing, wait until the next dive | 144 | −0.0083 | .50 |
| Own clock = last cycle | 137 | +0.0111 | .10 |

Fitted on all cases at once, the largest shift is 2.0 minutes and the
cycle is shortest at a phase of 305°. Attraction to diving together would
put it near 90°, a quarter cycle after the other whale.

## Staying in step is not coupling

The plan also listed how tightly the phases cluster for each ordered
pair, from 0 (spread evenly) to 1 (always the same).

| Date | Ordered pairs with four or more cases | Clustering | Shared-day tail | Rotated draws with four cases, of 500 |
| --- | ---: | --- | --- | --- |
| 2005-07-18 | 6 | 0.20 to 0.47 | .25 to .78 | 476 to 500 |
| 2017-07-01 | 2 | 0.35, 0.49 | .24, .31 | 108, 66 |
| 2017-07-05 | 1 | 0.18 | .79 | 181 |
| 2019-08-29 | 2 | 0.70, 0.32 | .018, .54 | 500, 500 |
| 2019-09-12 | 5 | 0.90 to 0.99 | .016 to .13 | 190 to 500 |
| 2019-09-16 | 1 | 0.83 | 1.00 | 55 |

A tail is printed only when at least 50 rotated draws have the four
cases needed. Several tails rest on few draws: 55 for 16 September and
66 to 181 for the 2017 pairs. With other random draws @siriusfreak got
40 for 16 September, which would print no tail at all. The decision log
said the 50-draw guard "changes no line". That is true of this seed
only.

On 12 September 2019 three whales held nearly fixed phase relations for
four to six dives. That date also has the worst skill, −0.36. The last
row shows why clustering alone proves little: a clustering of 0.83 was
matched or beaten by every rotation of that caller's record, because both
whales' cycles ran close to an hour. Two clocks of equal length look
locked at any offset until they drift.

## Counterexamples

- Phase made the forecast worse in 84 of 137 cases.
- Two dates have positive skill: +0.0005 on 2005 and +0.1281 on five
  cases from 16 September 2019, which is below the count floor.
- After A began a dive, B did not dive in the next minute in 196 of 207
  minutes.

## What this does not show

- No new encounter. All seven dates were scored for other forecasts, and
  T-339 had already shown me the gaps between dive starts for three of
  the pairs.
- The frozen test is inconclusive. It is not evidence that whales ignore
  each other's dive timing. Even a pull of 12 minutes per cycle would
  have passed unseen about three times in ten, and one that works only
  at some distances more easily still.
- The cases are not independent. 31 of the 137 share a cycle of B with
  another case, and all come from seven dates.
- The planted following control was added after scoring and covers one
  behavior: diving one to three minutes after the other whale. Its grid
  bound is 20% or 30% depending on a stratum the plan left open.
- The equal-date and six-date variants, the review sensitivity runs and
  every bound are post hoc. The 12-minute figure is not a usable bound.
- A shared date is not proximity. sw19_254a was tagged for a different
  experiment, 52 to 59 km from where the other two whales of its date
  were tagged the next morning.
- One row per minute. Dive starts are known to the minute.
- Distance and hearing were not measured. T-339 found one of these pairs
  more than 22 km apart at the moments it could bound.
- The source teams presume these whales were adult males on a
  high-latitude feeding ground. Nothing here concerns codas or family
  units.

## What would settle it

1. **More baseline cycles.** Roughly ten times the present number, or
   pairs recorded for several days without sonar sessions.
2. **Positions for both whales.** Coupling should depend on distance.
   Independent clocks should not.
3. **A score that survives rest periods.** Fix in advance how to treat a
   whale that stops diving, for example by forecasting only while both
   whales are in a run of regular dives, or by scoring each date
   separately. Pooled squared error let one date decide this test.
