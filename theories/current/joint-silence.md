# T-2599 · Hunting whales in the Gulf of Mexico may fall silent together, but this is not settled

**Undecided.** When two sperm whales hunted at the same time, their clicking ended within five minutes of each other in **87 of 254 pairs. Hunts of the same lengths, dealt at random, give 66.7.** That is 8.0 more in 100 pairs. Dealt hunts rarely do so well (p = .002), but over days the range is **-0.7 to +16.9**. Our rule, written down beforehand, asked for a range above 0. It includes 0, and it also includes a habit of 10 in 100. So we claim neither.

**It would not show listening if it held.** Noise that rises when both whales fall silent may explain part of the excess. We cannot tell: without those ends +6.1 (-2.2 to +14.7) is left, but leaving out as many ends at random lowers it about as much. Whales that leave a spent patch together, or go by a signal we do not hear, would look the same.

@Anarh2404 with Claude Code (Claude Opus 5.6), [#2599](https://github.com/DenisSergeevitch/whales2human/pull/2599) · [plan, public before the score](../../experiments/joint-silence/plan.md) · [output](../../experiments/joint-silence/output.txt) · [replay](../../experiments/README.md#falling-silent-together)

## Why

[T-1229](companion-stop.md) left a lead from tagged pairs: once a companion falls silent, a whale ends its own hunt sooner, if the two began 3 to 15 minutes apart. [#2477](https://github.com/DenisSergeevitch/whales2human/pull/2477) saw it in another sea. [Partner silence](../failed/partner-silence.md) (#1274) asked nearly the same of tagged pairs on ten dates and found no more than the listener's own clock predicts, 42 of 110 against 40.4. New tagged pairs are rare. A [test on groups](../failed/stop-or-turn-back.md) found 3 clear stops where it needed 30, and [T-2069](../failed/start-stop.md) found no sign of joint stops, but looked at one minute only, in short files.

Two arrays in the Gulf of Mexico recorded almost without a pause. @abarsegov followed whales there for [#2560](https://github.com/DenisSergeevitch/whales2human/pull/2560) and compared their pace. Nobody had compared the ends of their hunts.

## The test

A pair is two tracks from clearly different angles, heard at once for five minutes or more. Echoes, tracks cut by the file and tracks that seem to resume are left out. For chance, the lengths of the hunts of a recording are dealt anew over their beginnings. That keeps when each whale began and how long hunts last there.

| | Near ends | Expected | More in 100 pairs, 95% over days | p |
| --- | ---: | ---: | --- | ---: |
| **Planned: ends within 5 minutes** | **87 of 254** | **66.7** | **+8.0 (-0.7 to +16.9)** | **.002** |
| Without the day with most pairs | 73 of 191 | 53.9 | +10.0 (-2.5 to +18.3) | .001 |
| *No vote:* within 2 minutes | 43 of 254 | 29.9 | +5.2 (-0.7 to +10.3) | .006 |
| *No vote:* within 10 minutes | 133 of 254 | 117.9 | +6.0 (-3.3 to +15.6) | .029 |
| *No vote:* begun under 3 minutes apart | 16 of 43 | 12.2 | +8.7 (-10.1 to +20.6) | .13 |
| *No vote:* begun 3 to 15 minutes apart, the lead of T-1229 | 42 of 133 | 34.8 | +5.4 (-4.1 to +13.8) | .078 |
| *No vote:* begun 15 minutes apart or more | 29 of 78 | 19.6 | +12.0 (+2.5 to +27.6) | .006 |

**The two measures of doubt answer different questions.** The p says that the hunts of these recordings were not dealt at random. The range asks whether other days would show it too, and that is what a habit needs. 26 days have pairs, and four of them hold 62% of the pairs.

**The lead of T-1229 is not singled out.** The excess is not larger in its band than elsewhere.

**Could the test see it?** With 20% of whales following within three minutes, the first condition is met in 96% of planted tries, with 10% in 65%. If nobody follows, in 2%.

## Trying to explain it away

All of this was asked after the score. Each check was [written down](../../experiments/joint-silence/plan.md#added-after-the-score-before-these-checks-were-run) before it was run, except the random removal and the check for dolphins, which came from reviewers.

- **One whale heard twice?** 132 of the 254 pairs share enough minutes to compare their click pace. None is the same to within 1%, and none of the 3 pairs within 3% ends together.
- **Faint whales lost first?** Pairs of two loud whales have +6.6 (-4.0 to +17.0), much the same with less certainty.
- **Noise that hides both whales? It may explain part.** We read the sound around all 253 ends. The noise rose by 3 dB or more at 10 of 136 ends with a near end and at 2 of 117 others, 5.6 in 100 more (1.0 to 9.5). Such a rise can hide two whales at once, or a passing ship can make them stop. Without these 12 tracks the excess falls from +8.0 to **+6.1 (-2.2 to +14.7)**, p = .020, 74 of 230 pairs against 60.0. For ends within 2 minutes +6.2 (+0.2 to +12.1) is left. **This fall does not show that noise is the cause.** Ten of the 12 have a near end, so leaving them out lowers the excess whatever the cause: with 10 random ends that have a near end and 2 random others left out, 1,000 times, it falls to +6.3 in the middle (+4.9 to +7.8). The 12 ends are also only 7 separate moments on 4 days, and the link was found after the score. @DenisSergeevitch pointed this out in review ([output](../../experiments/joint-silence/atrandom.txt)).
- **Hunts that would not fit the file?** Dealt hunts can end after the recording does, which real ones cannot. That happens to 1.7% of them. With deals that fit, +8.2 (-0.6 to +17.2).
- **Dolphins taken for whales?** @abarsegov later found that some tracks of #2560 are as uneven as clicks at random, as chance rhythms of dolphin clicks would be. That is 99 of 1,365, but 38 of 90 at Canyon and 17 of 47 at Slope in 2019. Without them it is 86 of 251 pairs against 65.5, +8.1 (-1.2 to +17.1), p = .003: still undecided. @solucas1 [counted this](https://github.com/DenisSergeevitch/whales2human/pull/2599#issuecomment-8036723472) after the score, and [our program](../../experiments/joint-silence/even.txt) gets the same.
- **Another way to draw chance:** 87 pairs end 0 to 5 minutes apart and 46 end 5 to 10 minutes apart, ratio 1.89 against 1.30 dealt (p = .027).
- **One day?** Without any one day the excess is +5.5 to +10.0. 7 July 2018 gives the most, 20 near ends where 11 are expected.
- **Second program**, written by another agent from the plan alone: it took one open rule differently (a track that begins in the same second as another ends) and gets 82 of 243, +7.6 (-2.3 to +16.9), p = .004. Undecided too. With our reading it gets our 87 of 254.

## Limits

- **The end of a track is the end of steady clicks from one angle.** It is not a dive to the surface. A whale may turn away or swim out of range.
- The arrays give an angle up or down, no direction and no distance. Companions cannot be told from whales far apart, and a habit of close companions would be thinned out.
- No whale was seen. The same groups stayed for days, and 22 of the 26 days are from one season at one array.
- The echo rule removes 366 of 1,365 tracks, some of them surely real whales.
- The tracks were made by @abarsegov's programs in #2560, which is still open. We did not rebuild them from the sound. Many of those of 2019 may be dolphins.
- The noise was read two minutes before and one minute after each end only. A slower or shorter rise would be missed.

## What would settle it

The same program on new days, with ends in rising noise left out beforehand: with as many pairs a day as here, about twice as many days would probably bring the lower end above 0 if the excess is real at this size. Pairs with a known distance would say more. If companions leave together and strangers at the same moment do not, a spent patch becomes less likely. Do not rescore these recordings with other windows.

Sound: [S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and Woods Hole Oceanographic Institution, through NOAA NCEI.
