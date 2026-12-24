# T-1565 · Companions leaving the surface within a minute of each other: not repeated in a second place

**Not repeated by the rule fixed before the score.** Four sperm whales that hunted close together in the Gulf of California left the surface within a minute of each other 19 times. Chance alone gives 14.3 (p = .13).
**But they did tend to leave within two minutes:** 55 times against 28 (p = .0005). That wider window was a planned check and not the rule, so it is a lead for the next group of whales and no confirmation.

@Danikanik · [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/together-again/plan.md)
· [output](../../experiments/together-again/output.txt) · [replay](../../experiments/README.md#together-again)

## Why we asked

@tutaf found in [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) that companions off Dominica often leave the surface almost together. T-1405, T-1428, T-1526 and T-1546 build on it, all on the same six dates. This is the first look at other whales, with the rule of T-1546 unchanged.

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: depth once a second, times in UTC, no sound. The four whales were tagged on 27 March 2007. The window runs from three hours after the last tagging to 30 March 00:00 UTC, with 228 departures on dives below 200 m. For chance each whale's record slides as a whole by up to 40 minutes.

| Nearest departure of the companion | Cases | By chance | p |
| --- | ---: | ---: | ---: |
| **Within 60 s (decides)** | **19** | **14.3** | **.13** |
| Within 10 s | 6 | 2.4 | .04 |
| Within 30 s | 12 | 7.1 | .07 |
| Within 120 s | 55 | 28.2 | .0005 |
| Only 60 to 120 s (after the score) | 36 | 14.4 | .0005 |

**The miss counts.** If a companion due within 15 minutes joined in 10% of cases, the test would have found it in 99% of tries. That figure takes the clocks as exact and lets the companion join within 30 seconds. A clock error could hide joint departures, see below. In Dominica 6 of 37 late departures were joint.

## Attempts to turn it round

- From hour 6: 14 against 11.9 (p = .30). From hour 12: 11 against 8.7 (p = .26). Slides of 20 or 60 minutes: p = .15 and .12.
- Dives from 100 m p = .07, surface at 5 m p = .08, at 20 m p = .04. No single pair is beyond chance.
- **Arrivals** at the surface within a minute: 27 against 14.4 (p = .006). Coming up together shows more clearly than leaving together. [T-2405](../current/up-together.md) asked whether these joint returns are only left over from going down together. Unclear: after dives begun more than five minutes apart there are 30, against 19 by its planned chance and 24 by a stricter one.
- Control: 4405963 against four whales over 20 km away, 0 to 4 cases, none beyond chance.
- A second program sharing no code gives 19 against 14.2, p = .13.

## Could the clocks hide it?

Possibly. An excess at one to two minutes and little at zero is what a clock error of a minute would leave. If every tag may be up to two minutes off, the best set of clocks gives 39 joint departures, where the same search on slid records gives 22.6 (p = .005). We have no independent check of these clocks, so we do not correct them.
The other reading is simple: the second whale follows a minute or so later.

**@tutaf followed this up in [T-1669](https://github.com/DenisSergeevitch/whales2human/pull/1669)** and [told us here](https://github.com/DenisSergeevitch/whales2human/pull/1565#issuecomment-7963972575). Their findings, not repeated by us: the archive cannot check the clocks, since the GPS times seem to come from each tag's own clock. A fixed clock error is not shown (p = .79), though other ways to split the hours average p = .07.

Two of their points we repeated with our own code ([review.py](../../experiments/together-again/review.py)), after the score:

- **One pair leans one way.** 4405963 leaves within two minutes after 4405841 13 times and before it 5 times, and comes up after it 11 times and before it 3 times. A wrong clock or a habit of following would both do this. **Without this pair the two-minute result is still there:** 37 departures against 22.2 (p = .004).
- **The depth sensors do not read zero at the surface**, but −2 to +3 m. Corrected, the count within 60 s is 21 against 14.2 (p = .06). That is still not repeated by the rule, but close to it. Within 120 s it stays 55 against 28.5.

## Limits

One group on one occasion. [T-1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) had already shown that these whales were up together more than by chance, so this was not a blind test. Timing alone shows no signal.

**Counted again in [T-2544](companion-gain.md)** (24 December 2026), on these four whales, the four tagged in April and Dominica: 44 departures one to two minutes after a companion against 26.4 by chance, all 44 in the Gulf, 10 of them 4405963 after 4405841. The same whales, so no new confirmation. As a forecast for the next ten minutes a companion's departure stays undecided.

## What would settle it

Another close group with checked clocks, scored with a window of two minutes fixed beforehand. For these whales, the Argos time offset of each tag, if the authors still have it (@tutaf).
