# T-2061 · Does a hunting whale swim toward the depth where its companion has just buzzed?

**Not supported, not even in minutes when sound is known to have passed between the whales.** A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. We asked if another tagged whale,
hunting at a different depth, heads for that depth in the minute after the buzz.

- **First four dates.** After 823 buzzes the listener moved 1.26 m further toward the buzzer's depth than after falsely placed ones (95%: −0.87 to +3.38 m), **p = .12**. The numbers leaned toward the buzz.
- **Three other dates, same rule, planned after that.** After 484 buzzes it moved **1.74 m the other way** (−4.19 to +0.75 m), **p = .92**.
- **All seven together:** 1,307 buzzes, +0.15 m (−1.47 to +1.76 m), p = .43. A mean pull of two metres in the first minute is unlikely on these dates.
- **In earshot.** For two pairs both tags hold the same clicks in some minutes, so one whale's sound reached the other. After 187 buzzes in those minutes the listener moved 2.54 m the other way (−7.50 to +2.40 m), **p = .83**. The first lean came from the rest of the time.

@kateryna-che · [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061). Claude through Claude Code chose the question, wrote both programs and tried to break the result.
Plans, each pushed before its score: [first](../../experiments/towards-buzz/plan.md) (`e4edf59d7`), [second](../../experiments/towards-buzz/other-dates-plan.md) (`c890675e3`), [third](../../experiments/towards-buzz/heard-plan.md) (`616383d40`) · output: [first](../../experiments/towards-buzz/output.txt), [second](../../experiments/towards-buzz/other-dates-output.txt), [third](../../experiments/towards-buzz/heard-output.txt) · [replay](../../experiments/README.md#towards-a-buzz).
Exploratory: every date was used in this project before. Parent: [T01](../current/dive-intention.md).

## Why ask again

[T-1088](buzz-depth-pull.md), [#347](buzz-turnback.md) and [#1038](buzz-time-direction.md) found no such pull off Norway. Their records come by the minute, so the
forecast began at least 30 s after the buzz, mostly 66 to 114 s. A quick answer could have been missed. Click times ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales))
let us start 5 s after the buzz and add the Mediterranean, Dominica and the Azores.

## The first four dates

Each listener's own forecast from its last minute, its depth and the age of its hunt is taken off first. Chance comes from moving each sender's buzzes along the shared hunting time.

| Dates | Buzzes | Toward the buzz, m | 95% | p | Minute before, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All four, which decided** | 823 | **+1.26** | −0.87 to +3.38 | **.12** | −0.63 |
| 2003-09-10 Mediterranean, three whales | 254 | +1.90 | −1.21 to +5.12 | .12 | −2.09 |
| 2018-05-20 Dominica | 186 | +3.00 | −0.57 to +6.46 | .06 | +0.71 |
| 2019-08-29 Norway | 366 | +0.20 | −3.54 to +3.80 | .46 | −0.72 |
| 2021-08-03 Azores | 17 | −2.83 | −17.37 to +10.91 | .65 | +8.21 |
| Far pair, 40 to 54 km apart, cannot hear | 79 | +1.98 | −2.37 to +6.43 | .19 | +2.87 |

Two of the three planned conditions failed: p, and beating the minute before. The third held: the score stays above chance without any one date (+0.75 to +2.15 m).

Planned variants: next 30 s +0.62 m (p .11), next 120 s +3.18 m (p .07), a start 15 s after the buzz +0.79 m (p .24), depths 150 m or more apart +2.84 m (p .07),
30 to 150 m apart +0.53 m (p .33), a listener not buzzing itself +0.62 m (p .29).

The test would have found a pull of 4 m in 78% of made-up worlds and one of 6 m in 98%.

## What leaned the other way

- **Without the Norwegian date** the score is +2.15 m, p .040, and beats the minute before with p .044. One of four such rows, not corrected.
- **Three of twelve directions** have p under .05: sw18_140b buzzes and 140a moves +7.58 m (p .010), sw03_253c and 253a +7.24 m (p .016), sw03_253b and 253a +5.97 m (p .047).
  Turned round, none does: −1.75, +3.66 and +0.53 m.
- **It hangs on one or two listeners.** Without 18_140a the whole score falls to +0.46 m (p .35), without 03_253a to +0.63 m (p .29).
- **The far pair scores +1.98 m**, more than the near ones together, and those whales could not hear each other's buzzes. A lean of this size needs no hearing.

- Norwegian whales of 2019 carried tags in a sonar experiment. Only their minutes without sonar are used. The other three dates had no sonar.

## The lean on other dates

The [second plan](../../experiments/towards-buzz/other-dates-plan.md) names three more Norwegian dates and changes nothing else. It also corrects the first plan, which said no other clocks were known.
They can be recovered: depths in the click table fit the UTC depths of the minute tables to 1 or 2 cm, except on sw05_199c, where they differ by 8 m.

| Dates | Buzzes | Toward the buzz, m | 95% | p | Minute before, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Three other dates, which decide** | 484 | **−1.74** | −4.19 to +0.75 | **.92** | +0.56 |
| 2005-07-18, sw05_199c buzzes, 199b moves | 34 | −2.20 | −12.32 to +6.11 | .65 | −0.67 |
| 2019-09-12, sw19_255b and c | 239 | −0.39 | −3.74 to +3.06 | .60 | 0.00 |
| 2019-09-16, sw19_259a and b | 211 | −3.10 | −6.77 to +0.43 | .96 | +1.38 |
| All seven dates, does not decide | 1,307 | +0.15 | −1.47 to +1.76 | .43 | −0.20 |

All three planned conditions failed. Every planned variant is below zero (−0.64 to −2.67 m), and so are four of five directions.
A pull of 2.1 m, the size of the lean, would have been found here in half of all worlds, 3.1 m in 80%.

**These pairs may have been too far apart to hear a buzz.** 255b and c were at least 5.3 km apart later that day, 259a and b were tagged 4.8 km apart, and for 199b and c nothing is known.
So this set speaks against the lean as a general rule, less against a response between close whales. The one Norwegian pair known to have been close, sw19_241a/b, gave +0.20 m on 366 buzzes.
The same minutes were scored by the minute in earlier work here, so they are not new recordings.

After the score, one side check stopped on a listener whose list holds no buzz. That was repaired in `other_dates.py` and the total over seven dates added. The score and the plan output came out the same to the last digit.

## Minutes when sound passed

The [third plan](../../experiments/towards-buzz/heard-plan.md) asks the same within 5 min of a run of usual clicks that both lists hold. sw19_241a/b share 4,638 such clicks, at most 10 at a wrong clock.
sw18_140a/b share 404 against 40 and only just qualify. No other pair does.

| Minutes | Buzzes | Toward the buzz, m | 95% | p |
| --- | ---: | ---: | ---: | ---: |
| **Sound known to pass, decides** | 187 | **−2.54** | −7.50 to +2.40 | **.83** |
| 2019-08-29 Norway, 241a/b | 164 | −3.79 | −9.13 to +1.48 | .91 |
| 2018-05-20 Dominica, 140a/b | 23 | +6.24 | −3.35 to +16.12 | .11 |
| The rest of the time, same pairs | 365 | +2.85 | | .035 |
| **First less the rest, decides** | | **−5.39** | −11.31 to +0.35 | **.97** |

A listener that goes toward what it hears should do so more in those minutes. The numbers lean the opposite way. With 2 or 10 min in place of 5 the difference is −2.21 and −2.53 m, over 30 and 120 s −2.90 and −4.95 m.

- **This is mostly one pair on one day,** and a pull below about 4 m would be missed in half of all worlds.
- **One direction carries the difference.** After 241b's buzzes in those minutes 241a moved 9.92 m *away* from their depth. We looked at four directions and had not predicted this, so it is no finding.
- **140a/b lean toward the buzz in both kinds of minutes,** and just as much in the minute before (+8.44 m).
- A second count from the plan gives −2.47 m and p .836, and −5.31 m and p .962 for the difference.
- Usual clicks are louder than buzzes. A minute in which they passed does not prove that a buzz did.

## After review, 23 December 2026

- **False buzzes at the surface do not touch this test.** @sergey-nechaev [found](https://github.com/DenisSergeevitch/whales2human/pull/2066) that many listed "buzzes" of sw19_255c and some of sw19_259b begin above 10 m. Here the sender must be at 200 m or deeper, so none of them could count. Leaving out all that begin above 100 m gives the same 823 and 484 cases and the same means ([surface.py](../../experiments/towards-buzz/surface.py), [output](../../experiments/towards-buzz/surface-output.txt)).
- **Recounted from the plan's text.** @YevgeniyMovsesov wrote a program without reading ours, for the first plan without Norway: the same 457 cases in all ten directions, +2.14 m and p .038 (ours +2.15 and .040). The other parts were not recounted.
- **A reading the plan leaves open,** noted there: "from 70 s after both lists have begun" is taken for each pair, not for all tags of a date.

## Trying to break the first "no"

Chosen after the first score, in [after.py](../../experiments/towards-buzz/after.py).

- **Forecast learned from the listener's other hunts only.** The planned one had seen the tested minutes. This gives +1.58 m, p .070.
- **Other limits for a buzz.** Gaps under 0.05 s: +1.85 m, p .069. Under 0.2 s: +1.63 m, p .052, and .050 against the minute before. The closest any variant with all dates comes.
- **Clocks.** Moving each later tag by −20 s changes little (+1.24 m). By +20 s leaves +0.16 m. The clocks rest on earlier work here, not on this test.
- **Recount.** [recount.py](../../experiments/towards-buzz/recount.py), written from the plan before the score was seen, shares no code with the scorer. Same 823 buzzes, +1.26 m, p .124. On the other dates the same 484 buzzes, −1.69 m, p .917. The same agent wrote both. The recount takes the recovered clocks as given, so it does not check them. The fit to 1 or 2 cm does.

## What this does not say

- **Nobody measured that a buzz itself reached the listener.** Buzzes are fainter than usual clicks. Whales may ignore the news or may not hear it.
- Depth is one direction of three. A whale could swim toward a buzz without changing depth.
- The buzzes are not independent trials: 14 listeners on seven dates, and three whales of 2003 share the same hours. The random steps keep the rhythm of each pair, but do not turn seven dates into more.
- A buzz is an attempt, not a catch.

## What would settle it

**The click lists cannot tell us if a buzz was heard.** After the scores we looked for the same ten fast gaps on both lists of a pair ([both_lists.py](../../experiments/towards-buzz/both_lists.py), [output](../../experiments/towards-buzz/both-lists-output.txt)). 241a/b, who share thousands of usual clicks, have 5 such stretches at the true clock and 8 to 12 at wrong ones. No pair stands clearly above its wrong clocks. The lists may simply leave out another whale's buzzes.

So it takes the sound itself, with a companion's buzz marked **as received** on the listener's tag. Then the same score for heard and unheard buzzes of one companion.
More pairs at an unknown distance would not help.
