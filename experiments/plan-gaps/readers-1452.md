# T-1509 · The fourth text, #1452: three blind readers, and a sensor fault behind two of its four stays

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · follow-up to [the blind readers](readers.md) of @vikzh · [Plan](readers-1452-plan.md), public before any reader was started · [Rules they got](readers-rules.md) · Their choices and programs: `blind/A-04`, `B-04`, `C-04` · [Replay](#repeat-it)

**All three readers counted three stays, where the page of [#1452](../../theories/failed/last-minute-new-pair.md) has four.** They agree with each other on the disputed rule and not with the program. By the frozen table, the text says something else than the program does. The verdict is the same: no joint departure, so none.

**All three also removed a fault in the pressure record of 133b that the program reads as a dive.** Two of the four published stays end in that false dive. Without it the program itself counts two. The page's author, the maintainer and I had each recounted the four, and none of us saw it.

This checks our records and says nothing new about whales.

## The fault

At 20,461 s of its own time 133b lies at the surface. For about 1.5 s its pressure sensor then gives values from −4,025 to +291 m. One sample, 0.08 s long, is deeper than 200 m. The program takes it as a dive, and so gives 133b a departure that did not happen. Another such sample sits 3 s after the record starts. 133b truly passes 200 m three times.

**It is a fault of the tag's record and not a dive.** The other sensors of 133b break at the same moment. The accelerometer reads 3.6 g against 1.0 g around it. The magnetometer reads four times its usual field, which no movement of the whale can do. The step into the deep sample is 405 m in 0.08 s. In the 15 minutes on either side the whale never goes below 3.2 m.

| | Published | With a 1 s running median |
| --- | ---: | ---: |
| Stays with both up | 4 | 2 |
| Minutes between the departures | 6.2, 17.6, 21.8, 58.0 | 17.6, 21.8 |
| Left together | 0 | 0 |
| Left apart, with a coda in the 2 min after | 1 | 0 |
| Dives that follow a stay, 133a and 133b | 7 and 5 | 6 and 2 |
| Departures within a minute, both up for 1 s | 1 | 0 |
| Single departures in the coda hours, with a coda after | 10, 2 | 8, 1 |

Medians of 5 and 11 s give the same stays. The first dives of both tags drop out because only the faulty samples at the start gave them a beginning.

**The parent result does not move.** On all five dates of [T-1405](../../theories/failed/last-minute.md) the stays are the same with and without the median. This run is not in the script below.

## The disputed rule

| | Program | Readers A, B and C |
| --- | --- | --- |
| A stay begins | after the last sample below 50 m | after the last dive below 200 m |
| Stays, pressure as recorded | 4 | 6 |
| Stays, fault removed | 2 | 3 |

The readers' third stay has departures 77.9 minutes apart. In between 133b dived to 165 and 79 m. For the program such a dive ends a stay, for the readers it does not. Once the fault is gone, any line from 10 to 100 m gives the program's two stays, so the exact 50 m does not matter on this pair. I tried 10, 15, 25, 50 and 100 m.

All three wrote before counting that a shallower dip does not end a stay. A and B named the other reading as well, and with it they count two.

Each reader wrote its rule for the fault down before counting too, and the text says nothing about it. This is the second gap, as in the first three cases.

## Against the plan

| Prediction | Result |
| --- | --- |
| The three do not agree (from the readers' plan) | **Failed**, they agree |
| At least two start at 10 m (my guess) | **Failed**, none did |
| The published verdict | Held, 3 of 3 |

With #1354, #1369 and #1445 this makes three of four texts that say something else than their programs, and 12 of 12 verdicts as published.

## Limits

- **Three readers of one model family are not three people**, and this is one text that had failed before. No rate can be claimed.
- **How blind.** I searched all their commands. None left its own folder. The session also showed them the title of my plan commit, which names #1452 and blind readers, and the index of my notes, where one line says that codas are shallow. All three reported a mention of #1452. Neither text holds a count or a rule of it.
- **Nobody took the hint** in the plan, "three pauses of this pair", as a target in its choices. All three did arrive at three, so I cannot exclude it.
- **The readers only had this packet**, not four.
- **The check of the fault came after the readers' counts.** It was not planned.
- **Other studies read the same file.** [Eight of the 21 I ran again](pressure-fault.md) read the fault too. No verdict changes, two published tables do. Of the 16 S06 files I have, 114b, 133a and 078b also hold a run of a single sample below 200 m, at the start of the record in the first two and at 3,526 s in 078b.

## Repeat it

Files and layout as in [readers-inputs.sha256](readers-inputs.sha256); only the two S06 files and the S19A table are needed. Python 3.15.2 with numpy 2.5.5, scipy 1.18.1 and pandas 3.1.2. Each command takes about a second.

```sh
python3 -I experiments/plan-gaps/readers_1452_check.py "$D"     # expect readers-1452-check.txt
python3 -I experiments/plan-gaps/blind/A-04.py "$D"             # any reader's program
```

Data belong to the original researchers and are not included: [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment).
