# Plan · Would our test of calls before a departure find it in meerkats?

Frozen before any departure was compared with any call. Owner: @NikitaZhidkov. Agent: Claude Code (Opus 5.6). 23 December 2026. No sperm whale is scored here.

## Question

[T-128](../../theories/failed/voice-quorum.md) asked whether a whale at the surface dives sooner after it has heard two or more other whales in the last two minutes. None of 21 moments was followed by a dive, 0.67 were expected. The idea came from meerkats: a group moves off once about three animals have given "move calls" (Bousquet, Sumpter and Manser 2011). [T-1416](../../theories/current/quorum-descent.md) asked it again and was inconclusive.

Nobody has run the test on the animal it came from. We do that, with two questions:

1. **Would T-128 find the meerkats' reaction with as few cases as it had?**
2. **Does it matter that we do not know which call to count?** T-128 counts any coda. In meerkats one kind of call is known to go before moving off, and the most common kind, the close call, is not (same study: group speed 3.3 to 7.1 m/min after move calls, 3.3 to 3.1 after close calls).

## What the explanations foretell

| | Ratio of departures to expected, after two or more callers of | |
| --- | --- | --- |
| | move calls | any calls, equally many |
| The kind of call matters | clearly above 1 | near 1 |
| Calling and leaving only share restless minutes | above 1 | above 1 by as much |
| No link in these groups | near 1 | near 1 |

We expect: the link is there, the test with 21 cues misses it, and it shrinks when the kind is not known.

**Closest work.** T-128, T-1416 and [#155](https://github.com/DenisSergeevitch/whales2human/pull/155) on whales. [T-1936](https://github.com/DenisSergeevitch/whales2human/pull/1936) planted reactions among bat calls; the real bat calls showed none. [T-1419](../../theories/current/human-control.md) and [T-2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) are controls on people, not of departures. This plan shares no recording with any of them.

## Data

Demartsev, Strandburg-Peshkin and colleagues, [doi:10.17632/f6y7pcvz9p.1](https://doi.org/10.17632/f6y7pcvz9p.1), CC BY 4.0, to [Demartsev et al. 2024](https://doi.org/10.1098/rstb.2023.0188). Wild meerkats of three group-years in the Kalahari with collars: position every second, and calls marked by hand with caller and kind. The seven files and their SHA-256 are in `score.py`, which stops if one differs. Our program reads the `.RData` files as data and runs nothing from the download.

**Not used in this project before** (searched: SOURCES.md, LOG.md, theories, open and closed PRs for "meerkat", "Demartsev", "quorum").

**Seen before this plan:** the published results above; the number of calls by date and kind; how far the animals move in 60 and 120 s without regard to calls (15 m or more within 120 s after 13% of slow minutes, 30 m after 2.3%); how many moments have two or more callers, without regard to movement. The counts below. Nothing that joins calls to movement.

| | |
| --- | ---: |
| Dates with marked calls | 23 (6, 10 and 7 per group-year) |
| Listener-days | 200 |
| Move calls | 2,458 |
| Moments | 30,360 in 1,658 stays |
| Cues, two or more callers | 442, in 121 choruses on 22 dates |
| Cues left out for too few comparisons | 195 |
| Placebo cues | 369 |
| Cues with any calls, mean of 10 draws | 401 |

## Rules, carried over from T-128

- **Calls.** Rows with `isCall` 1 and `focalType` F; the same caller, start and end counted once. A move call has `mo` in `stn_call_type`, alone or in a hybrid. The time is `t0GPS_UTC`.
- **Position.** Every 10 s from the start of the day's record, the median of the five seconds around, at least three of them with `gpsOn`.
- **On the patch** (T-128: at 10 m or less): moved at most 5 m in the last 60 s. A stay is an unbroken run of at least 60 s of that.
- **Moment.** Every 10 s of a stay, if the animal moved at most 2 m in the last 10 s (T-128: not yet tilting down), its position is known for the next 120 s, its own sound was marked now and 120 s ago, and at least four animals had marked sound now and 60, 120, 180 and 240 s ago.
- **Voices.** Other animals with a call in the last 120 s, end points included. Known animals, so better than T-128's pulse intervals.
- **Cue.** The first moment in a stay with two or more voices.
- **Departure.** At one of the next twelve 10 s points the animal is at least **30 m** away. That is about as rare as the whale's dive. Also **15 m**, which is the published speed after move calls held for 2 minutes.
- **Expected.** Share of departures among the moments with at most one voice, same animal and date, same time in the stay (0–2, 2–5, 5–10, over 10 min), same own calling in the last 120 s, same answer to "moved over 1 m in the last 10 s". Fewer than 20 such moments: left out.
- **p.** Exact chance of at least so many departures if each cue departs with its expected share. T-128 drew this at random.
- **Placebo.** First moment in a stay with at most one voice in the last 120 s and two or more in the 120 s before.
- **T-128 says "support"** if p < .05, placebo p ≥ .2 and more departures than expected on at least 60% of dates with three or more cues, if there are such dates. "Shared timing" if both p < .05.

**Any calls.** For every date as many calls as there were move calls, drawn at random from all marked calls, so the same number of calls of unknown kind. 100 draws.

**Strangers.** The calls of another date of the same group-year, lined up at the first moment with four marked animals. This keeps choruses and movement and breaks the link.

**A study of n cues.** Draw a chorus (date and 5 minutes) at random, then one of its cues, n times, with replacement. 1,000 studies for 21 cues, 200 for 50 to 800.

## Decision

1. **Is the control valid?** With all cues and 15 m: ratio above 1, 95% range over 2,000 redrawn sets of dates above 1, and p ≤ .05 against 200 strangers. If not, we say nothing about the test.
2. **Does T-128 find it?** Share of studies with 21 cues, move calls, 30 m, and p < .05. This leaves out T-128's other two conditions, in favour of the test. At least 80%: finds it. Under 50%: blind. Between: unreliable. The same for any calls.
3. **Does the kind matter?** Ratio after move calls over ratio after any calls, 15 m, dates redrawn together. Range above 1: matters. Below 1: any call does better. Otherwise undecided.

Also reported, without a vote: three or more callers; only moments when at most a third of the other animals moved more than 5 m in the last 60 s; the share for 50 to 800 cues; each kind of call alone.

## Does the program work?

`score.py --test`, synthetic groups only, 20 studies of each kind ([output](test-output.txt)). Planted effect: leaving three times as likely after two callers. Planted artefacts: "spells", where restless minutes raise calls and leaving alike, and "sight", where animals follow each other by eye and walking animals call. In both nobody listens.

| Planted | Ratio | "Reaction there" | "Kind matters" | T-128 on all cues says support |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 0.81 | 0 of 20 | 1 of 20 | 0 of 20 |
| **Answer** | 1.94 | **20 of 20** | **20 of 20** | 20 of 20 |
| Spells | 1.47 | **19 of 20** | 11 of 20 | 0 of 20 |
| Sight | 1.15 | 5 of 20 | 17 of 20 | 8 of 20 |

- **So decision 1 shows a link, not listening.** Restless minutes pass it. That meerkats listen rests on the published playbacks, and those moved a group only when others called too.
- T-128's placebo catches the restless minutes but not following by sight.
- With nothing planted the ratio is under 1, because a cue is the first moment of its kind in a stay. The test is a little too strict, and the strangers show by how much.

## What this cannot show

- Nothing about whales: a control says what the test can see, not what whales do.
- A meerkat's walk is not a dive, and a move call may be plainer than any coda. If the test misses meerkats it would miss a whale reaction of the same strength. A stronger one it might find.
- Listeners in one chorus are not independent. The strangers and the redrawn dates allow for that, p inside T-128 does not.
- Three group-years, two of them the same group in different years.
