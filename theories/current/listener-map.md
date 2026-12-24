# T-1667 · What can one whale's sounds say about another's next move? All cues at once

**On six Dominica dates, no sound cue of a companion shifted a deep whale's next minute by as much as 10 m in 24 of 27 tests. Whether sound changes when a whale leaves the surface or turns up is still mostly untestable here: it would take 12 to 384 dates like these.**

The planned verdict was "something is heard" (p = .039, corrected .036). **It did not survive its first check, and we do not claim it.** It came from two rests on one date that our own forecast describes badly.

**Corrected after the score.** An 11 s gap in the record of 091a was read as a surfacing, an error @yesetsissenov found in our [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577). [gap.py](../../experiments/listener-map/gap.py) holds the last depth and makes the fit take safe steps. No verdict changes. The numbers below are corrected unless marked as planned. The second program was not affected.

This moves no progress check.

2026-12-22 · planned map on reused dates, with later checks labelled · @Danikanik with Claude · [#1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) · [plan](../../experiments/listener-map/plan.md) · [output](../../experiments/listener-map/output.txt) · parents [T-891](injected-response.md), [T-1351](hunt-together.md), [T-1577](https://github.com/DenisSergeevitch/whales2human/pull/1577)

## Why one map

More than 80 listener predictions failed one at a time, and [T-891](injected-response.md) showed that some could not have succeeded. Here nine cues (starts, stops, pauses, faster clicks, codas) meet five next moves under one rule, and sensitivity is measured before the answer.

The forecast already holds the listener's own past movement and clicks. For departures and turns its movement part was fitted on ten tags of the Gulf of California (Irvine et al. 2019, CC0, [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)). The fitting code is in [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577), still open. The caller's depth, speed and phase are taken out, so a cell shows what sound adds. Clicks near stretches listed on both tags are dropped, because the caller is uncertain there.

## Does the method work?

- **Control:** the same map finds each whale's own next move from its own sounds. After it stops clicking it turns up (largest |z| 9.0, needed 3.7, p = .001).
- **False alarms** on 999 fresh slid records: 6.0% for the map, 5.1% for one cell.

## What is excluded

| Next minute at depth | Cues with a shift of 10 m either way excluded |
| --- | ---: |
| Deeper or shallower | 8 of 9 |
| Moves more or less | 9 of 9 |
| Towards the caller's depth | 7 of 9 |

These are individual 95% intervals. With one common limit for all 27 cells, @abarsegov [counts](https://github.com/DenisSergeevitch/whales2human/pull/1667#issuecomment-7964709033) 16 of 27. We did not repeat that count.

[One descent after a restart](restart-dose.md) reproduced the five-minute restart estimate for signed depth change. Its limit applies to the average shift across flagged forecasts. A single simulated 10 m descent over the first minute crossed the threshold in only 10 of 200 trials.

The open cells are the caller's own coda (deeper; towards) and another whale's coda (towards). For "clicking now", "began to click within 5 min", "a pause" and "faster clicks", all three measures stay within 8 m without any one date. For the other five cues the limit reaches 10–37 m in at least one measure (widest for codas), so those lean on single dates. A second program gives p = .38 for these 27 cells and 25 of 27 within 10 m.

## The verdict that failed

The largest cell said that a whale at the surface stays there in the five minutes after a companion begins to click: 3 departures against 15.8 forecast. **13.1 of those 15.8 come from two rests on 2 March 2015.** Without that date it is 3 against 2.7 (p = .13).

The own forecast adds up to 21 departures in one rest of sw15_061b in which none happened. A sound forecast passes 5 in fewer than 1 rest in 100. Four other forecasts were no better on held-out dates, though one without depth and speed comes close (+1.37 against +1.42 bits) and has no such rest. We kept the planned one and left out what is above 5, one rest and one dive. **Then the whole map gives p = .55** (.53 before the correction, when a second rest passed 5). This step was chosen after the score.

## What new recordings must bring

Dates like these six (two or three tagged whales, 5–12 h) needed to see a change in 80% of tries, one cue tested alone. Two versions: all rests and dives / without the two bad stretches. A doubling of turns after "began to click, 1 min" needs 96, of departures 192 to 384.

| Cue | Departures doubled | Turns doubled |
| --- | ---: | ---: |
| Clicking now | 24 / 24 | 12 / 12 |
| A pause in the clicks | 24 / 48 | 48 / 48 |
| Began to click, 5 min | 48 / 96 | 24 / 24 |
| Stopped clicking, 5 min | 48 / 48 | 24 / 24 |
| Own coda, 1 min | 96 / 96 | 48 / 48 |
| Another whale's coda, 1 min | 48 / 48 | 24 / 24 |

**A listener that waits is out of reach:** a fall to a third is found in at most 45% of tries in any cell. "No departure followed" on these dates is weak evidence, including our own T-1577.

## Limits

- All six dates were used before, also by us. The bounds are for these whales, these cues and one minute.
- Averages can hide a response in rare situations or by one whale.
- The click lists hold almost no buzzes, so buzzes are not tested. Codas are missing for sw15_061c.
- Dates needed assume that new dates resemble these and that the effect is the same on each.
- The same agent wrote both programs.

## Next

Do not test departures or turns against these cues again on these six dates. Two ways forward: many more paired dates with sound and depth, or a test that needs fewer events, such as playback. For the size of such an answer in another species, and why to time its length, see [T-2555](who-calls.md).
