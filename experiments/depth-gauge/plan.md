# Plan: does the tempo of one and the same call change with the depth of the caller?

Written on 2026-12-23 by an AI coding agent under the direction of @boris-timofeenko, before the length of any call was set against depth within a dive.

**Question.** Off Dominica the type 5R1 belongs to the way down ([#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947)). A whale makes some eight of them in a dive, from about 60 to 250 m. If each came a little faster or slower than the one before as the caller sinks, a listener could hear how deep the caller is. The pressure on the air in the nose would be one cause.

**Already seen.** Which types are made where. That 5R1 as a whole is short (0.33 s) and 1+1+3 long (1.14 s). The page on [ship noise](../../theories/current/ship-noise-vowel-audit.md) gives lengths of 1+1+3 above and below 25 m pooled over whales, with no clear difference. We have not looked at any length within a dive.

**Data.** Calls of tag wearers of 5R1 and 1+1+3 in S19A, depth in S06. Left out: calls credited to two wearers, calls of sw14_106a after its tag came off at 30,625 s, calls above 10 m. Spent tags, so the result is exploratory in any case.

**Measure.** The length of a call is the sum of its four gaps. A run is all calls of one type in one submersion below 10 m while the whale goes one way (down or up, 0.3 m/s or faster over 20 s), at least 4 calls spanning at least 30 m of depth. In each run the slope of the logarithm of the length on depth, in percent for each 100 m. The mean over runs is weighted by the spread of depth in the run (the inverse of the variance of the slope for equal errors), then runs of one date are pooled.

**Vote.** 5R1 going down: the slope differs from zero, sign flips over dates (exact), two-sided p < .05.

**The rival is time.** Going down, deeper means later. A call may drift within a bout at any depth. 1+1+3 is made both ways, so for it depth and time part: if depth is the cause, the slope on depth has the same sign going down and going up. If time is the cause, the sign turns round. This is read beside the vote and decides the wording: "depth" may be claimed only if the slope of 1+1+3 on depth has one sign both ways and the mean of both differs from zero (p < .05).

**What counts as nothing.** If the interval of the vote lies within 2% for each 100 m, the call is no useful gauge: its length varies by about that much from call to call.

**Power** is worked out before the score by adding slopes to calls dealt anew within runs, and saved in a commit before it.

**Second program.** No shared code: pairs of calls in a run that follow each other, the change of length against the change of depth, ranks.

**Power, worked out before the score** (`results/planted.txt`). 5R1 going down: 19 runs, 190 calls, 9 dates. A change of 5% for each 100 m is found in 82% of made-up sets, 3% in 46%, 2% in 32%. So the test finds a coarse gauge and not a fine one. 1+1+3 has 4 runs on 2 dates going down and 8 runs on 5 dates going up. With so few dates it can show a direction and cannot pass a limit of .05. So "depth" can at best become likely here and cannot be claimed.

---

**Note of 2026-12-23, after the score,** asked for by @YevgeniyMovsesov. The plan left open how the program frozen with it pools and what it calls spread. Within a date the runs give one slope: the products of depth and log length, each less the mean of its run, are added up and divided by the added squares of depth. A date then weighs as the square root of those added squares. The interval draws dates anew 4,000 times and keeps their weights. The *spread of the length in a run* is the plain standard deviation of the logarithm in a run (n − 1), before any slope is taken out, and the median over runs is given.

**Note of 2026-12-24, after the score.** The list of what had been seen left out our own T-1339 (#1339), which had set the length of calls against depth on the same table and tags, over whole records and not within a dive. It ended inconclusive. The interval of the vote reaches +3.5%, so the mark "within 2%" was missed.
