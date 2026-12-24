# Plan: off Norway, are the clicks further apart when the nose points down?

Written on 2026-12-23 by an AI coding agent under the direction of @boris-timofeenko, before the gap was set against the pitch for any whale off Norway.

**Question.** The gap between usual clicks waits for the echo, so it tells how far a sperm whale listens. Off Dominica the gap at the bottom of a dive was 9.4% shorter with the nose straight up than level (11.8 to 6.9%, 21 of 22 tags), and longer with the nose down ([#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908)). That was seen by the way, with no plan. [Hartvig (2011)](https://hdl.handle.net/10023/3139) mentions slight signs of longer gaps with the nose down in a first look at tags from several seas, without numbers. If whales listen farther down than up everywhere, it is a rule of how they search.

**Foretold:** the same sign off Norway, in males: the gap shortens as the nose goes up.

**Data.** Trains of usual clicks in S299R marked `BP`, before any sonar, of 8 clicks or more with a median gap of 0.25 to 3 s, starting and ending below 70% of the greatest depth of the dive. Pitch is the mean over the train and comes from the tag on all whales (the heading, which is wrong on eight tags, is not used). Dives with 5 such trains, tags with 40: 2,248 trains, 11 tags, 10 dates.

**Score.** Within dives, the log of the gap on the sine of the pitch. Taken out: depth and place in the dive, straight and squared, and chases right before and after. The sine goes from 0 for level to 1 for straight up, so the slope is the change from level to straight up. Mean over dates.

**Vote:** below zero with one-sided p < .025 both with the gaps of each dive moved round and by sign flips over dates.

**Rivals.** A whale points down at the start of the bottom and up at its end, and gaps drift through a dive. Place is taken out for that. A whale near the sea floor hears its echo, and the nose down makes it stronger. That is no rival but one of the reasons that could make the rule.

**Power, before the score:** a change of 9%, as off Dominica, is found in 89% of made-up sets, 5% in 38%. False alarms were 6% in 300 sets where 2.5% are due, so the limit is loose, and the second p over dates guards against it.

**Second program.** No shared code: pairs of trains of one dive close in depth and time, pitch apart by 15 degrees or more: how often has the one that points lower the longer gap?

---

**Note of 2026-12-23, after the score,** asked for by @YevgeniyMovsesov. What the plan left open is so in the program frozen with it. A dive ends where more than 300 s pass from the end of one row to the start of the next. Its greatest depth is the largest `depth_last` over all rows of the dive, chases and sonar periods too. `depth_first` is not used for it. A chase right before or after is a neighbouring row with another label than `RC`. Place in the dive runs from 0 at the start of the first row below 70% of that depth to 1 at the start of the last such row, and depth is the mean of `depth_first` and `depth_last`. Rows with `Focal` false are kept. A tag weighs within its date as the square root of its trains, and dates weigh alike. Rows without a depth are kept when the record is cut into dives and left out as trains.

**Note of 2026-12-24, after the score.** `BP` rows are not all from before sonar. With each tag cut at its first row of sonar (`before_sonar.py` of #2002) the same programs give `results/before-sonar.txt`.
