# Plan: is a hunt nobody has heard yet a fair control, and does the answer hold on other whales?

Owner @brechka. Agent: Claude (Opus 5.6) through Claude Code. Written 24 December 2026, before the real depths of the March whales went into this model.
Parent: [T-1369](../../theories/failed/companion-depth.md), track [T01](../../theories/current/dive-intention.md).

## Question

A sperm whale is about to dive and has just been able to hear a companion hunt. Does it then hunt nearer to that companion's depth?
T-1369 found a link and retired it, because the companion's **next** hunt, which nobody could have heard, told more than the latest one: "A cue that works better before it exists is not a cue."

Two things may be wrong with that control.

- **Shared drift.** The listener's own last hunts are in the model, and they already hold what the past had to say. The companion's next hunt lies on the other side of the forecast. So it should win whenever the whales drift together, listening or not.
- **Two listeners.** If both whales listen, the companion's next hunt follows the hunt we forecast.

| Explanation | What it predicts |
| --- | --- |
| The listener uses what it heard | A pull toward the companion's latest hunt that a shared drift does not explain |
| Whales share a depth that drifts (**strongest rival**) | Hunts close in time are alike whoever came first. No pull is left once the drift is in the model |

**Closest results and what is new.** T-1369 used ten dates, scored here again only as a side row. [T-1566](../../theories/current/same-depth-again.md) showed on the March whales that two whales are nearer in depth in the *same* dive than in the dives beside. It did not ask whether the companion's *earlier* hunt tells more than a shared drift does. T-1643 dropped a test of pull after rich hunts for lack of power.
Shared encounters: March 2007 with T-1540, T-1565, T-1566, T-1642, T-2405, T-2477, T-2488, T-2544 and T-2620. **So the result is exploratory**, on whales that T-1369 did not use. The depth archive has no sound. "Heard" means "could have been heard".

## Part 1. The control on made-up whales (done, [control.txt](control.txt))

Depths are made by the model below on the real timetable of T-1369's ten dates, with a known pull, 400 worlds a row. Then its comparison is run: slopes of the latest and of the next hunt after the listener's last depth and mean of its last three.
No new real comparison is made. Its published slopes come back as +0.08 and +0.45 on 92 hunts (published −0.01 and +0.47 on 90), because I use whole hunts and it used only the part before the listener left.

## Part 2. The test

**Data.** [Irvine et al. 2019](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0. Whales 4400837, 4405841, 4405843 and 4405963, within about 2 km of each other.
Dives of [#2405](../up-together/plan.md): below 10 m, passing 200 m. Those leaving between 27 March 21:50 and 30 March 00:00 UTC, 228 hunts. Depth of a hunt: median of the readings deeper than 80% of its greatest depth. [hunts.py](hunts.py) makes [hunts.csv](hunts.csv).

**Cue.** For each companion, its last hunt that left the surface at least 900 s before the listener did and was back at most 3,600 s before, or is still under way. The whole hunt's depth is used, also when it is under way. With several companions, their mean. 224 hunts have a cue.

**Model.** Let *u* be a hunt's depth minus that whale's mean. Then *u* = *b* × mean *u* of the cue hunts + *s* + *o* + *e*.

- *s*: drift shared by all whales of a day, covariance S² exp(−Δt/T), Δt between the times of leaving.
- *o*: each whale's own drift, same form, independent between whales. *e*: independent noise.
- T of both drifts between 0.5 and 96 h. Whale means by generalised least squares, all else by maximum likelihood (L-BFGS-B, two starts, sizes in [model.py](model.py)).
- *b* is one number for all whales, between −0.95 and 0.95. At 0.2 the listener goes 20 m deeper when the companion was 100 m deeper than usual.

**Score.** Signed root of the likelihood ratio of *b* free against *b* = 0. **Chance:** 999 made-up worlds with the drifts and noise fitted at *b* = 0. One-sided, toward the companion. Bounds from the profile likelihood, one-sided 95%.

**Decision,** the first line that fits:

| Result | Verdict |
| --- | --- |
| p ≤ .05 and *b* > 0 without any one whale | A pull beyond shared drift, exploratory. Not hearing |
| Upper bound below 0.2 | Failed. A pull of 0.2 or more excluded |
| Upper bound below 0.4 | Not shown. A pull of 0.4 excluded, 0.2 not |
| Anything else | Undecided |

**What it can see** ([plan.py](plan.py), 40 worlds a row, so ±8 points). Standard error of *b* about 0.13. No pull: yes in 2 to 8%. Pull 0.2: yes in 22 to 57%. Pull 0.4: 90 to 98%. **A pull of 0.2 will often be missed.**

**Traps** ([traps.txt](traps.txt), 48 worlds each). Six worlds without listening that the model does not describe, such as two shared drifts at once or food that reaches the whales an hour apart. Yes in 0 to 10%.

**Planned checks, no vote.** Only finished companion hunts. Log depth, ranks. Without each whale. Each half. The four April whales, mostly kilometres apart, where no pull is expected. The ten dates of T-1369.

## What cannot be tested this way

Playing the records backwards looks like a neat control. If both whales listen equally, the likeness of any two hunts is the same in both directions of time, so it could not tell listening from drift.

## Seen before writing this

The results named above, each March whale's number of dives and spread of its own depths, and all made-up worlds. In early trials the model ran on made-up depths only. Not the likeness of any two whales' depths in this model.
