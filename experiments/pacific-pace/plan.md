# Plan: do sperm whales heard together off California click at a similar pace, and is it their size?

Written on 2026-12-23, before a pace or a pulse spacing from any held-out recording was seen. Owner @abarsegov, with a Claude Code agent.

## Why

On seafloor recorders of the western Atlantic whales that hunt at the same time [click at a similar pace](https://github.com/abarsegov/whales2human/blob/claude/adeon-click-pace/discoveries/shared-pace.md): +0.49 (0.28 to 0.65) in recordings kept for tests, but the main one of three tests did not confirm it. Two things are open.

1. **Does it hold in another ocean, with another instrument?**
2. **Is it size?** Large whales click more slowly ([Solsona-Berga et al. 2022](https://doi.org/10.1002/rse2.278)). In the Atlantic recordings we could read size only roughly. These recordings hold higher frequencies, and both families and large males.

Already known here: @meowfield tested whether one whale's *change* of pace within six seconds is followed by another's, on 64 files of the same buoys, and found nothing ([T-1429](../../theories/failed/california-rate-coupling.md)). Nobody has compared the pace itself.

## Data

NOAA's drifting buoys PASCAL 2016 ([S285P](../../SOURCES.md#s285p-pascal-recordings)) and CCES 2018 ([S279A](../../SOURCES.md#s279a-california-current-audio)), two hydrophones one above the other, files of two minutes. [`files.csv`](files.csv) lists every file with at least 20 published sperm whale clicks ([S285A](../../SOURCES.md#s285a-adrift-markers)).
Encounters and their split are those of [T-1507](../california-codas-plan.md) by @yesetsissenov, drawn at random for another question: detections less than 24 h and 200 km apart are one encounter.

| Part | Files | Use |
| --- | --- | --- |
| Development | 177 | all looked at |
| Held-out | 874 | **the test**. Being reduced to tables of clicks while this is written. Nobody has looked at them |

Some held-out files were opened before for other questions (codas, clicks and arrival times). Five were read in T-1429.

## Measure

[`buoys.py`](buoys.py) and [`score.py`](score.py), in this commit.

- **A whale** is a line of clicks whose delay between the hydrophones changes slowly. Rhythm is not used to find it. Its pace is the median of the steady intervals of 0.35 to 2 s, at least 20 of them.
- **An echo** repeats the clicks of its whale at a fixed delay. A line that repeats another with half of its clicks at any delay up to 6 s, or three tenths within 0.14 s, is dropped. The surface echo of a buoy at 100 m comes within 0.133 s.
- **A pair** is two whales in one file, for 20 s or more, at least 0.3 ms of delay apart.
- **Score** as in the Atlantic: 1 if two whales always share a pace, 0 if they are as different as whales of other encounters. A day of an encounter counts by its number of pairs up to five. In the Atlantic single-pair days had too much weight.
- **Interval**: 95%, whole encounters drawn at random. **Chance**: one whale of each pair replaced by a whale with company from another encounter of the same survey.
- **Size**: the spacing of the pulses inside a click grows with the head. It must show on both hydrophones and in both halves of the clicks. A reflection near the buoy differs between hydrophones.

**Development** ([output](development.txt)): +0.81 (0.50 to 0.96), 92 pairs, 8 days, 6 encounters. Clear spacing for 30% of the whales, 2.5 to 9 ms. In one encounter large whales click every 0.8 s, in another equally large ones every 1.7 s. That is why we doubt that size is all.

## Rules

1. **Whales heard together share a pace here too** if the interval lies above 0 and at most 2.5% of the draws score as high.
2. **Size is not all of it** if the interval of "neighbours beyond length" lies above 0, for whales with a clear spacing. A curve in their own length is taken out.
3. **Longer whales click more slowly** if the interval of "length alone" lies above 0.
4. With fewer than 8 encounters no verdict on that rule. An interval that includes 0 means not confirmed.

Reported without a vote: both faster than 1.2 s, each survey, noise and loudness, whales over 6 ms only (large males).

**How rule 2 can mislead.** Error in the measured length leaves some of the effect of size to the neighbours. We will report how large that error would have to be to explain everything. If less than half of the spread would have to be error, we will not say that size is ruled out.

## What it cannot say

- **Why.** The same food, depth or place would also give a common pace. It is a shared situation and no evidence that whales listen to each other.
- Whether whales of one encounter are the same individuals from file to file.
