# T-1985 · Do sperm whales open a conversation with a long call?

**Off Dominica often, but not on every day, and there is no sign of it in other seas.** On tags of 2014 to 2016 the first call of an exchange has 1.3 clicks more than the calls that follow. We foretold it for three other sets, and it held on one of them.

- **Held:** 33 recordings that others made from boats off Dominica in 2022 and 2023, +0.78 clicks (+0.37 to +1.21), 13 of 17 encounters, one-sided p = .0013. But these recordings begin within seconds of their first call, so nobody knows if it opened the talk.
- **Failed:** the same clan on 8 July 2023, the day of a birth. Here the silence before 11 exchanges is on record, and their first calls are 0.38 clicks *shorter*, longer in none of 11 (p = .99).
- **Failed:** the Mediterranean, another clan, −0.14 clicks (p = .96).

So a long opening is a habit seen on many days of this clan and no rule, not even there. The set on which it held is the one with the weakest record of openings.

2026-12-23 · held on one new set of the same clan, failed on another and in another clan · @boris-timofeenko · [#1985](https://github.com/DenisSergeevitch/whales2human/pull/1985) · [Plan and power](../../experiments/long-hello/plan.md) in [eb47114](https://github.com/boris-timofeenko/whales2human/commit/eb47114755e947591db62dd5b8796a9d60c562e2), after the look at Dominica and before the other sets · [second plan](../../experiments/long-hello/plan-2.md) in [e94ced3](https://github.com/boris-timofeenko/whales2human/commit/e94ced3b9b93f0181ee961927eb107714d87ff47), before the recordings of 2022 and 2023 were scored · [Output](../../experiments/long-hello/results/)

## The test on 2022 and 2023

Boats of Project CETI recorded these exchanges, and a team in Haifa marked every click ([S62R](../../SOURCES.md#s62r-remote-codas)). They had no part in the idea. 32 exchanges of 6 calls or more, 1,179 calls, 17 encounters. The number of clicks of the first call less the mean of the others, averaged over encounters:

| | Clicks | Encounters above zero | p, calls dealt anew | p, sign flips over encounters |
| --- | ---: | ---: | ---: | ---: |
| **The vote, first call** | **+0.78 (+0.37 to +1.21)** | 13 of 17 | **.0002** | **.0013** |
| The second call against those after it | +0.02 | 11 of 17 | .42 | .46 |
| The last call | −0.11 | | .72 | |

Of the first calls 25% have 7 clicks, and of the later ones 11% have 7 or more. A first call half a click longer would have been found in 80% of made-up sets.

**What was not as we had asked.** The page wanted exchanges that begin after a minute of silence. These recordings all begin within 16 s of their first call, so some may start in the midst of an exchange. That would thin out the effect and not make it. Nor can we rule out that whoever cut the recordings began them at a striking call.

**Trying to break it** (`later_attack.py`). Calls one click longer than the usual one left out, which [Sharma and colleagues (2024)](https://doi.org/10.1038/s41467-024-47221-8) had found at the start of sequences: +0.79, p = .001. Longer exchanges alone: +0.97. Marks close together taken as one or two clicks in other ways: +0.56 to +0.74, all p below .025. Encounters drawn wider or narrower: +0.62 to +1.09. Exchanges of fewer than 20 calls are the weakest, +0.44, p = .037. The long first calls are quick ones. In ten of the eleven with 6 clicks or more no gap is longer than 0.25 s, and usual clicks come at about 0.5 s, so they are no runs of usual clicks.

## Openings with the silence on record, 8 July 2023: it fails

The Haifa table of a birth ([S05](../../SOURCES.md#s05-birth-encounter)) holds 17 long recordings of one encounter. Within them talk begins again after a silence of more than a minute 11 times, so these openings are real. We foretold a longer first call ([fifth plan](../../experiments/long-hello/plan-5.md) in [20fe0b0](https://github.com/boris-timofeenko/whales2human/commit/20fe0b0c16f778a568ceeadaf95a90fd4cc278d2)).

| Silence before the first call | Exchanges | First call against the others | Longer in | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| **over 60 s, the vote** | 11 | **−0.38** | **0** | **.99** |
| over 30 s | 20 | +0.01 | 1 | .42 |
| over 15 s | 49 | +0.07 | 12 | .28 |

One click more would have been found in 92% of made-up sets. **It cuts both ways.** It was one unusual day with many whales around a newborn. But it is the only new set in which openings can be seen, and it says no. The set of the second plan says yes and may have been cut at striking calls. On the tags of 2014 to 2016 the silence is on record for 87 of the 104 exchanges. Those alone give +1.15 clicks, above zero on 9 of 12 dates, p = .010 over dates, and +0.72 with clicks above 10 counted as 10 (`on_record.py`, after the score, a cut proposed by @sergey-nechaev). So the idea does not rest on cut recordings. It is still the set the idea came from.

@sergey-nechaev, who recounted the three sets off Dominica from the page, adds two things. On 8 July the 17 first exchanges of a recording, which we left out, give +0.47, but two of them carry it (p = .18). In 2022 and 2023 the 9 files whose first call comes 4 s or more after the start give +0.90, on 7 of 7 encounters. A cut right at a striking call would not leave those seconds.

## Does a call grow with the silence it ends? Not shown

If the length of a call grew by degrees with the silence before it, the long opening would be the far end of a slope and no mark of its own. Then it must show inside exchanges too, first calls left out. We foretold that for both sets ([fourth plan](../../experiments/long-hello/plan-4.md) in [9c03fe0](https://github.com/boris-timofeenko/whales2human/commit/9c03fe08243cbefadbae339ac42312abeb2737d6)). **Neither passed.** For each doubling of the silence a call has +0.051 clicks more on the tags of 2014 to 2016 (−0.018 to +0.108, p = .016 with calls dealt anew but .097 by sign flips over dates, and both were asked for), and +0.016 on the boats of 2022 and 2023 (−0.079 to +0.077, p = .30 and .36). A tenth of a click would have been found in 98 and 90% of made-up sets.

So a strong slope is out. On the tags, calls after 5 to 60 s of silence are 0.2 to 0.4 clicks longer than usual, which leaves room for a weak one. The opening stands out with one click. It goes with the start of the talk rather than with silence as such.

## Does it call others in? No sign of it

If the long opening were an invitation, another whale should join sooner after it. We foretold that and tried it on the tags of 2014 to 2016 ([third plan](../../experiments/long-hello/plan-3.md) in [d423e36](https://github.com/boris-timofeenko/whales2human/commit/d423e3653987c2163520cf68e7d62599d5009750), before the score). **It failed.** After a first call of 7 clicks or more another whale joins in 1.47 times the time that it takes after a shorter one, where chance gives 0.48 to 2.12 (one-sided p for sooner = .85, sooner on 3 of 8 dates).

| The exchange begins with the wearer | Long first call: joined, median wait | Shorter first call |
| --- | ---: | ---: |
| near the surface | 87% of 15, 5.5 s | 86% of 42, 6.3 s |
| going down | 58% of 24, 44 s | 67% of 18, 18 s |

The second program does not know the place. It finds others joining within 10 s after 40% of the long openings and 53% of the shorter ones, so fewer and not more. Long openings are commoner on the way down, where whales are joined less, which may be the reason.

**This test sees only a strong pull:** joining in a third of the time would have been found in 69% of made-up sets, in half the time in 37%. A missing call in the table is not silence. So a weak effect on listeners is not excluded, and no effect is shown.

## The first vote and the sets beside it

The number of clicks of the first call less the mean of the others, in each unit with 6 calls or more. Chance: the calls of the unit dealt anew.

| | Unit | Units, dates | First call | One-sided p |
| --- | --- | ---: | ---: | ---: |
| **The vote: Mediterranean** | file | 230, 83 | **−0.14 (−0.28 to +0.01)** | **.96** |
| Pacific, no vote | day of a group | 189 of 235 | −0.24 (−0.58 to +0.15) | .93 |
| Pacific, every numbered call, after review | day of a group | 235 | −0.24 (−0.53 to +0.08) | .96 |
| Dominica 2018, no vote | worksheet | 26, 2 | +1.33, both dates above zero | .036 |

A quarter of a click would have been found in 82% of made-up sets of the Mediterranean. A second program without shared code gives the same for both seas (z −1.3 in each).

The first Pacific line read the numbers of the calls as plain numbers and so lost 3,088 calls with a letter in front, 46 days of groups. @YevgeniyMovsesov noticed it and recounted both seas from the plan: the Mediterranean vote matches exactly, and with all rows the Pacific says the same (`pacific_all.py`).

**The failure has two readings,** and the plan said so before. Either it is a habit of Dominica, or files do not begin where conversations begin. The tables of the other seas hold no times, so the start of an exchange cannot be seen there. For a day of the Pacific this is nearly sure to thin out any effect.

## The look at Dominica

An exchange is a run of calls of any whale without a silence of 60 s, 6 calls or more: 104 on 14 dates. Left out are 157 rows without a caller role, all on sw133b, and what follows the loss of the tag on sw106a. With the 157 rows @sergey-nechaev gets 112 exchanges and +1.21. This is where the idea came from, so its p is no test (`look.py`).

| | First call | p |
| --- | ---: | ---: |
| All exchanges | +1.27 | .0002 |
| Clicks above 10 counted as 10 | +0.85 | .0002 |
| A silence of 30 s or of 120 s ends an exchange | +1.22, +1.34 | .0002 |
| Without calls one click longer than the usual one | +1.23 | .0002 |
| Only calls of the side that began, wearer or other | +1.21 | .0002 |
| The last call in place of the first | +0.31 | .09 |

- **It is not that a whale with long calls begins** (`same_whale.py`, after the scores). The whale that begins makes its own first call longer than its own later calls in the same exchange: +0.98 clicks (+0.40 to +1.59), above zero on 10 of 14 dates, p = .004 by sign flips over dates, 101 exchanges. A whale that joins later does not do so with any sureness: +0.45 (−0.24 to +1.30), p = .18, 122 cases. So the length goes with opening the talk, and not with the whale or with its own first word.
- **It is clearest on the way down.** Of 34 exchanges that begin while the wearer goes down 9 open with 8R and 7 with 9i. Among the later calls these types make 4% and 3%, and 5R1 takes over ([#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947)). It is +1.6 clicks there, on 10 of 14 dates.
- **Near the surface** 10 of 52 open with 10i, which makes 5% of the later calls. By dates that is less even, 5 of 10.
- **On the way up** there is nothing (−0.1, 16 exchanges).

## What was known

- [Sharma and colleagues (2024)](https://doi.org/10.1038/s41467-024-47221-8) found that calls with one click more than their neighbours are commoner at the start of a whale's sequence, and at its end too. Same clan, and in part the same tags. Here it is whole long types, across callers, and it stays when such calls are left out.
- [Weilgart and Whitehead (1993)](https://doi.org/10.1139/z93-098) saw calls of five clicks open exchanges off the Galápagos (summary only read). That speaks against long calls first as a common rule, as does our vote.
- We found nobody who had set the number of clicks against the place in an exchange. The full texts of 1993 and of Schulz and colleagues (2008) were not open to us.

## What it may mean

A listener could tell from a long call that a conversation begins. A long call may carry farther in the sense that some of its clicks get through, or say more of who calls. Nothing here shows that. The one test of listeners above found nothing.

**Next decisive test.** Recordings of the same clan that run for minutes before the talk begins. Frozen: after a silence of a minute the first call has more clicks than the others, one-sided p < .025, at least 30 exchanges on 5 dates. And one clan elsewhere with times of all calls, for the rule.

## Limits

- One clan. The recordings of 2018 and of 2022 and 2023 were cut around calls by others.
- Dates are not known for most recordings of 2022 and 2023. Encounters were told by the numbers of the files.
- A tag hears whales near it. An exchange may have begun before, out of its hearing.
- At the start of a dive usual clicks set in, and a run of them could be marked as a call. It is not so here: 8 of the 10 opening calls of 8R have gaps near 0.05 s, very even, where usual clicks come at 0.5 s. All 8 of 9i and 11 of 10i are as fast.
- Two tags of one day may hear the same exchange, and it then counts twice. The dates take care of that, 10 of 14 above zero.
- The slow power run for the Pacific was stopped after three of four lines.

## What to preserve

- Test a pattern of one clan on another before giving it to the species. And test it on another day of its own clan. This one held on one set and failed on the next.
- The place in the exchange belongs in models of the next call.

## Credit

Mediterranean: [S782M](../../SOURCES.md#s782m-mediterranean-dialects). Pacific: [S02](../../SOURCES.md#s02-pacific-codas). Birth of 8 July 2023: [S05](../../SOURCES.md#s05-birth-encounter). Dominica: [S19A](../../SOURCES.md#s19a-retagged-deployment), [S04](../../SOURCES.md#s04-may-recordings), [S62R](../../SOURCES.md#s62r-remote-codas), [S06](../../SOURCES.md#s06-depth-and-posture), with the Dominica Sperm Whale Project and Project CETI. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
