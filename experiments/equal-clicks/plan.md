# Plan: does every sperm whale, small or large, click the same number of times in a hunt?

Written on 2026-12-23 by an AI coding agent under the direction of @boris-timofeenko, before any hunt was set against the length of a whale.

**Question.** A small mammal has a fast heart and a short life, a large one a slow heart and a long life, and the number of beats comes out about the same. A large sperm whale clicks more slowly than a small one, and it can stay down longer. Do the two cancel, so that a hunt holds the same number of clicks at any size?

**Known.** The authors of the table report that the click rate falls and the gap between clicks grows with the length of the whale ([supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)). They say nothing on the number of clicks in a hunt in the parts we read. Larger divers of other kinds stay down longer. In [#1926](https://github.com/DenisSergeevitch/whales2human/pull/1926) we found that a whale does not end its hunt after a strict number of clicks. That was within one whale. This is between whales, and the answer may differ.

**Already seen.** For all tags together a hunt lasts 36 min and holds 4,239 clicks in the median. The lengths by place: Norway and Kaikoura hold the large whales, 11 to 16 m, the other places mostly whales of 8 to 11 m. No duration, count or gap was looked at by place or by length.

**Data.** Click times and depths of S429C, only tags in its list of tags used (without sonar, [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). Lengths by Gordon's formula from the pulses inside the click, in the file `ACCURATE_spermwhale_sizefromIPIs.xlsx` of the same authors. The file has no license. Only summaries are published.

**Measure.** Hunts as in #1926: clicking without a silence of 5 minutes, at least 600 clicks, deeper than 200 m, first and last hunt of the record left out. Tags with 2 hunts or more. One row for each tag: the medians of the logarithms of the duration, the number of clicks and the gap. Slopes of the three on the logarithm of the length, each tag the same weight. Time is number times gap, so the slope of the time is about the slope of the number plus that of the gap.

**Vote.** 95% intervals with dates drawn anew.

- **Same number:** the gap grows with length (interval above 0), the time grows (interval above 0), and the interval of the number holds 0 and lies within −0.5 to +0.5.
- **Same time:** the gap grows, the interval of the time holds 0 and lies within −0.5 to +0.5, and the number falls (interval below 0).
- Anything else is undecided or a third case, and is said as it is.

**Rivals.** Length goes with the sea, the sex and the depth of the prey. So beside the vote: the same with the place taken out, and with the depth of the hunts taken out. Without agreement in sign within places nothing is said about size as the cause.

**Second program.** No shared code: hunts found from the depth and the clicks, ranks (Spearman) of number, time and gap with length.

**Power** is worked out before the score with the lengths dealt anew among the tags and slopes planted, and saved in a commit before it.

**Power and a change of the rule, both before the score.** 44 tags on 35 dates have a length and enough hunts. With the limit of 0.5 "same number" could never have been reached (`results/planted-first-rule.txt`): the interval of the number is about 1.3 wide. So the limit is 1 in both rules, in place of 0.5. Then, if gap and time both grow with the length (power 1), "same number" is found in 73% of made-up sets and "same time" in none. If only the gap grows, "same time" is found in 79% and "same number" in 1%. If the time grows half as fast as the gap the test mostly says "neither" (`results/planted.txt`). A pass therefore means that the number changes less than in proportion to the length, and no more.
