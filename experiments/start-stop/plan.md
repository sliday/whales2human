# Plan: do hunting whales start and stop clicking together?

Written on 2026-12-23 after a look at 2023 and before any start or stop of 2022 or 2024 to 2025 was measured. Owner @abarsegov, with a Claude Code agent.

## Why

A sperm whale clicks while it hunts and is silent near the surface. If one whale's clicks, or its falling silent, call another to dive or to stop, their starts or stops should follow each other. [We asked this before](../../theories/failed/dive-follow.md) with 36 cases and could exclude only a very strong habit. The recorders of AEON give thousands.

## Measure

- **Whale:** a direction with hunting clicks, at least 13 degrees from the next. Four hydrophones on the sea floor tell the direction of every click.
- **Start:** a minute without clicks, then at least 25 s of clicking in the next minute. **Stop:** the reverse. The silence must not be noisier than the clicking, so that noise cannot make one.
- **Together:** within one minute, two different whales.
- **Chance:** the second event could fall anywhere in the part of the recording where one can be seen. This is worked out for every pair.
- **Score:** pairs within a minute beyond chance, for every 100 events.

**An audible start is not always a dive.** Clicks are beamed forward, so a whale that turns towards the recorder starts too. A dive lasts about 45 minutes, a recording at most nine, so about a quarter of the starts can be true ones. The score speaks of both kinds together.

## Data

The Northeast Channel at the entrance to the Gulf of Maine, three recordings an hour, in hours with at least 30 low clicks in the first 45 s of the first one. 2023 (AMAR700) for this plan. **2022 (AMAR511) and April 2024 to April 2025 (AMAR370) for the test.**

**Seen before** in the test years: pace and drift of the whales, and how much they click before and after another whale's first slow click. No start or stop, and nothing about two whales in time.

## What 2023 shows ([output](development.txt))

| | Pairs within a minute | By chance | Beyond chance, for 100 events |
| --- | ---: | ---: | --- |
| A start and another whale's start | 757 | 767 | -0.3 (-1.9 to +1.3) |
| A stop and another whale's stop | 792 | 794 | -0.1 (-1.4 to +1.2) |
| A stop, then another whale's start | 808 | 799 | +0.2 (-1.0 to +1.8) |

## Rules, for 2022 and 2024 to 2025 together

The 95% intervals draw whole weeks. For each of the three:

- **Independent** if the whole interval lies between -3 and +3 in 100.
- **Together** if it lies above 0, **apart** if it lies below 0. If both this and the first are true, the effect is real and small, and we say so.
- Otherwise the question stays open.

**We expect** all three to be independent.

**What it can see.** We added starts that follow another whale's within a minute. If 4 in 100 starts have such a follower, one year of data shows it in 72% of trials, with 6 in 100 in all. If only a quarter of the starts are dives, 6 in 100 starts are about one dive in four.

## What it cannot show

Whales that answer after more than two minutes, or that dive together without clicking. And not why whales are independent: they may hear each other and not care.

## Outcome

Scored once on 2026-12-23, 08:58 UTC ([output](test.txt)). All three fell inside the limits: +0.2 (-0.6 to +1.1), +0.5 (-0.5 to +1.6) and +1.9 (+0.8 to +2.9). The third also lies above 0, so by our rule it is real and small in these two years. In 2023 it was +0.2. We test it on other recorders in [others-plan.md](others-plan.md).

**Our guess about dives was wrong.** We wrote that a quarter of the starts can be dives. [Counted after the score](after.txt) it is at most 13%: we hear 12.6 starts in an hour of clicking, and a whale makes about 1.65. Nearly all of our starts and stops are whales that turned towards the recorder or away from it. The test therefore says little about dives.
