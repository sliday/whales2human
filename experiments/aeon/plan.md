# Plan: do a common course and a common pace hold at two recorders of AEON?

Written on 2026-12-23, before any pair of whales of these recordings was formed. Owner @abarsegov, with a Claude Code agent.

## Why

On the ADEON recorders sperm whales that hunt at the same time [share a course](../../discoveries/shared-course.md) and [click at a similar pace](../../discoveries/shared-pace.md). Both rest on one network, 2017 to 2020, and mostly on the Blake Escarpment. For each, one planned test failed: the course at [four shallower sites in 2018-2019](../../theories/failed/shared-course-elsewhere.md), the pace at Blake Escarpment in 2017-2018.

AEON is the network that followed. It has the same kind of recorder, and we have not used it before. So nothing here could shape the rules.

## Recordings

NOAA's archive, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), four hydrophones at 16 kHz, three files an hour, of nine, nine and five minutes.

| Recorder | Place | Depth | Time | What is new |
| --- | --- | ---: | --- | --- |
| WIL AMAR371 | Wilmington Canyon | 460 m | December 2020 to January 2022 | **another year** at a site where we tested the pace before |
| AEON1-NEC AMAR700 | Northeast Channel, Gulf of Maine | 244 m | February 2023 to February 2024 | **another place** |

@yesetsissenov brought AEON into this project and uses the Northeast Channel for [the season](https://github.com/DenisSergeevitch/whales2human/pull/1675) and for a plan about [the moment of single clicks](https://github.com/DenisSergeevitch/whales2human/pull/1863). Neither compares course or pace of two whales. We know of no use of the Wilmington recorder of AEON.

**Seen so far:** the number of clicks in the first 45 s of every hour, and the clicks per file while they are being detected. At Wilmington 451 of 9,616 hours on 166 days pass the entry rule. No direction, whale or pace.

## Measure

All programs are those of the earlier tests, unchanged: [`scan.py`](../adeon/scan.py) finds clicks, [`far.py`](../adeon/far.py) enters hours with at least 30 low clicks and follows whales by direction, [`pace.py`](../adeon/pace.py) gives the pace. [`aeon.py`](aeon.py) scores.

- **A pair**: two whales in one recording for two minutes or more, at least 12 degrees apart.
- **Course**: +1 if every pair drifts round the recorder as whales with a common velocity would, 0 if there is no relation. [How it works](../adeon/far-plan.md).
- **Pace**: 1 if two whales always share a pace, 0 if they are as different as whales of different days. A station-day counts by its number of pairs up to five. At first every day counted once, and days with one pair had too much weight.
- **Chance**: one whale of each pair replaced by one of another day, for the course from a similar bearing, for the pace at least three days away.
- **Interval**: 95%. **Whole weeks** are drawn and not days, because the same whales may stay for days.

## Rules, for each recorder alone

1. **Shared course** holds if the interval lies above 0 and at most 2.5% of the draws with whales of other days score as high.
2. **Shared pace** holds by the same rule, with the number of whales in the recording taken out. Off California that number [explained much of the likeness](https://github.com/abarsegov/whales2human/blob/claude/pacific-pace/discoveries/pacific-pace.md).
3. **Neighbours tell the pace ahead** if they lower the squared error of the pace in the second half of a recording, beyond the whale's own first half, and the interval lies above 0. The weights are frozen from ADEON (0.502 own, 0.228 neighbours, against 0.599 own alone). There it was +4.7% (-1.0 to 9.6), not certain.

- Fewer than ten weeks with a pair: no verdict.
- "Another place" may be said only of what holds at the Northeast Channel. "Another year" only of what holds at Wilmington. A rule that fails is reported next to the one that holds.
- If the array cannot be calibrated, that is fewer than half of the loud clicks fit one array, the recorder gets no verdict.

**Reported without a vote:** drifts without the angle (a turning recorder), same and opposite sides, the vertical wrong by ten degrees, without the two fullest days, pace as it is, noise, loudness and time of day taken out, both slower than 0.45 s (pilot whales click faster), near and far bearings.

## What it cannot say

- **Why.** The same food, current or place could give both. A shared situation is no evidence that whales listen to each other. Rule 3 compares with a noisy measure of the whale's own pace. If it holds, a common level is the first explanation.
- Species is judged by sound: clicks centred below 4.6 kHz every 0.35 to 2 s.

## Outcome

Scored once on 2026-12-23, 06:56 UTC ([output](score.txt)).

- **Northeast Channel.** Shared course +0.01 (-0.14 to +0.24), not confirmed. Shared pace **+0.26 (+0.15 to +0.40), held**. Neighbours telling the pace ahead -11.1% (-20.1 to +0.7), not confirmed.
- **Wilmington: no verdict.** Only 14 recordings had two whales or more. We had counted hours with clicks and not whales.
