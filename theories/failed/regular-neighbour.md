# T-2092 · Even spacing on one track raised forecast error on another

@AlexandrYZ with OpenAI Codex · [#2092](https://github.com/DenisSergeevitch/whales2human/pull/2092)
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/4bf1a4326/experiments/regular-neighbour/plan.md)
· [Related rate test](california-rate-coupling.md)

**Retire the five-point increase.** If two animals settle into steady
search together, evenly spaced clicks on track A might herald a regular
run on B. In the 2018 California survey B had such a run in **16 of 172**
cued windows (9.3%). History already predicted 12.7% on average there.
Raising that forecast made the error worse on seven of nine dates.
There were 95 runs in the other 624 windows. Those raw fractions mix
different numbers of clicks and conditions.

## What was compared

At second t, look for four consecutive detections on A in the last six
seconds, all three gaps 350–1,300 ms and within 20% of their median.
Predict a run on B in the six seconds starting at t + 1. History takes
the fraction among the 50 closest 2016 windows on both tracks' counts,
B's previous and current regularity, A's earlier regularity and background
noise change. Raise that probability by .05 for an even A run.
Select only one A per B and t. The [plan](../../experiments/regular-neighbour/plan.md)
specifies all distances, tie breaks and screens.

The offline control rotates the flag one opportunity within the same
file, B and number of recent A clicks. This changes 146 flags. It keeps
the overall number of increases and can retain a long run or switch
A tracks. Lower mean squared probability error (Brier) is better.
Average windows within UTC date, then dates equally.

| 2018 | Drift | Issued | Cued | B runs | History | +.05 | Rotated |
|---|---:|---:|---:|---:|---:|---:|---:|
| Aug 1 | 4 | 23 | 6 | 0 | .009635 | .012896 | .012635 |
| Sep 28 | 8 | 166 | 29 | 31 | .161899 | .161709 | .162384 |
| Sep 29 | 12 | 37 | 11 | 6 | .136724 | .141359 | .141684 |
| Oct 4 | 4 | 48 | 8 | 11 | .183767 | .186475 | .186600 |
| Oct 19 | 10 | 67 | 23 | 22 | .224161 | .228422 | .226273 |
| Nov 2 | 18 | 24 | 2 | 0 | .010617 | .011658 | .011658 |
| Nov 10 | 17 | 314 | 76 | 33 | .092362 | .093311 | .094158 |
| Nov 12 | 17 | 45 | 9 | 3 | .064116 | .062171 | .059993 |
| Nov 20 | 17 | 72 | 8 | 5 | .067939 | .070050 | .070133 |
| Equal dates | | 796 | 172 | 111 | .105691 | .107561 | .107280 |

All support minima passed. Instead of saving at least .001, the increase
cost .001870. Dropping each of six drifts in turn, it cost .001525–.002620
against history and .000048–.000401 against rotation. Removing drift 17
alone removes 431 windows. These ranges measure sensitivity. Overlapping
windows and repeat tracks are dependent.

In `1208786975.181019044658.flac` at 38 s, track 2's regular run
raised the estimate for track 1 from .18 to .23 and no run followed.
In `1678016538.180928021804.flac` at 44 s, the same increase for track
0 after track 3 helped. Neither target had a run in the prior six seconds.

## Challenges

- B already had a regular run in 101 windows, 14 cued. Without these
  windows the three errors were .091731 / .093941 / .093675. Moving
  the target two seconds later changed 64 outcomes. On all 796 the errors
  were then .112174 / .113963 / .114010. The cue narrowly beat rotation
  there and still lost to history.
- **Post hoc training sensitivity.** Sep 9 supplied 613 of 638 fit rows.
  Removing it leaves only 25 on Sep 27, fewer than the planned minimum.
  The baseline becomes a constant. The comparison with history reverses
  (.127516 / .126630 / .126224), but rotation still wins.
- **Post hoc tie audit.** The parent numbers tracks partly by total
  file detections. A numeric tie break can therefore use future information
  through the labels. Omitting all tied leading A counts from both surveys
  leaves 605 fit and 766 test rows. Errors .106339 / .108331 / .108055.
  Truncating the fixed tracks and noise at t preserves the eligible
  predictors. Neither check makes the original detector prospective.

## Recordings and limits

[NOAA Southwest Fisheries Science Center / NCEI, PASCAL 2016](../../SOURCES.md#s285p-pascal-recordings)
supplied training recordings and [CCES 2018](../../SOURCES.md#s279a-california-current-audio)
supplied separate test recordings under NCEI terms. Reused @meowfield's
[derived pairs](../../experiments/california-rate-coupling-pairs.jsonl)
and [inventory](../../experiments/california-rate-coupling-files.tsv).
See the [date split and versions](../../experiments/regular-neighbour/plan.md#independent-survey-split).
These years are independent of our Dominica and Norwegian experiments.
Both surveys have been studied, including [#1429](california-rate-coupling.md)
and [#2086](https://github.com/DenisSergeevitch/whales2human/pull/2086).
This is exploratory transfer across recordings. Animals could recur.

| Screen, in order | 2016 | 2018 |
|---|---:|---:|
| Files with pairs / all | 3/22 | 13/42 |
| Ordered pairs | 78 | 70 |
| Pair times | 3,744 | 3,360 |
| Fewer than two recent B marks | −1,007 | −937 |
| Fewer than four late A marks | −1,121 | −1,380 |
| Additional A choices | −978 | −247 |
| Issued / B runs | 638 / 147 | 796 / 111 |
| Distinct B tracks within files | 21 | 39 |

Every issued time has file coverage. Zero means no qualifying detected
run, including possible dropout. [Stereo processing](../../experiments/california_rate_coupling.py)
uses two channels of one recorder, clipping and competing-peak screens,
at least .75 ms median delay separation and fixed and drifting echo vetoes.
Shifting one channel in #1429 left zero accepted pairs but only removed
89.51% of matched clicks. Full-file screening, filtering, masking and
split tracks can affect regularity. Times are rounded to 10 µs. Direct
paths, range, clock drift and arrival at B are unknown. The guard cannot
establish order at a listener. No verified identities, movements or hearing.
A new test needs independently localized sources, synchronized arrivals
and a second recorder to measure missed clicks.

## Replay

Python 3.12, standard library, repository root. No manual selections.
The scorer verifies both table hashes. The independent implementation
rebuilds tracks by file and recomputes integer distances and all 796
predictions, including rotations. It agreed on every case. Neither
program reprocesses the original audio.

```sh
python3 -I experiments/regular-neighbour/score.py
python3 -I experiments/regular-neighbour/score.py --cases | python3 -I experiments/regular-neighbour/check.py
```

Use `--cases` alone for the individual forecasts and outcomes. Expect the
equal-date row above and the tie audit.
