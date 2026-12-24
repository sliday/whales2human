# Method, in words. Write your own program from this text.

Inputs in this folder: `clall.txt` (space separated: row number, `sss` = seconds since the tag's own start, `tag`, `z` = depth in m; about 7.5 million clicks) and `ListOfTagsUsed.txt` (tags, places, years). Use only the 118 tags of the second file.

**Cleaning.** Drop rows without a depth. sw14_106a: drop clicks after 30,625 s. sw02_254a, b, c: keep only clicks from 15:20 local time on; the tags started at 11:09:24, 10:28:51 and 10:34:15 local time. Sort the clicks of a tag and drop repeated times.

**Hunt.** A run of 200 clicks or more with no silence above 300 s.

**Minutes.** Count minutes from the first click of the hunt and skip the first five. A gap is the time from the click before; it counts if it is above 0.3 s and below 2 s and the later click is deeper than 150 m. The minute of a gap is that of its later click. A minute with 15 such gaps or more gives the log of its middle gap (median) and the log of the middle depth of the same later clicks. Its time is the start of the hunt plus 60 s times the minute.

**Pace at equal depth.** Over all minutes of all 118 tags fit log gap = a level for each tag + b (x - 6) + c (x - 6)^2, where x is the log depth. Take b (x - 6) + c (x - 6)^2 away from the log gap (the level stays in). Only hunts with ten such minutes or more are used afterwards. The pace of a hunt is the mean over its minutes.

**Pairs.** Put the tags on one clock by adding these seconds:

- Set A: pm10_222a 0, pm10_222b 960 / pm10_228a 0, pm10_228b 6600 / sw03_253a 0, sw03_253b 582.55, sw03_253c 2363.91 / sw14_106a 0, sw14_106b 12898 / sw14_114a 0, sw14_114b 4286 / sw15_100a 0, sw15_100b 2751
- Set B: sw14_119a 0, sw14_119b 1870.17 / sw15_061b 0, sw15_061c 3833.84 / sw15_078a 0, sw15_078b 1224.22, sw15_078c 2466.84 / sw15_078c 2466.84, sw15_078d 3053.39 / sw15_090a 0, sw15_090b 1449.72 / sw15_091a 0, sw15_091b 2011.47 / sw18_140a 0, sw18_140b 2093.46 / sw21_215a 0, sw21_215b 13570.05 / sw02_254a 40164, sw02_254b 37731, sw02_254c 38055

Between slashes is one group; every two tags of a group are a pair. The span of a hunt runs from the time of its first counted minute to that of its last. Two hunts, one of each whale, belong together if their spans share 300 s or more. A pair needs four such couples of hunts or more. A hunt may stand in more than one couple.

**Score.** For each pair the correlation of the two paces over its couples. The score is the mean of these correlations, each weighing its couples less one.

**Chance: strangers.** For a pair with n couples, take one of the two whales and replace the other by a whale of another day (any of the 118 tags with hunts, not of the day of this pair): n of its hunts in a row, in their own order, set against the couples of the kept whale in order of time. All such runs of all such whales are equally likely. Half of the draws keep the first whale of every pair, half the second. Score each draw in the same way, 5,000 draws or more. One-sided p = (1 + draws at or above the real score) / (1 + draws).

**Report for each set:** the pairs with their number of couples and their correlations, the score, p, the mean and the 95% point of the strangers.
