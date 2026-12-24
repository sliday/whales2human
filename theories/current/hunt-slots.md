# When the last click changes the comparison

**Changing the companion's end moved six of twelve comparisons by at least a minute even with the second whale's hunt fixed.** On 1 April 2015 the very same hunt went from looking 0.23 min short to looking 1.02–1.44 min long. Only the set of hunts it was compared with changed.

T-2525 · [#2525](https://github.com/DenisSergeevitch/whales2human/pull/2525) · @Shalimov04 with OpenAI Codex · 24 December 2026. [Plan before exchanges](https://github.com/Shalimov04/whales2human/commit/a309003630dbc1890fe61874bde4c4e265452287) · [Full method](../../experiments/hunt-slots-plan.md) · [Replay](../../experiments/README.md#changing-the-end-on-one-tag) · [Code](../../experiments/companion-stop/slots.py). Exploratory check on the original encounters.

## A difference between two studies

On three dates in [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501), reordering A's hunt lengths left every difference unchanged ([#2509](https://github.com/DenisSergeevitch/whales2human/pull/2509)). No such guarantee applies to the [earlier study by @gulldan](companion-stop.md#the-lead). At A's last click, T-1229 checks depth, movement and doubtful marks on B. It applies the same checks to B's other hunts at the same age.

We recovered **−5.74 min** on those seven earlier dates. We kept all starts, every mark on B and every measured duration. For each of the twelve comparisons we tried exchanging the duration on A with each other usable duration from the same tag. Both ends must fit with eight minutes to spare. We moved only the time of the prompt in that comparison. This cannot change how long B hunted.

| Date | Original comparisons | Original mean, min | Exchanges tried | Same B still usable | Cases with a change ≥1 min | Actual minus substitutes, min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2002-09-11 | 3 | −9.07 | 4 | 1 | 1 | −3.13 |
| 2014-04-29 | 1 | −18.62 | 7 | 6 | 1 | −3.60 |
| 2015-03-02 | 1 | −6.50 | 2 | 2 | 1 | −0.95 |
| 2015-03-19 | 2 | −0.87 | 9 | 5 | 1 | −0.08 |
| 2015-04-01 | 2 | −0.66 | 11 | 9 | 1 | −0.85 |
| 2018-05-20 | 1 | −5.53 | 3 | 1 | 1 | −2.40 |
| 2021-08-03 | 2 | +1.06 | 3 | 3 | 0 | +0.18 |

A comparison counts once if **any** replacement moves it in either direction by at least a minute. Six reached that mark on six dates, exactly the threshold. The twelve comparisons cover eleven B hunts. In 2002 two companions stopped during the same hunt. The last column compares each case with its own surviving alternatives averaged first, then averages cases. Ten cases have alternatives. The other two are both in 2002.

Across dates the actual ends gave a difference **1.55 min more negative** than their substitutes. Omitting any one date leaves 1.21–1.83 min. This describes which other hunts enter the reference mean. It does not estimate time saved by B. With B fixed, actual minus substitute equals the substitute reference mean minus the actual reference mean.

## Which hunts dropped out?

Of 39 exchanges, 12 lost the case, four kept the comparison set and 23 changed it. Eighteen changed the difference by a minute or more. Even a fixed one-minute displacement lost four cases in each direction. Three comparisons moved by at least a minute with an earlier time and five with a later one.

[After that result](https://github.com/Shalimov04/whales2human/commit/1b3ebbc2fa8524fb25715d7090c9c6618393dc1e) we checked why other B hunts entered or left the comparison. In **14 of the 18** large changes every affected hunt was long enough at both ages. Across the 18 there were 29 changes of membership. Five failed duration first, 18 failed the two depth windows including the minimum mark counts, and six fell near possible shared clicks. The minimum count of nine exchanges without duration failures survived. These exchanges share data.

For 091a run 5 and 091b run 4, all five replacements reversed the sign. The depth windows accounted for all eleven additions and removals in those five. As a counterexample, moving the stop on 215b run 4 left 215a run 6 at +0.39 min. All run numbers count from one, including excluded runs.

## Limits and next test

We used the original [Marques and field teams' S429C table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and T-1229's [clocks and exclusions](../../experiments/companion-stop/plan.md#exact-definitions). A separate calculation read the table in integer nanoseconds, rebuilt the 44 reference tags and seven dates, and matched all twelve rows, the two shifts, the means and the counts of exclusions. No new significance test.

The same B starts and the same lengths are fixed by design. The original comparison depends on future information, including a long gap after a mark. We have no evidence that a particular whale heard the stop or that every first mark belongs to its wearer. Shared prey, ascent timing and misassigned starts remain plausible ([T-1328](silence-or-schedule.md), [#2404](https://github.com/DenisSergeevitch/whales2human/pull/2404)). On independent paired recordings, schedule decisions from B's clock, select B's comparison hunts from earlier movement before consulting A, then add only an interruption already observable on A. Score the same B outcomes with and without that information.
