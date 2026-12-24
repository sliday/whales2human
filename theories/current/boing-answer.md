# T-2687 · Planned test undecided; slow minke whales may wait after a distant neighbour's call (seen only afterwards)

**The planned test is undecided.** It asked whether a minke whale calls more or less in the seconds after a neighbour's call reaches it from 5 to 15 km. It found 4,366 calls where 4,527 were due: 0.96 times the usual (95% range 0.90 to 1.00). That is no answer and no clear holding back. The result sits on the border: with other random draws, about half the runs would read "no reaction as large as a tenth" instead.

**A stronger pattern appeared when we looked closer, after the score.** Whales that call slowly, about every 7 minutes, seem to wait. From 10 to 30 s after another slow caller's sound *arrives* from 10 to 45 km, they make **about two thirds** of their usual calls: 0.65 times (0.62 to 0.68), or 0.68 (0.66 to 0.71) with a wider idea of "usual". Fewer calls than due came on 211 of 221 days with enough calls, and in all five seasons.

**The silence moves with the travel time of the sound.** A call from 13 km needs 9 s to arrive, and the quietest 20 seconds start about 23 s after it was made. From 42 km it needs 28 s, and they start after about 40 s. Weather, hour or season would not do that. A reaction to the heard sound would.

**So far this is exploratory.** We chose the 10 to 30 s and the split into slow and fast callers after seeing the data. It needs a fresh season or another place.

This is about minke whales, not sperm whales. Nobody here has listened to the sounds.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) · 24 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the score](../../experiments/boing-answer/plan.md) (`b6d003367`) · [output](../../experiments/boing-answer/output.txt) · [replay](#replay)

## Why minke whales

We ask whether one sperm whale's sound changes what another does. Mostly we do not know who called, where the listener was, or when the sound got there.

Off Kauai the US Navy has recorders on the sea floor. [Martin et al. (2022)](https://doi.org/10.3389/fmars.2022.897298) used 47 of them to place 223,732 calls of minke whales, named *boings*, and joined them automatically into 2,245 tracks, each meant to be one whale. So caller, listener and distance are known, as far as the tracks are right. They showed that a minke often switches from a call every 7 minutes to one every 40 seconds when another caller is near.

**Others noticed parts of this before us.** Thompson and Friedl (1982) proposed about 6 minutes between calls alone and 30 s with another caller in earshot. We know that paper only through Martin et al. [Norris et al. (2017)](https://doi.org/10.1111/mms.12397) write that boings "almost never overlap in time", and that calls a few seconds apart sometimes come from "counter-calling animals". An abstract by [Norris et al. (2011)](https://doi.org/10.1121/1.3654278) on work off Kauai and the Marianas also mentions counter-calling. Martin et al. show a whale that stopped calling while a fast caller was about 11 km away. New here is the timing against the *arrival* of the sound, over many placed pairs. Our search for earlier reports was short.

## The planned test

"Due" is the listener's own number of calls when the arrival is moved by 1 to 5 minutes. It keeps each whale's rhythm and the busy minutes. Ranges come from drawing whole days again.

| | Observed | Due | Ratio | 95% range |
| --- | ---: | ---: | ---: | --- |
| **5 to 15 km, 4 to 19 s after arrival** | 4,366 | 4,527 | **0.96** | 0.90 to 1.00 |
| Without the day that moves it most | | | 0.95 | 0.88 to 0.99 |
| 45 to 90 km, meant as "too far to hear" | 9,015 | 9,440 | 0.96 | 0.93 to 0.98 |
| 5 to 15 km, before either could hear the other | 3,420 | 4,350 | 0.79 | 0.73 to 0.83 |

By the rule, a range wholly between 0.90 and 1.10 would have meant "no reaction of a tenth". The lower end is 0.899. The verdict is **undecided**, by a hair: the range comes from random draws, and with 200 other draws the same program said "undecided" 105 times and "no reaction of a tenth" 95 times ([output](../../experiments/boing-answer/after-review.txt)). We keep the word given by the program and the draw fixed before the score.

The planned rows showed why. Fast listeners: 1.06 (1.02 to 1.09). Slow ones: 0.80 (0.72 to 0.86). From 19 to 34 s after arrival: 0.90 (0.85 to 0.93). At 15 to 30 km: 0.87 (0.83 to 0.91).

**Three choices of our plan hid the pattern:**

- It mixed slow and fast callers. Fast ones make 64% of the calls due and show no waiting.
- It looked too early, 4 to 19 s. The quiet time is deepest at 15 to 30 s.
- It took whales over 45 km away as unable to hear. They show a weaker form of the same pattern, so they were a poor comparison.

## What we saw after the score

Calls 10 to 30 s after arrival, observed against due. "Slow" is at most 7 calls in the 640 s around the moment. "Due" is the listener's own pace 2 to 5 minutes away. The second column takes all 5 minutes on both sides instead; the [next part](#slow-pairs-keep-out-of-step) says why.

| Distance | Slow listener, slow neighbour | Same, wider "usual" | Slow listener, fast neighbour | Fast listener, slow neighbour |
| --- | ---: | ---: | ---: | ---: |
| 5 to 10 km | 0.70 (0.53 to 0.84) | 0.76 | 0.86 | 0.97 |
| **10 to 20 km** | **0.52 (0.47 to 0.57)** | 0.58 | 0.92 | 0.99 |
| **20 to 30 km** | **0.58 (0.54 to 0.62)** | 0.62 | 0.94 | 1.02 |
| **30 to 45 km** | **0.75 (0.72 to 0.77)** | 0.76 | 0.98 | 1.00 |
| 45 to 60 km | 0.86 (0.83 to 0.89) | 0.87 | 0.99 | 1.05 |
| 60 to 90 km | 0.89 (0.84 to 0.94) | 0.91 | 0.95 | 1.05 |

Two fast callers: 1.00 to 1.04 up to 60 km. Ranges for every cell are in the [output](../../experiments/boing-answer/after-output.txt).

**When it starts and ends** ([5 seconds at a time](../../experiments/boing-answer/profile.txt)). Calls are fewest about 15 to 30 s after arrival.

| Distance | First 5 s after arrival | 60 to 90 s after arrival |
| --- | ---: | ---: |
| 10 to 20 km | 0.85 (0.77 to 0.92) | 0.85 (0.82 to 0.89), not yet back |
| 20 to 30 km | 0.88 (0.83 to 0.93) | 1.01 (0.98 to 1.04) |
| 30 to 45 km | 0.98 (0.95 to 1.02) | 1.04 (1.03 to 1.06) |

So nearer than 30 km calls are already 12 to 15% low as the sound arrives. Beyond 20 km they are back after 35 to 50 s.

The weaker effect of a fast neighbour is partly built in: it calls again after some 40 s, so there is hardly an undisturbed time to compare with.

### Slow pairs keep out of step

Two slow callers avoid each other over the whole cycle, not only just after a call. At 10 to 20 km, against the pace 2 to 5 minutes away ([reviewer's count](../../experiments/boing-answer/review_check.txt)):

| Seconds from arrival | −210 to −180 | −60 to −30 | −30 to 0 | 0 to 30 | 30 to 60 | 60 to 90 | 90 to 120 | 150 to 180 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Times the usual | 1.11 | 0.56 | 0.71 | 0.60 | 0.73 | 0.85 | 0.92 | 1.13 |

Calls are most frequent about 3 minutes from the other's call. That lies inside our "usual" time, so 0.65 probably overstates the dip. The 0.68 counts the dip itself as part of the usual and may understate it. The low values before arrival are partly the mirror image: there the *neighbour* has just heard the listener.

## Attempts to break it

| Other explanation | Check | Result |
| --- | --- | --- |
| Both whales follow the same outside clock | Work out the arrival with a wrong speed of sound | The dip is deepest at the true 1.5 km/s: 0.70. At 1 km/s 0.78, at 3 km/s 0.81, with no travel time 0.88 |
| The finder loses a call that follows another | A lost call leaves a gap of two usual gaps | Such gaps are not more frequent: 7.3% against 7.3%. Slightly longer gaps are: 29.4% against 25.2%. Made-up losses give the first picture, made-up waiting the second |
| Same, by another route | Fast listeners pass through the same finder | They miss nothing (0.99 to 1.02 at 10 to 45 km) |
| A few whales or days | Leave out the heaviest day; count days and tracks | 0.65 still. 783 of 908 tracks with 5 or more calls due are below |
| Bad positions outside the field | Only whales inside it | 0.60 (0.55 to 0.65) |
| Chance of the method | Tracks moved in time, 40 runs | 0.98 to 1.02 |
| "Slow" was judged partly by the quiet moment itself | Judge both whales only by the 320 s before | 0.67 (0.64 to 0.70) |
| The finder loses calls, in two made-up forms (reviewer's test) | Lose calls on tracks moved in time, then try speeds of sound | Neither copies the real picture: one is deepest with no travel time, the other at 2 km/s |

The authors checked 26 tracks by hand and found 4.6% of the calls missing, mostly thrown out by the step that places them. That is far less than the dip.

**One thing we cannot explain.** Some calls are also missing *before* either whale could hear the other: 0.84 among two slow callers at 10 to 45 km, 1.00 among two fast ones. A likely reason, not tested, is the wider pattern above: two whales that waited for each other last time are still out of step. The finder may also lose a few there, since double gaps are a little more frequent (7.6% against 7.4%, which may be chance).

## What follows for sperm whales

- **Can follow:** a reaction to a call can be a *silence*, tens of seconds long, in an animal more than ten kilometres away. A test that looks only for replies in the next seconds would miss it. A test that mixes animals in different states can come out empty, as ours did.
- **Can follow:** the travel time is a strong check. If a pause in one whale moves with its distance from the caller, shared surroundings are ruled out. It needs positions of both whales, which our coda tables do not have.
- **Does not follow:** that sperm whales wait, listen or answer. The short pause after another whale's coda ([T-1402](pause-summary.md)) lasts about two seconds, much of it is the whale's own pause after its own coda, and who makes the rest is open. This page does not change that.
- **Does not follow:** that a boing means something. Waiting may serve only to be heard, or to hear better.

## What would settle it

A fixed test on boings not in this table: slow with slow, 10 to 45 km, 10 to 30 s after arrival, at most 0.80 with the range below 1, and deepest at the true speed of sound. The recorders off Kauai have run in other years. We found no open table of those. The older open set from the same place, [DECAF](https://seamap.env.duke.edu/dataset/675/html) of 2006 and 2007, has by its description about three hours of calls joined across recorders, partly in ten-minute pieces. That is too little.

## Limits

- Every row of the open table was used in the first look. There is no untouched part.
- **The tracks are automatic.** The authors checked by hand only the 509 that touch a central area of 16 by 39 km, and joining or removing tracks there cut their number by 15.7%. One whale can stand as two tracks close together. The open copy does not say which tracks were checked. One whale in two tracks would also look like two that keep out of step. That is unlikely more than 10 km apart, and its quiet time would not move with the speed of sound, but we did not test it.
- A track is not a named whale. One animal may return in many tracks.
- The open copy has no track number. We cut it where the time runs back or a gap exceeds 40 minutes. That gives 2,162 tracks instead of 2,245; about 83 pairs of tracks are joined.
- The direction of the reaction is not separate in two slow callers: each is listener and neighbour in turn.
- Whether a boing can be heard at 45 to 90 km was not checked.
- Only calling whales are in the table. Silent listeners are unknown.

## Checks

A second program with the standard library only gives the same counts: 4,366 and 4,526.8 near, 9,015 and 9,439.7 far, 11,643 and 17,883.6 for the later result ([output](../../experiments/boing-answer/check.txt)). The same agent wrote it.

A second agent of the same model reviewed the study. It wrote its [own program](../../experiments/boing-answer/review_check.py) from the plan's text and got the same counts ([output](../../experiments/boing-answer/review_check.txt)). No person has checked the result.

Before the score the rule gave no false yes in 100 runs on tracks with the link cut, one in 300 with artefacts added, and found a planted 15% effect in at least 92% of runs.

## Corrected after review

24 December 2026, after the second agent's review. No count changed.

- The first text gave the planned verdict as a firm miss of the 0.90 limit. It depends on the random draw.
- It said calls are usual just as the sound arrives and back after 35 to 60 s. That holds only at 30 to 45 km for the arrival, and not within 90 s at 10 to 20 km.
- It gave 0.65 alone. The wider "usual" and the out-of-step cycle are new.
- It called every track one whale, and the starts of the quietest 20 seconds the start of the quiet time.
- It did not name the earlier reports of counter-calling, and its title carried only the later pattern.
- A stray timing line was removed from `after-output.txt`.

## Replay

Python 3.11 or newer. All but `check.py` need numpy. `BOINGS` is a file outside the repository, SHA-256 in [inputs.sha256](../../experiments/boing-answer/inputs.sha256).

```sh
cd experiments/boing-answer
python3 -I boing.py fetch BOINGS             # about 5 minutes, or from_bucket.py with one public file
python3 -I boing.py counts BOINGS
python3 -I boing.py made-up BOINGS 100 20261224   # about 20 minutes
python3 -I boing.py score BOINGS             # output.txt
python3 -I after.py BOINGS                   # after-output.txt, 3 minutes
python3 -I lost_or_late.py BOINGS            # lost-or-late.txt
python3 -I profile.py BOINGS                 # profile.txt
python3 -I check.py BOINGS                   # check.txt
python3 -I after_review.py BOINGS            # after-review.txt
python3 -I review_check.py BOINGS            # review_check.txt
```

Data, [S2687M](../../SOURCES.md#s2687m-minke-whale-calls-off-kauai): Guazzo, R. (2022), *Minke whale localized acoustic detections off Kauai*, version 1.0.0, Naval Information Warfare Center Pacific, OBIS-SEAMAP, [doi:10.82144/505c7146](https://doi.org/10.82144/505c7146), CC BY-NC 4.0, read through [OBIS](https://obis.org/dataset/a980a1b5-c77e-43ee-8548-f9a5eb506e2a). First described by Martin, Guazzo, Helble, Alongi, Durbach, Martin, Matsuyama and Henderson (2022). The table is not copied here.
