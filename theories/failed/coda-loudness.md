# T-2561 · A change in a clicking whale's loudness after another whale's coda is not shown off Hawaii

@kateryna-che with Claude Code · [#2561](https://github.com/DenisSergeevitch/whales2human/pull/2561) · 24 December 2026 · [Plan, pushed before the score](../../experiments/coda-loudness/plan.md) ([`954545ea1`](https://github.com/kateryna-che/whales2human/commit/954545ea1ab1ee43949cdaa67fec9cd5412bff34)) · [Output](../../experiments/coda-loudness/output.txt) · [Replay](../../experiments/coda-loudness/README.md) · Parents: [T-1415](../current/hawaii-coda-effect.md), [T-1672](hawaii-pause.md)

**No common reaction was seen.** In the 15 seconds after another whale's coda, a whale that was clicking steadily sounded **0.26 dB louder than its own loudness before foretold (−0.40 to +0.91), p .37**. The size of the change, louder or fainter, was usual too: +0.15 dB (−0.25 to +0.55), p .37. **Three listeners in ten turning away by 10 dB would have been found in about 80 to 100% of trials, one in five in about 40 to 80%.** The range is there because we do not know how many of the clicks credited to a listener are its own.

Exploratory: four encounters, all used before for other questions.

## Why loudness

A sperm whale's click is a narrow beam. When the whale turns its head, the same click reaches us much louder or fainter. So loudness is a rough sign of a turn, and it can be read from a towed array without a tag. The array also gives each sound a direction, and direction alone says who made the coda and who was listening.

Others asked whether the listener changes its pace ([T-1415](../current/hawaii-coda-effect.md), undecided) or pauses ([#2256](https://github.com/DenisSergeevitch/whales2human/pull/2256), not seen). We found no test of its loudness. The nearest open one is [#2387](https://github.com/DenisSergeevitch/whales2human/pull/2387) by @tot1342: does a whale's *next coda* sound more like the coda it has just heard? That was not confirmed, off Hawaii either, and it carries the same warning from the other side: a whale that turns toward the caller would look the same as one that changes its voice.

## Result

132 codas with 375 listeners. A listener is chosen by its clicks before the coda alone. Clicks that are due and not heard count as zero, so a whale that falls silent stays in.

| Change against the listener's own past | After the coda | The 15 s before the coda |
| --- | ---: | ---: |
| **Louder (+) or fainter (−)** | **+0.26 dB (−0.40 to +0.91), p .37** | +0.07 (−0.60 to +0.73), p .83 |
| Size of the change, either way | +0.15 dB (−0.25 to +0.55), p .37 | +0.04 (−0.34 to +0.41), p .83 |

Chance comes from moving the codas by 1 to 10 minutes within the same recording. The ranges are what was seen, plus and minus the distance that 97.5% of the moved worlds stay within. They show the size of chance here. They are not confidence intervals for an effect in all whales.

| Encounter | Codas | Listeners | Louder or fainter, dB | Size, dB |
| --- | ---: | ---: | ---: | ---: |
| 16 July | 34 | 104 | +0.25 | +0.31 |
| 31 July | 13 | 24 | −0.71 | −0.70 |
| 18 September | 35 | 78 | +0.19 | +0.06 |
| 28 October | 50 | 169 | +0.56 | +0.33 |

Without any one encounter the first number is +0.07 to +0.36. With encounters counted equally it is +0.09.

## Trying to break it

All chosen after the score ([checks](../../experiments/coda-loudness/checks.txt), 299 moves).

| Look | Louder or fainter, dB | p |
| --- | ---: | ---: |
| 5 s after the coda in place of 15 | +0.13 (−0.56 to +0.83) | .68 |
| 30 s after | +0.02 (−0.58 to +0.61) | .93 |
| only codas after 30 s without another | +0.07 (−0.63 to +0.76) | .83 |
| listener at least 3 ms, about 7°, from the caller | +0.25 (−0.46 to +0.95) | .51 |

The size of the change is not unusual in any of them. The smallest p is .10, at 30 s.

**The test is weaker than the plan said, and weaker than this page first said.** Following a direction 0.6 ms beside the listener, where it is not, still finds clicks of other whales. So some clicks credited to a listener after the coda are not its own and would not change with it. This page first took that share for 30%. That was wrong: 29% was a share of the clicks *due*, and only 64% of those due are credited. The second review found it. Of the credited clicks, up to 41% may be foreign, or 47% if the listener's own clicks picked up from the side are counted too. The reviewer puts the lower end near 7%. [Power again](../../experiments/coda-loudness/after_review.txt), with the scored rule in full, 999 moves and 400 trials:

| Planted | Plan, none foreign | First version, 30% | 7% | 30% | 41% | 47% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| one in ten 10 dB fainter | 37% | 16% | 27% | 14% | 10% | 9% |
| **one in five 10 dB fainter** | 91% | 60% | **82%** | 55% | **41%** | 31% |
| three in ten 10 dB fainter | 99% | 95% | 100% | 90% | 79% | 66% |
| one in five silent | not tried | 94% | 99% | 89% | 76% | 63% |

The first version also left out the look before the coda, which the planned rule has.

**A second program agrees.** It was [written from the plan](../../experiments/coda-loudness/recount.py) by the same agent and shares only the coda finder that the plan names. It gets the same 132 codas and 375 listeners, +0.27 dB (p .36) and +0.14 dB (p .37). That checks the arithmetic and not the design. After a request at review the [four click tables](../../experiments/coda-loudness/clicks/) were added on 24 December, so every number here can be recomputed without the audio. No number changed.

## Where the plan and the program differ

Found at the second review. None changes the reading.

- **Start of the following.** Rule 3 says the expected delay starts from the last one. The program, and the recount after it, start from the median of the last three. Read as written: +0.27 dB (−0.39 to +0.92), p .36, and +0.17 dB (−0.22 to +0.56), p .31.
- **Level of a click not heard.** The plan says the detector misses clicks under 6 dB. It asks for six times the noise, which is 7.78 dB, and no click in the tables is fainter. With unheard clicks at 7.78 dB: +0.24 dB (−0.34 to +0.82), p .36, and +0.13 dB (−0.23 to +0.48), p .43.
- **Power.** The plan's table used 299 moves for chance and the score used 999. With 999 the first outcome hardly changes (91% becomes 90% for one in five). The second is stronger: 34, 72, 71, 94 and 42% where the plan has 22, 59, 59, 91 and 34%.
- **Constants by link only.** The coda rule's numbers stand in [array_codas.py](../../experiments/array_codas.py) and were not copied into the plan. They are now in its [dated note](../../experiments/coda-loudness/plan.md#note-of-24-december-2026-after-the-second-review).

## What this does not show

- **Not that whales ignore codas.** A reaction by one listener in ten, one of a few dB, or one that is louder by up to 0.9 dB on average is not excluded.
- **Turns either way are poorly covered.** If one in five turned by 10 dB, some towards us and some away, the power was 71% before foreign clicks (the plan said 59%, see below), and they lower it.
- **Close companions are not tested.** Whales less than about 2° apart are one direction here.
- **One delay is a cone and not a direction.** A third whale anywhere on the listener's cone, also on the other side of the ship, cannot be told from the listener.
- **Hearing is unknown,** and so are the distances. Some listed codas are chance runs of clicks ([T-1539](../../experiments/hawaii-codas-card.md)), which hides part of any effect.
- Loudness is only a sign of a turn. Two of the four encounters hold 73% of the listeners.

## Next decisive test

A listener with a movement tag, so that a turn is measured and not guessed, and a caller told apart by direction or by a second tag on the same clock. With an array alone, use recordings with two or three whales, where foreign clicks are rare.

## Sources

NOAA Pacific Islands Fisheries Science Center, HICEAS 2017 towed array, annotated for the 2022 DCLDE workshop ([S08](../../SOURCES.md#s08-hawaiian-array)). Detector and coda finder by @lemonleks ([#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090), [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171)). Coda rule and moved codas follow @yesetsissenov's [#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415).
