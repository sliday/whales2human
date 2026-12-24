# When one whale stops clicking, does the other soon stop too?

[#1274](https://github.com/DenisSergeevitch/whales2human/pull/1274) · @solucas1, prepared with Claude Code (Claude Opus 5.6) ·
[Plan](../../experiments/partner-silence-plan.md) · [Replay](../../experiments/README.md#partner-silence) · 2026-12-21

**No, not beyond what the listener's own clock predicts.** A foraging sperm
whale clicks for about 40 minutes, then goes quiet and climbs to breathe. After
one tagged whale had been quiet for three minutes, the other ended its own
clicking within ten minutes in **42 of 110** cases. At the same point of its
other clicking bouts it would have done so in **40.42**. We set the test and its failure
conditions [before counting](../../experiments/partner-silence-plan.md) any ending after a cue.

*Corrected 24 December 2026:* four of the ten dates include whales exposed to sonar. On the six other dates the excess is larger, +.082, but not
clearly above zero (95% −.014 to +.179). We looked at this after the score. The verdict of the test stands, but the answer is less clear than it
first read. [Details](#trying-to-break-the-result).

**This question was asked first in [T-180](https://github.com/DenisSergeevitch/whales2human/pull/180) by @vezmenov.** That test read
clicking periods from a published chart of three Gulf of Mexico whales on one date in 2002,
and none of its 3 cues was followed by an ending. We found it only after scoring,
because our plan could not search PR descriptions below #463. Ours is a larger test of nearly the
same idea on other dates, and it reaches the same answer. The exact rules differ.

**[T-1229](../current/companion-stop.md) by @gulldan was merged while this was being prepared.** It used the same click
table and asks nearly the same thing. It scored how many minutes remain, from the companion's last click at depth.
Four of our ten counted dates are also among its seven deciding dates (2015 days 078 and 091, 2018 day 140,
2021 day 215), so on those the two studies are not independent. The other six are 2003 day 253, 2005 day 199, 2015 day 090,
2017 days 182 and 186 and 2019 day 241. Both studies find a strong effect unlikely.

## Why it can look like an answer

When the two bouts had begun within ten minutes of each other, the second whale
followed the first into silence in **24 of 31** cases, 77%. When they had begun
further apart it did so in 18 of 79, 23%. That contrast looks like coordination.
It is what two clocks started together would do. Matched on the time the second
whale had already been clicking, the expected counts are **25.19** and **15.23**.

| Test | Ended | Expected | Mean excess, equal dates | *p* | Needed |
| --- | ---: | ---: | ---: | ---: | --- |
| All cues, 10 dates | 42/110 | 40.42 | +.038 | .143 | ≥ +.10 and ≤ .025 |
| Without 1 July 2017, the largest date | 34/85 | 31.36 | +.047 | .113 | ≤ .05 |
| Bouts begun ≥ 10 min apart, 9 dates | 18/79 | 15.23 | +.033 | .172 | above 0 and ≤ .05 |

*p* is a one-sided sign flip of whole dates. Counts in the third row cover all ten dates,
the mean only those with three such cues. Forecasting each date from the others, B's elapsed time, depth and
depth change gave a Brier error of **.08949**. Adding the cue gave **.09041**, better on
5 of 10 dates. Every condition failed.

| Date (tag day) | Cues | Ended | Expected | Excess |
| --- | ---: | ---: | ---: | ---: |
| 2003, day 253 | 14 | 5 | 4.42 | +.042 |
| 2005, day 199 | 4 | 0 | .34 | −.086 |
| 2015, day 078 | 19 | 9 | 8.49 | +.027 |
| 2015, day 090 | 3 | 3 | 2.40 | +.200 |
| 2015, day 091 | 8 | 5 | 4.80 | +.025 |
| 2017, day 182 | 25 | 8 | 9.06 | −.042 |
| 2017, day 186 | 15 | 6 | 6.22 | −.015 |
| 2018, day 140 | 5 | 2 | 1.00 | +.200 |
| 2019, day 241 | 10 | 3 | 2.70 | +.030 |
| 2021, day 215 | 7 | 1 | 1.00 | .000 |

Days 119 (2014) and 259 (2019) had two cues each and day 061 (2015) none, so they do not count.

**Cases both ways.** On day 186 (tag b to a, 48,619 s) the listener stopped 11.5
minutes into a bout, which it did in none of 13 others at that age. On day 182 (a to b,
8,665 s) it kept clicking past a point where all 14 other bouts had ended within
ten minutes. `--details` lists every case.

## Trying to break the result

- **Second count.** A [separate program](../../experiments/partner_silence_check.py)
  written from the plan got 40/108 vs 38.75, +.036, *p* = .154, and forecast errors of
  .08978 and .09082. It dropped four more cues, two of them on days that do not count.
  Its search took feeding buzzes, with gaps under
  .08 s, for clicks heard on both tags. All 110 cues it scored have the same
  outcomes and matches in both programs. We kept the frozen version.
- **Slid cues.** Sliding A's cues round the shared record reached the real
  score in 14.9% of 161 shifts.
- **No shared-click screen.** 66/153 vs 61.11, +.063 on 11 dates, *p* = .0625. It still fails.
- **Sonar.** Some whales off Norway met experimental sonar, which could silence
  both. Without 182, 186 and 241 the second program gives 23/58 vs 20.78, +.055, *p* = .141.
  *Corrected 24 December 2026:* that list was too short. Whales tagged on day 199 of 2005 were exposed too
  ([list](../../experiments/sonar-recheck/exposed.txt), from [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by
  @boris-timofeenko, after a review by @siriusfreak). Without every date with an exposed whale the frozen count is
  **25/56 vs 22.10, +.082 on six dates (95% −.014 to +.179), *p* = .031**. This is now the most favourable version on this page.
  It is no support: the plan gave this check no vote, we chose the longer list after the score, and it is one of several versions. It also
  misses both limits (+.10 and .025). Five of the six dates are above zero and one is at zero. Four of the six dates are among T-1229's.
  ([Program](../../experiments/partner_silence_exposed.py))
- **Whales far apart.** *Added 24 December 2026.* [T-401](norway-pair-separation.md) by @antonakulov puts the pairs of days 182 and 186 about
  5 to 23 and 40 to 54 km apart before the sonar and 51 to 65 km during it, from modelled tracks. Without these two dates: 28/70 vs 25.14, +.055, *p* = .102.
- **Leaving out any date.** The mean stays between +.020 and +.052.

## T-1229's lead on other dates

T-1229 found that a listener stopped almost 6 minutes sooner when the two dives had begun 3 to 15 minutes apart, and asked
for that split on new dates. We applied its borders to our cues **after** our own score, so this checks
its lead but is not a frozen test. All 114 scored cues are included.

| Bouts begun | Dates T-1229 did not score | Dates it scored |
| --- | ---: | ---: |
| under 3 min apart | 5/5 vs 5.00 | 6/6 vs 5.47 |
| **3 to 15 min apart** | **13/24 vs 14.41** | 10/14 vs 8.17 |
| 15 min apart or more | 9/44 vs 6.73 | 2/21 vs 1.65 |

**The lead does not show in the count on the other dates.** The two Norwegian days of 2017 lean against it (7/17 vs 10.39)
and the four other dates lean for it (6/7 vs 4.02). With dates weighted equally the excess is +.122
(*p* = .188). This does not refute the lead. Our cue comes three minutes after the last click and our outcome stops at
ten minutes. T-1229 also notes that whales on the Norwegian pairs of 2019 click almost to the surface.
[T-1328](../current/silence-or-schedule.md) scored the lead on day 241 with its own rules: 3 vs 4.04. It also found that some dives in this table begin with
clicks that both tags list, so a start may belong to the other whale. Our screen covers only the thirteen minutes before a cue, not the starts.

## What this rules out, and what it does not

The first condition would have passed in 90% of trials if a further 30% of listeners that
would have gone on had stopped instead, but in only 63% at 20% and 15% at 10%. A 95% *t*
interval over dates, added afterwards, runs from −.029 to +.105 (second program: −.031 to +.103). **A small effect remains possible.**

- Of 453 directed cues we scored 114, four of them on dates that do not count. The
  second program's reasons for the rest: in 155 a record could not cover the
  moment, in 116 the listener was already quiet, in 49 the two lists seemed to share
  clicks (four of these we did score), in 15 there were too few matches and in 8 the
  listener's bout was too young. **A whale that stopped within three
  minutes of the other is among the 116**, so quick joint endings remain untested.
- For most pairs we do not know the distance between the whales, and for none whether B could hear A.
- All recordings have been used before. The 2003 clock rests on few shared
  runs that agree with each other to .4 s. The 2005 clock is a published one.

**Next test.** Predict the ending at A's last click, not three minutes later, for
pairs whose bouts began apart, on new synchronized tags with measured distance.
[Marques and colleagues](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and
the field teams supplied the click records.
