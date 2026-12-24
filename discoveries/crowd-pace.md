# T-2564 · Where more sperm whales hunt they click faster off Virginia to Florida, less surely in the Gulf of Mexico

A hunting sperm whale clicks about twice a second. **In the Gulf of Mexico it leaves about 2.3% less time between clicks for each doubling of the whales around it** (1.2 to 3.6%). A whale with no other in earshot clicks every 0.48 s, one among eleven or more every 0.46 s. Off Virginia to Florida it is 2.6% (1.3 to 4.0%). At the entrance of the Gulf of Maine, where mostly large males are heard, there is nothing of the kind.

**Corrected on 2026-12-24.** The test planned beforehand held in both seas, with 3.2% in the Gulf of Mexico. Later we found that some of the "whales" there were chance rhythms in the clicks of dolphins, above all among those heard alone. Without them the effect is smaller, and **the check on whales heard alone no longer holds**. So the Gulf of Mexico is less sure than we wrote. Off Virginia to Florida nothing changes.

**Corrected again on the same day.** Off Virginia to Florida the direction was not new to us. We had [reported before](shared-pace.md) that whales with no other in the recording click 7 to 8% more slowly there, and the plan did not say so. Without the recorders on which that was seen the effect stays, -2.3% (-4.6 to -0.6).

**We do not think that whales speed up when company comes.** Among whales of one day little of it is left. So it is more a matter of which days and which whales: large slow males often hunt alone, and days with many whales are fast days.

Owner @abarsegov, with a Claude Code agent. Continues [the pace of the hour](pace-of-the-hour.md).

![Left: against whales with none around, the interval between clicks is 7 to 9% shorter with four others or more in the Gulf of Mexico, 4 to 5% in any company off Virginia to Florida, and no shorter at the Northeast Channel. Right: compared within one day, less than 1% for each doubling is left in the Gulf of Mexico and off Virginia to Florida.](../experiments/crowd-pace/crowd.png)

## The planned test

The [plan](../experiments/crowd-pace/plan.md) (6fe98f8789, its message reads "x" by mistake) was public before the score. It was shaped with 355 whales of the Gulf of Mexico, where we had seen -3.3%.

| Interval for each doubling | As planned | Whales, days | We expected | | Only even tracks, after the score |
| --- | --- | --- | --- | --- | --- |
| **Gulf of Mexico, new hours, main test** | **-3.2% (-4.5 to -2.1)** | 1,010 on 99 | held | **held** | **-2.3% (-3.6 to -1.2)**, 923 whales |
| The same, whales with nobody else at the same time | **-5.1% (-8.2 to -2.1)** | 199 on 91 | held | **held** | **-2.8% (-5.9 to 0.2)**, 127 whales |
| Off Virginia to Florida | **-2.3% (-3.6 to -1.2)** | 8,459 on 714 | not held | **held** | -2.6% (-4.0 to -1.3), 7,193 whales |
| Northeast Channel, entrance of the Gulf of Maine | +0.2% (-1.5 to 2.1) | 4,992 on 437 | not held | not confirmed | +0.6% (-1.4 to 2.7), 3,751 whales |
| Inside the Gulf of Maine | -0.9% (-7.3 to 5.0) | 1,885 on 280 | not held | not confirmed | -1.6% (-7.8 to 4.4), 1,829 whales |

**The last column** leaves out tracks in which one interval differs from the next by 10% or more ([output](../experiments/crowd-pace/even.txt)). A sperm whale differs by about 3%, clicks at random by 17%. A question of @solucas1 [in #2560](https://github.com/DenisSergeevitch/whales2human/pull/2560#issuecomment-8032806941) led us to it. The main test had two conditions. With only even tracks the first holds and the second just misses. Limits of 6, 8 and 12% say the same, with 15% both hold. In the Gulf of Mexico the whales heard alone fall from 199 to 127, the others only from 811 to 796. For 1,241 whales of the Northeast Channel the clicks were not at hand.

**What had been seen off Virginia to Florida.** Six recorders of 2018 to 2020 had already shown slower clicks of lone whales while we [developed the shared pace](../experiments/adeon/pace-plan.md). They hold 5,013 of the 8,459 whales. For 14 more recorders the direction stood in outputs we had published before this plan, though small and not remarked on: the middle interval of all whales against that of whales with company is 0.56 and 0.55 s, 0.56 and 0.51 s ([lines 2 and 14](../experiments/adeon/pace-test.txt)) and 0.68 and 0.66 s ([line 2](../experiments/adeon/pace-test-3.txt)). Only the 189 whales of the other two recorders are in neither. So this row is no first test of the direction, and "not held" in it was a poor guess of ours, which makes the result no stronger. The rows below show that the six recorders do not carry the result. **They are no check on unseen data.** Left out after the score, at 98.33% ([output](../experiments/crowd-pace/seen-before.txt)):

| Off Virginia to Florida | All tracks | Only even tracks |
| --- | --- | --- |
| Without those six recorders | **-2.3% (-4.6 to -0.6)**, 3,446 whales on 330 days | -2.9% (-5.2 to -1.2), 2,783 whales |
| Also without the two recorders of our first look at paces there | -2.3% (-4.6 to -0.5), 3,257 whales on 285 days | -2.8% (-5.2 to -1.0), 2,612 whales |

@DenisSergeevitch [found this](https://github.com/DenisSergeevitch/whales2human/pull/2564#pullrequestreview-6499775477).

The last three rows of the first table have 98.33% intervals. In the Gulf of Mexico the others are whales heard within half an hour, elsewhere those in the same recording. The second row is there because a program can mix up the clicks of two whales, which shortens the interval. A whale heard alone, with others only before or after it, cannot be mixed up.

Off California [the same was seen](https://github.com/DenisSergeevitch/whales2human/pull/1979) after another test: companies of four or more clicked every 0.50 s, one to three whales every 0.63 s.

## What it says about listening

**Nothing speaks for it.** After the score ([output](../experiments/crowd-pace/after.txt)). All numbers from here on are with all tracks, unless they say "even":

- **Same day:** against other whales of the same day it is -1.1% (-2.5 to -0.2) in the Gulf of Mexico and -0.3% (-1.0 to 0.2) off the coast. Even tracks: -0.7% (-1.5 to 0.0) and -0.4% (-1.1 to 0.3).
- **Large males:** they click slowly and are often alone. Without intervals above 0.8 s the coast has -1.0% (-1.8 to -0.2) left, the Gulf of Mexico -2.4% (-3.5 to -1.6), even tracks -1.6% (-2.6 to -0.6).
- **[The same male alone and in company](https://github.com/DenisSergeevitch/whales2human/pull/2389)** clicked alike at the entrance of the Gulf of Maine.

**It does not explain why whales of one hour click alike.** With the number of whales taken out, whales heard at once in the Gulf of Mexico are alike by +0.49 (0.31 to 0.65), against +0.52 before. As a forecast, the number of whales takes 8% off the squared error of a whale's pace.

## Tried to break it

- **Noise.** A noisy hour hides whales and clicks. With the noise in six bands held fixed -3.1%, with lost clicks, loudness and noise -3.7%. Off the coast -2.6%.
- **Fast whales are easier to count.** True, and it adds to the effect. We [slowed the clicks down](../experiments/crowd-pace/thin.txt) and lost 0.5 to 0.7% of the whales for each 1%. Put right, -2.8% (-4.0 to -1.7) is left. When clicks are left out at random the loss is up to 1.9%, and then -1.7% (-2.7 to -0.7) is left.
- **Season and hour.** With a curve for the season -2.8%, for the hour of the day -3.0%. Off the coast, against whales of the same 30 days, -1.5% (-2.4 to -0.7).
- **Mixed-up clicks.** Whales far from any other in angle -3.1% (-5.2 to -1.1). With only even tracks -1.2% (-3.0 to 0.7), so this check no longer helps us.
- **One place?** The two arrays of 2019 to 2020 alone are not sure: -5.3% (-8.0 to 9.0) and -6.8% (-17.0 to 0.9). Off the coast Blake Escarpment, Hatteras and the Virginia Canyons show it. Jacksonville, Savannah Deep and Wilmington are not sure.
- **Recount.** A [second program](../experiments/crowd-pace/recount.py) that shares no code gives the same five results. It is by the same agent.

## Weak points

- The paces of all these whales had been used for other questions. Off Virginia to Florida slower clicks of lone whales had been reported on six of the 22 recorders and could be seen in published outputs of 14 others, see above. In the Gulf of Mexico this had been done with the first files only. For the two places of the Gulf of Maine we find no record of it. For the Atlantic we had also seen that the number of whales hardly changes how alike two whales are.
- The two rows of the Gulf of Maine rest on paces from [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022), [#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233) and [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273), which are not part of this pull request.
- The new hours of 2018 lie between the first ones, partly with the same groups. **27 of the 52 test days of that season are days of the first files too, with 64% of its whales.** Added after the score, without those dates: -4.1% (-6.0 to -2.9), 449 whales on 72 days, and -6.5% (-10.8 to -2.1) for the 124 with nobody else at the same time ([output](../experiments/crowd-pace/shared-days.txt)). Even tracks: -2.8% (-4.9 to -1.4), 374 whales, and -4.8% (-11.4 to 0.7) for 59. So the shared dates do not carry the result. @DenisSergeevitch asked for this and found the same.
- Off the coast it is no steady rise: one companion makes as much difference as eight.
- **Mixed-up clicks are not ruled out in the Gulf of Mexico.** The two checks against them, whales heard alone and whales far from others in angle, are open with only even tracks.
- **Off Virginia to Florida we do not know what the uneven tracks are.** Dolphins were shown for the Gulf of Mexico only. Off the coast the uneven share grows with company, from 8% of the whales alone to 27% of those with five others or more. Clicks of several whales mixed up would do that. Only even tracks still give -2.6%, but a mix that happens to be even stays in. @DenisSergeevitch saw this.
- "Whales around" means whales we heard. One whale can be counted twice when it dives again.
- Nobody was seen. Which whales are large males is a guess from their slow clicks.

**What would refute it:** a season in the Gulf of Mexico with 200 whales or more in which the interval does not fall with the number of whales, or tagged whales whose size explains all of it.

[Commands](../experiments/README.md#clicks-and-company) · Sources: [S1812G](../SOURCES.md#s1812g-gulf-receivers), [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../SOURCES.md#s-aeon-aeon-recordings)
