# T-1434 · Dives that two companions began together were not shown to end together

**Not shown.** In 12 pairs of dives begun within a minute of each other, the whales came back to the surface a median of 4.9 minutes apart.
Their own dive times, dealt out in another order, give 6.0 minutes (p = .22). The test would have found ends half as far apart as by chance in about 75% of tries, and a weaker pull in far fewer. So a weak pull stays possible.
**It is close to the line.** Two of ten planned side checks pass .05: the 16 pairs begun within five minutes (p = .029), and the score without 31 March 2015 (p = .049). *Added 2026-12-24:* the first goes to p = .097 when a dealt dive must end before the whale's next one ([fits.py](../../experiments/stop-other-sea/fits.py)). The planned score stays at .23.

@Danikanik · [#1434](https://github.com/DenisSergeevitch/whales2human/pull/1434). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/end-together/plan.md)
· [output](../../experiments/end-together/output.txt) · [replay](../../experiments/README.md#end-together). Exploratory: five dates that have been used here before.

## Why

Companions often leave the surface within seconds of each other ([T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf). Up there they may see or touch each other. At several hundred metres in the dark they can still hear each other's clicks.
Had the dives also ended together, sound would have been the first candidate for what kept them in step.

## The test

Pressure from 11 tags, 73 whole dives below 200 m. The three tags of 19 March 2015 give no pair, so the score rests on 8 tags and 60 dives. Every whale keeps its starts, and its dive times of the day are dealt out again among its dives, 4,999 times.
This keeps the common starts and how regular each whale is.

| | Pairs | Median minutes apart | By chance | p |
| --- | ---: | ---: | ---: | ---: |
| **Back at the surface (decides)** | 12 | **4.9** | 6.0 | **.22** |
| Turn for the surface, at 80% of the depth | 12 | 5.3 | 6.8 | .23 |
| Turn at 70% / 90% | 12 | 4.0 / 7.0 | 6.1 / 9.0 | .11 / .23 |
| Dives begun within 5 minutes | 16 | 3.8 | 6.7 | .029 |
| A trend over the day taken out | 12 | 5.4 | 5.9 | .40 |

- **It leans towards "together", but not firmly.** Every row is nearer than chance. Only the wider set of 16 pairs passes .05, and so does leaving out 31 March 2015 (p = .049). These are two of ten planned side checks, uncorrected, and they do not replace the score.
- **Longer dives later in the day explain part of it.** With a least-squares line over the order of its dives taken out of each whale's dive times (tags with more than three dives), 5.4 against 5.9 minutes is left.
- **Some pairs do come up together**: 3 of 12 within a minute, 6 within five. We cannot tell these from luck.
- The two dive times go up and down together a little (r = +.42, p = .12, one-sided, dive times dealt out again within each whale).
- A second program sharing no code gives the same 73 dives, 12 pairs, 4.9 and 6.0 minutes, p = .22.
- **Recounted by others.** @YevgeniyMovsesov [rebuilt it from the plan alone](https://github.com/DenisSergeevitch/whales2human/pull/1434) with separate code: same dives, pairs, medians and turns, p = .217. Their version of the trend gives 5.2 against 5.7.

**The date that needs `sw15_061cprh10.mat` can be scored without it.** [This table](../../experiments/end-together/dives-061.csv) gives start, turn and end of the 13 whole dives of 2 March 2015, from Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0). With the other ten files it gives the same 12 pairs, 4.9 against 6.0 minutes, p = .22.

**Clocks**, which the plan names but does not list. Seconds added to each tag: 119b 1,870.17, 061c 3,833.84, 078b 1,224.22, 078c 2,466.84, 090b 1,449.72, 091b 2,011.47, the first tag of each date 0. 091a gets 11.23 s more after 6,432 s of its own time.

## Limits

- **Twelve pairs on four dates**, and one date holds a single pair.
- These whales dive for much the same time each dive. Two regular whales that start together end nearly together without any contact, which leaves little room for a pull to show.
- Dealing dive times out assumes their order does not matter. [T-1376](../current/dive-memory.md) did not show an order in hunt lengths, but came close (p = .052).
- Clocks are good to about a second, which does not matter here.
- "Not shown" does not mean that they cannot hear each other or do not care.

## What would settle it

The five-minute set is the lead: freeze it and test it on new pairs with pressure. [T-2405](../current/up-together.md) did so in the Gulf of California: 102 pairs ended 7.7 min apart, 9.2 by chance, p = .0498 against a limit of .05. With other random seeds it is .038 to .058, so this is on the line and no clear repeat. A weak pull needs many more pairs than twelve.
