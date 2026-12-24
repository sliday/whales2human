# T-1452 · One more pair with a clock, not used by T-1405, never left the surface together, so two leads stay untested

**No verdict.** 133a and 133b (12 May 2016) were both at the surface for at least a minute four times, and left apart each time, 6 to 58 minutes from each other. The plan needs at least two joint departures.
The pair was new to T-1405 only: its date was already scored for other questions and is marked spent in [the register](../../tools/encounters.csv).
The leads of [T-1405](last-minute.md), no coda just before two companions leave together and a coda just after, are neither supported nor weakened by the planned count.

@Danikanik · [#1452](https://github.com/DenisSergeevitch/whales2human/pull/1452). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the sensor files were downloaded](../../experiments/last-minute-new-pair/plan.md)
· [output](../../experiments/last-minute-new-pair/output.txt) · [replay](../../experiments/README.md#last-minute-new-pair)

## The count

| | Stays | Coda in the last 2 min | Coda in the 2 min after |
| --- | ---: | ---: | ---: |
| Left together, within 60 s | **0** | – | – |
| Left apart | 4 | 0 | 1 |

A second program sharing no code finds the same four stays, 0 and 1. The maintainer and @sergey-nechaev each recounted it with their own code and agree.
A stay begins at the last moment below 50 m before the whale leaves, and every overlap of a minute or more counts. The plan did not say the 50 m. Beginning at 200 m gives six stays and at 10 m two (@sergey-nechaev), and no joint departure either. An earlier version of this page described the rule wrongly.

**Two of the four stays end in a sensor fault** (added 23 December 2026, [blind readers](../../experiments/plan-gaps/readers-1452.md)). At 20,461 s of its own time 133b lies at the surface, and for about 1.5 s its pressure record jumps between −4,025 and +291 m. The program reads this as a dive. With a 1 s running median two stays are left, with departures 17.6 and 21.8 minutes apart and no coda in the two minutes before or after. The near miss below goes too, since it rests on a similar fault at the start of the record. Of 8 single departures 1 has a coda after, not 2 of 10. There is still no joint departure and no verdict. The table above and the list below are left as published.

## Looked at after the score

- **One near miss, and it speaks against the lead.** Once the two left within a minute of each other, but both had been up for only a second, so the rule leaves it out. No coda is listed in the two minutes before or after.
- **A wider "together" does not help.** Within 5 minutes there is still no case, within 10 minutes there is one. A surface line at 5 or 25 m changes nothing.
- **Single departures.** Of 10 within the hours with listed codas, 2 have a coda in the two minutes after, against 0.6 at random times. That points the same way as [#1442](https://github.com/DenisSergeevitch/whales2human/pull/1442) but is too few to count. In the one shared stay with codas after it, the whale that had just left was itself calling (@sergey-nechaev: 26 codas on its own tag, none on the other). It says nothing about the companion.
- **On this pair codas are not more common after leaving than before coming up.** Of its 8 dives 2 have a coda only at the end of the ascent and none only at the start of the descent ([#1502](https://github.com/DenisSergeevitch/whales2human/pull/1502), first line at 5 m).

## Limits

**One date, 12 dives, and that date is spent.** It is one of the later Dominica dates that cannot serve as fresh evidence, so even a clear count would have been a retrospective check. Few codas are listed while the tagged whale is above 10 m: 4% on 133a and 20% on 133b.
Which codas the table lists is not the same as which were made.

## What would settle it

New recordings of companions with pressure on both. By shared codas we found no clock for 106a/b, 100a/b and 114a/b, so further tests of joint departures need another way to align these pairs, or new pairs.
The plan and its scorer can be reused as they are.
