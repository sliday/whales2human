# Plan: does a minke whale time its call by the moment a neighbour's call reaches it?

Written before the score. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track.

## Question

Minke whales off Kauai make a loud call, the *boing*. [Martin et al. (2022)](https://doi.org/10.3389/fmars.2022.897298) placed 223,732 boings on a field of recorders on the sea floor and joined them into 2,245 tracks. A minke calls about every 7 minutes, sometimes about every 40 seconds, and the fast calling is more likely when another caller is near. They did not test single calls: **when a neighbour's boing arrives, does the listener call more, or less, in the next seconds?**

This is the main question of this project, asked where three things are known that we never have for sperm whales at a distance: who called, where the listener was, and so when the sound reached it.

One sentence for the reader: the closest results are [T-2408](../../theories/failed/humpback-reply.md) (humpbacks side by side, answers not shown) and the published link of distance and pace; no encounter is shared with any earlier page here; an effect locked to the *arrival* of the sound, near but not far, would separate a reaction from busy times shared by both whales.

## Rivals

| Explanation | 4 to 19 s after arrival, whales 5 to 15 km apart | Same, 45 to 90 km apart | While neither has heard the other |
| --- | --- | --- | --- |
| A reaction to the heard call | up or down | as usual | as usual |
| Both call faster in the same hours, or near each other (published) | as usual, since the chance level is taken from the same minutes | as usual | as usual |
| Noise hides the calls of both in the same minutes | up a little | up a little | up a little |
| Two calls overlap at the recorders and one is lost | up a little | up a little or as usual | clearly down |
| One whale split into two tracks | down a little, on few days | as usual | down a little |

The strongest rival that gives the same sign with no reaction is hidden calls (rows 3 and 4). Both act on all distances or on the wrong side of the arrival.

## Data

Guazzo, R. (2022), *Minke whale localized acoustic detections off Kauai*, version 1.0.0, OBIS-SEAMAP, [doi:10.82144/505c7146](https://doi.org/10.82144/505c7146), CC BY-NC 4.0. The publisher's own download did not answer on 24 December 2026, so the table was read through the [OBIS](https://obis.org/dataset/a980a1b5-c77e-43ee-8548-f9a5eb506e2a) programming interface with `boing.py fetch`. Saved columns: record number, time (whole seconds, UTC, when the whale called), latitude, longitude. SHA-256 of the saved table `4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9`; 223,727 rows, five fewer than the original. It is not copied into this repository.

**Tracks.** This copy lacks the track number. The record numbers follow the original table, which is ordered track by track. We begin a new track wherever the time runs backwards or a gap exceeds 40 minutes, the authors' own limit. That gives 2,162 tracks, and the shortest has 12 calls, the authors' own minimum, so the cuts fall in the right places. About 83 borders stay hidden, where the next track begins within 40 minutes of the end of the one before. Such a pair counts as one whale here.

Nobody here has listened to these sounds.

## What was seen before this plan

The paper, the structure of the table (track lengths, gaps between a whale's own calls, distances between tracks) and the counts below, whose chance level comes only from arrivals *moved* by 60 to 300 s. The number of calls after the real arrivals was never computed.

## Measure

1. **Positions** in km: x = (longitude + 159.95) × 102.75, y = (latitude − 22.55) × 110.75.
2. **Pair.** Two tracks that overlap in time, each once as listener and once as neighbour. Distance at each call of the neighbour: from that call to the listener's place at that moment, on a straight line between the listener's calls before and after.
3. **Arrival** = time of the neighbour's call + distance / 1.5 km/s. For 5 to 15 km this is 3 to 10 s.
4. **Use** an arrival if the listener's track runs from at least 320 s before it to at least 320 s after it.
5. **Observed:** calls of the listener from 4 up to (not including) 19 s after arrival. The first 4 s are left out because a boing lasts a few seconds and two overlapping ones may hide each other at some recorders.
6. **Due by chance:** the same count with the arrival moved by −300, −295 … −60 and +60 … +300 s, mean of the 98. This keeps each whale's own rhythm, its pace in those minutes and the distance.
7. **Ratio** = all observed / all due.

**Unit: the UTC day** of the arrival. The 95% range comes from drawing whole days again 2,000 times.

**Near: 5 to 15 km.** 15 km is the authors' limit for a neighbour. Their team gives a middle loudness of 166 dB for a boing and 79 dB for the noise in its band ([Helble et al. 2020](https://doi.org/10.1121/10.0000596)); by simple spreading a boing still arrives at about 81 dB from 15 km. Under 5 km one whale may stand in the table as two. **Far: 45 to 90 km**, where it would arrive some 10 dB below the noise.

## Counts, blind to the outcome

| Distance | Calls heard | Pairs | Days | Listener's calls due by chance | Share of the fullest day |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 to 5 km | 1,631 | 128 | 77 | 239 | .47 |
| **5 to 15 km** | **45,773** | **892** | **217** | **4,527** | .11 |
| 15 to 30 km | 254,100 | 2,857 | 296 | 16,269 | .10 |
| 30 to 45 km | 262,042 | 3,472 | 304 | 13,804 | .09 |
| **45 to 90 km** | 207,208 | 2,952 | 281 | 9,440 | .10 |

Days are uneven: the 217 near days weigh as much as 23 equal ones. Of the 4,527 calls due, 2,911 belong to listeners that call fast. The claim concerns a part of the table: 40,050 of the 223,727 calls (18%) reach such a near listener on record, and 994 of the 2,162 tracks are such listeners.

## Rule

- **Answer:** near ratio at least 1.10, its range above 1, also without the day that moves it most, range of near / far above 1, and near ratio above the not-yet-heard ratio.
- **Hold back:** the mirror of this, at most 0.90 and below.
- **No reaction of a tenth:** the whole near range lies between 0.90 and 1.10.
- **Undecided:** anything else.

**The mirror in time.** "Not yet heard" is the same ratio for the listener's calls between −2 × distance / 1.5 km/s and 0 s before arrival. The two calls are then closer in time than the sound needs, so neither whale can be reacting. Calls still earlier are not a clean mirror, because the neighbour may be reacting to them.

## Can the rule tell? Real tracks, link cut

Each real track is moved in time by its own random amount, up to 15 minutes either way. That cuts any link and keeps every whale's rhythm, path and gaps. Then an effect or an artefact is added.

| Made-up case | Runs | Verdict | Near ratio, mean | Not yet heard, mean |
| --- | ---: | --- | ---: | ---: |
| **No link** | 100 | "no reaction of a tenth" in 100 | 1.002 | 1.003 |
| Noise hides half of all calls, a third of the time, in spells of 3 to 20 minutes | 100 | "no reaction" 99, undecided 1 | 1.029 | 1.032 |
| Overlap hides calls at the recorders, made harsher than the real finder | 100 | "no reaction" 87, undecided 13 | 1.048 | 0.737 |
| 20 whales split into two tracks 6 km apart | 100 | "no reaction" 59, undecided 40, **hold 1** | 0.957 | 0.959 |
| Answer, +15% calls after a heard call | 40 | answer 37, undecided 3 | 1.117 | 0.971 |
| Answer, +20% | 40 | answer 40 | 1.147 | 0.966 |
| Hold back, 15% of the calls due then come 15 s later | 40 | hold 40 | 0.870 | 1.036 |
| Hold back, 20% | 40 | hold 40 | 0.836 | 1.039 |

**False yes: 0 of 100 with no link, 1 of 400 in all four cases without a reaction. Found: at least 92% at 15%.** The real range contained 1 in 96 of the 100 unlinked runs. The artefacts can move the ratio by 3 to 5%, so a range that merely leaves 1 is not read as a reaction. Program: [boing.py](boing.py), [full output](made-up.txt).

A planted answer of +20% means one extra call for about 50 calls heard. That is smaller than what is reported elsewhere: 1.31 times for humpbacks with the published callers in T-2408, and about 2.5 times in the second after another's coda in tagged sperm whales ([T-737](../../theories/current/wearer-join.md)).

## Planned rows that do not decide

Fast listeners (8 or more calls within 320 s either side) and slow ones; 0 to 4 s and 19 to 34 s after arrival; 3 to 5, 15 to 30 and 30 to 45 km; each season; without the pair that moves the result most.

## What it cannot show

- Slower reactions, over minutes, such as the published change of pace. The chance level comes from 1 to 5 minutes away and follows them.
- A reaction of less than a tenth, or one that only few whales show.
- Whether an answer means anything. Also not tested: calls to a whale that is silent, changes of pitch or course.
- Anything directly about sperm whales. It is another species, a lone caller with one call type.
