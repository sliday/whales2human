# Plan: could an ocean current carry the whales on their common course?

@abarsegov with a Claude Code agent. Written 2026-12-22, before any current value was read.

## Why

[Whales that click at the same time share a course](../../discoveries/shared-course.md). The strongest rival that needs no whale to attend to another is a current that carries all of them.
The recorders had no current meter, so the page could only argue against it from duration and depth. This is a direct check of its size.

## Data

- **Whales:** the published tables of both seasons, `heading-windows.csv` and `season-windows.csv`. All results on them are known (+0.173 and +0.422 m²/s² per component).
- **Current:** HYCOM + NCODA GOFS 3.1 global reanalysis, 1/12 degree, 1994 to 2015, from the public bucket `hycom-gofs-3pt1-reanalysis`. It ends two years before the first whale.
  So it can say **how strong currents at these places and depths get**, not what the current was on a given day.
- Grid cell: the nearest one to each recorder whose sea floor is at least as deep as the recorder. One snapshot every fifth day at a random 3-hour step (seed 1), 14 levels from 0 to 900 m.

## Test

Whales that swim at random and are only carried by the water would share exactly the current. So we put the current in the place of the whales.

1. Each station-day gets a random snapshot of the same place, from the same calendar month or the one before or after, turned by one random angle per recorder (the recorders had no compass).
2. Each whale moves with the current at its own depth. We keep the sideways part, as the recorder sees it, and score it with the same pairs, windows and weights as the real whales.
3. 2,000 draws give the score that currents alone produce.

**The current is ruled out as the explanation** if the 99th percentile of these scores is below **half** of the observed score, in both seasons. Half leaves room for a model that is 1.4 times too slow.
If the 99th percentile reaches the observed score in either season, **the current stays the main rival** and the page has to say so more strongly. Anything between is inconclusive.

Also shown, without a verdict: speeds by depth, the same with all currents doubled, with the strongest of the nine cells around the recorder, and the score of currents above and below 300 m, where the whales gave -0.04 and +0.24.

## What it cannot settle

A model at 9 km spacing misses eddies and slopes smaller than that. Something else that all whales meet, such as prey, is not touched.
