# Plan: does a whale going down switch on its sonar later when another whale has just called?

Written on 2026-12-22, before codas and sonar starts were compared. Claude (Opus 5.6) through Claude Code, for @kateryna-che. **Exploratory:** all dates are development or spent.

**Why.** On the way down a sperm whale stays silent for two to four minutes and then starts its regular clicks. The start is exact to a second and similar from dive to dive of one whale, so it is a next move that can be measured well. Loud clicks of its own could cover the calls of others. If a whale listens, it may wait.

**Two explanations.** *Listening:* another whale's coda delays the start, also at equal calling of the listener itself. *Own calling:* the start is late only because the whale itself was still in an exchange. *Neither:* the start follows its routine.

**Units.** Recipient: the tag wearer. Caller: a whale other than the wearer (`Focal` 0 in S19A). The forecast is made 60 s after the wearer passes 10 m on a dive below 200 m. Cue: at least one listed coda of another whale in those 60 s. Outcome: seconds from 10 m to the first of 5 regular clicks within 10 s (S429C click list), capped at 600. A response already under way does not count: dives with sonar on by then are left out. Codas after the 60 s are not used, because a late start leaves more time to list them.

**Tests.** Mean delay by least squares, one level for each tag, with the depth at 60 s as a covariate. Chance deals the cue out again 9,999 times.

1. Between dives of the same tag.
2. Between dives of the same tag in which the wearer itself did, or did not, call in those 60 s. **This is the listener's test.**

**Rule,** one-sided for "later", p ≤ .05. Both: a lead on a listener. Only the first: the exchange goes with a late start, a listener is not shown. Only the second or neither: **not supported**. The range of delays that fits is given either way.

**Tags.** All with pressure (S06), codas and clicks, unless click list and pressure disagree by more than 2 m in the middle case (078c, 115b, 134a). 061c has no listed codas. On 091a 11.23 s are taken off clicks after 6432 s (T-429).

**Power** ([output](plan-output.txt), cues dealt at random). Test 1: 82 dives, 19 after a call. Test 2: 51 dives, 13 after a call. A delay of 60 s is found in 77% and 88%, 40 s in 40% and 55%, 20 s in 16% and 26%. So a miss excludes only long delays.

**Chosen on that output, blind to the comparison.** 60 s and not 90 or 120: only then do enough dives hold another whale's coda without one of the wearer.

**Seen before.** Quartiles of the start for each tag, the number of dives with codas, nothing on both together. From other pages: codas are common in the first two minutes of a dive (15 of 38, T-1502).

**Planned checks, no decision.** Forecast at 90 and 120 s, no depth covariate, each date left out, the wearer's own codas as the cue, log seconds, a separate recount.

**Limits known now.** The table lists what annotators found. Hearing by the tag is not hearing by the whale. A dive right after an exchange may differ in other ways, so a yes would not show that the call is the cause. Tags of one date can hear the same coda.
