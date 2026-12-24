# T-1509 · Did the pressure fault of 133b enter other studies?

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · follow-up to [the fourth text](readers-1452.md#the-fault) · [Program](clean_pressure.py) · [Replay](#repeat-it)

**Yes, eight of the 21 studies I ran again read it. No verdict changes. Two published tables do.** The fault is a burst of about 1.5 s at 20,461 s of the tag's own time, when 133b was already at the surface. A program that looks for a depth of 200 m takes it for a dive.

Each program ran unchanged, once on the pressure as recorded and once with a 1 s running median on 133b. For the eight below, the first run gave the published numbers. This was not planned in advance. It checks our records and says nothing new about whales.

## Where it matters

| Study | As published | Fault removed |
| --- | --- | --- |
| [T-1710](../../theories/failed/calling-together.md), new dates, coda while coming up | 5 of 9 rests, none together, chance .009 | **3 of 7, none together, chance .040** |
| T-1710, new dates, coda during the rest | 1 of 9 | **0 of 7** |
| [T-1653](../listing-share/README.md), calls listed at 0 to 2 m | 23 of 305, mean share .28 (0 to .48), 4 encounters | **23 of 263, .35 (0 to .50), 3 encounters** |

- **T-1710.** Two of the four rests of 133a and 133b end in the false dive. Its verdict rests on the known dates and stays. The contradiction on the new dates gets weaker.
- **T-1653.** The study keeps the time between the first and last moment below 20 m. Two separate faults of 133b stretch that time at both ends. The burst at 20,461 s moves the last moment from 16,748 to 20,462 s and lets in **38 calls** at 0 to 2 m, at 19,431 to 20,266 s. Spikes in the first 73 s move the first moment from 2,444 s, the first real descent, to 2 s and let in **4 calls**, at 178 to 192 s. None of the 42 is listed. [Our own labels](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/behaviour-labels/deployments.csv) have the tag on the whale from 2,343 to 16,260 s and floating by 18,000 s. So these calls say nothing about a whale at the surface. Without the late burst alone the row is 23 of 267 calls, 6 of 15 exchanges, mean share .32 (0 to .48) and still 4 encounters. The numbers in the table need both faults removed, which the median does. An earlier version of this page put all 42 calls in the last hour and gave 16,786 s. The maintainer corrected both. The other three depth bands stay as they are. In its example the share expected before leaving moves from .28 to .35, and its reading holds.

[#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) corrects the program and the table of T-1653 itself, with the same numbers. After it, the program gives 23 of 263 with or without the median, and the first column here describes the version before it.

## Where it changes little

| Study | As published | Fault removed |
| --- | --- | --- |
| [T-1487](../../theories/current/deaf-surface.md) | its main counts leave 133b out | not run. T-1653 repeats its counts, and those without 133b do not move |
| [after-tagging](../../theories/current/after-tagging.md) | 6 joint departures, by chance .80, p .0009 | 6, .77, p .0006 |
| [same-depth](../../theories/failed/same-depth.md) | 35 cases, −.030, p .16, not shown | 34 cases, −.020, p .27, not shown |
| [who-waits](../../theories/failed/who-waits.md) | first .49, second .44, not shown | .52 and .45, not shown |
| [listener-map](../../theories/current/listener-map.md) | whole map p .039 | p .038 |
| [next-move](../../theories/current/next-move.md) | sound p .023, movement p .0875 | same verdicts, small changes |
| [T-1630](../../theories/failed/calls-after-leaving.md), `cover.py`, found by @yesetsissenov in [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) and run here afterwards | above 5 m, 6 of 20 windows | 6 of 15. A side check, not among the eight |
| [dive-depth](../../theories/current/dive-depth.md) | 165 candidate dives, 10 of 133b | 161 and 6. None of the 10 was used |

**Same result:** companion-wait (`surface_time.py`), leaving-or-hearing, calls-after-leaving (`supply.py count`), called-off dives, first-down on Dominica, asleep, pressure-tempo, woken, cold-head, swim-rhythm, which-ear, W02 on later dates, and same-call, where a few p move in the third or fourth decimal.

**[T-1405](../../theories/failed/last-minute.md) is now checked on all five dates.** With the file of 061c its 25 stays and 10 joint departures are the same.

## One result that hangs on a different spike

I also smoothed every file. That changed no verdict except one, and 133b has no part in it. The plan of [dive-depth](../dive-depth-plan.md) leaves out dives with a jump of more than 10 m between samples. One dive of 114a goes out for a spike of 0.2 s at the surface, 30 m high, at 11,974 s. With a median of 0.5 s or more on that file the dive comes back, a dive without a cue. The held-out gain then goes from −74 to +44 m², and the program prints "supported" instead of "inconclusive".

**This is not support for the idea.** The rule was frozen and was applied as written, and I saw both results. It shows how little the score can carry: one dive out of the 68 development dives that are scored decides it. The page's own reading, that the sign is not identified, fits this.

## Limits

- **Only what I ran.** I picked programs that look for dives, rests or the end of a record, by reading them. Hundreds of our programs open S06 files. Most look at seconds around a listed coda, and the last coda of this pair is 195 s before the fault.
- **Main programs only.** I did not rerun the side checks and second counts of these studies, except where named. A second count that reads the same raw pressure repeats the same error, as mine did.
- `stay_witness.py` was not run, because I lack one of its inputs. For same-call I ran the count, the score and most of the follow-up. The follow-up had not finished when I compared it.
- A running median also shifts the moment a line is crossed by a fraction of a second. That may be part of the smallest changes.

## Repeat it

On a copy of the repository, because T-1653 writes its table beside itself. `$S` is the folder of S06 files, `$R` the S19A table, `$D` the folder that holds S06 and S19A. Python 3.15.2, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2. Use 0 in place of 1 for the published numbers.

```sh
python3 -I experiments/plan-gaps/clean_pressure.py 1 133b experiments/calling-together/before.py "$S" "$R"
python3 -I experiments/plan-gaps/clean_pressure.py 1 133b experiments/calling-together/calling_together.py "$S" "$R"
python3 -I experiments/plan-gaps/clean_pressure.py 1 133b experiments/listing-share/measure.py "$S" "$R"
python3 -I experiments/plan-gaps/clean_pressure.py 1 133b experiments/same-depth/same_depth.py "$S"
python3 -I experiments/plan-gaps/clean_pressure.py 1 114a experiments/dive_depth.py "$D"     # expect gain +44, "supported"
```

Data belong to the original researchers and are not included: [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment).
