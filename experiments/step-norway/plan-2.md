# Second plan: off Norway, does the turning follow the speed of swimming?

Written on 2026-12-23 after the first score of this folder and before any turning of these whales was set against a speed. Owner @boris-timofeenko, written by an AI coding agent.

**Question.** A whale that keeps its nose on one thing at rest while it swims past turns faster when it swims faster, slope +1 of the logarithms. So does a whale on a path of a fixed curve. If neither makes the tie of turning and clicks, the slope is near 0. Off Dominica it was −0.23 ([#1990](https://github.com/DenisSergeevitch/whales2human/pull/1990)), so we foretell the same here: **near 0 or below, and not +1.**

**Data.** The trains of the first plan with a mean pitch of more than 20 degrees up or down and a length of 10 s or more. Speed is the change of depth over the length of the train and the sine of the mean pitch, between 0.3 and 5 m/s. Dives with 4 such trains, tags with 20: 498 trains, 8 tags, 7 dates, median speed 1.55 m/s, scatter within dives 17%.

**Score.** Slope of log(turn + 3 degrees) on the log of the speed in one fit with the gap, within dives. Taken out: time between the headings, depth and its square, time in the record, chases next to the train, mean pitch with sign, size and square.

**Vote.** We set the score against made-up sets with a slope of 1 and of 0 (turns of each dive moved round). The speed is not known without error. We cannot measure the error here, so the vote is taken for a speed that is right (trust 1) and for one of which only 0.7 of the scatter is true.

- p < .025 for a slope of 1 under both: the turning does not follow the speed. A gaze on a thing at rest and a curved path are out here too.
- p < .025 for a slope of 0 under both: the turning follows the speed.
- Else undecided.

**Power:** a true slope of 0 is told from 1 in 99% of made-up sets with trust 1 and in 88% with trust 0.7. A first form of this rule used intervals over dates. With 7 dates they gave false alarms in 16%, so it was dropped before the score.

**Second program:** `speed_check.py`, pairs of trains of one dive with like pitch, depth, time and gap, and speeds that differ by 10% or more.
