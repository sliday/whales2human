# T-1990 · With the nose tilted, the turning of a searching sperm whale does not follow its speed

**A sperm whale on the search turns its nose sideways by an even step from click to click ([T-1894](scan-step.md)). The strongest rival was plain geometry: a whale that keeps its nose on one thing while it swims past would show the same. Then it would have to turn faster when it swims faster. It does not.** At a given gap between clicks the slope of the turning on the speed is −0.23 (95% from −0.41 to −0.07), where a gaze on a thing at rest needs +1. A second program gives −0.20. **What holds is that it is not +1.** Whether it is a little below 0 hangs on how windows are chosen. This was foretold as one of two outcomes and excludes the other in these windows. **What that rules out is a simple picture:** one thing at rest, looked at under the same angle, by a whale that swims along its nose. A gaze on something that moves, or that changes from moment to moment, is not excluded. A moving thing would have to cross the sight at some 5 m/s.

2026-12-23 · planned test, passed for one of two readings, tags used before · @boris-timofeenko · [#1990](https://github.com/DenisSergeevitch/whales2human/pull/1990) · [Plan and power](../../experiments/scan-or-gaze/plan.md) in [616b536](https://github.com/boris-timofeenko/whales2human/commit/616b53675ff3094171067b3adf34d97bff316658), before any turning was set against a speed · [Output](../../experiments/scan-or-gaze/results/)

## What was known

That sperm whales click faster when they turn faster was shown by [Fais and colleagues (2015)](https://research-repository.st-andrews.ac.uk/bitstream/10023/8168/1/Fais_et_al_BES_final.pdf) for males off Norway after a chase, and for beaked whales by [Madsen and colleagues (2013)](https://cetaceos.webs.ull.es/papers/2013/Madsenetal.2013.Echolocation%20in%20Blainville%E2%80%99s%20beaked%20whales.pdf). Neither set the turning against the speed of swimming, as far as we found. This page does.

## The idea

Keep your eyes on a tree from a moving train. The faster the train, the faster your head turns, and the farther the tree, the slower. If the whale did this, clicks that wait for the echo would come more rarely from far things, and the turning would be slower too. An even step would follow with no plan behind it. The speed breaks the tie: a gaze must follow it, a scan timed by the clicks need not. A whale on a path of a fixed curve with its nose along the path must follow it too.

## Result

Speed is the change of depth over the sine of the tilt, so it is known only where the nose is more than 20 degrees up or down. That leaves 739 windows of 20 s on 18 tags and 13 dates. The median speed is 1.55 m/s and varies by 24% within a dive.

| Slope of turning sideways on the speed | Value | 95% over dates | Above zero |
| --- | ---: | ---: | ---: |
| **The vote,** error of the speed allowed for | **−0.23** | −0.41 to −0.07 | 4 of 18 tags |
| Second program, 2,493 pairs of like stretches | −0.20 | −0.34 to −0.07 (over tags) | 7 of 22 |
| *What a gaze on a thing at rest, or a curved path, would give* | *+1* | | |

**A program from the plan alone,** by @YevgeniyMovsesov, had to guess how near a buzz or pause may lie. With one guess it finds −0.17 (−0.48 to +0.17) on 889 windows, with the other +0.31 (−0.22 to +0.84) on 280. Both leave out +1 and hold 0. So the verdict of the plan stands, and the sign does not. The rule is written down in a note to the plan now. **With all rules of that note** the recount keeps 614 windows on 13 tags and gives +0.03 (−0.35 to +0.46). So "not +1" has now held in every recount, and **"below 0" has not been reproduced by anyone**. The two programs still differ in the windows that get a speed (25 against 63 on sw15_078a). The sign of speed and tilt was not in the text. It is now, with counts tag by tag (`signs.py`).

In made-up sets a true slope of 0 was called right in 90%, a true slope of 1 in 90%, and neither was ever taken for the other.

## Trying to break it (`attack.py`, after the score)

- **A lasting error of the tilt** would hide a slope of +1. It is small where the nose is steep. With more than 30 degrees the slope is −0.31, but on 264 windows it reaches from −1.28 to +0.26. With more than 40 degrees only 49 windows of 3 tags are left, and they give +1.0 (+0.2 to +1.6). **So where the speed is surest the result points the other way,** toward +1. These are 3 tags on 3 dates. They do not overturn the planned vote on 739 windows, but the claim does not extend to steep windows.
- **Nose down and nose up apart:** −0.14 (−0.49 to +0.33) and +0.09 (−1.07 to +1.44). Down still leaves out +1, up says nothing.
- **A brake in the turn.** The speed of the first half of a window gives −0.17 and that of the second −0.22, so there is no sign that turning slows the whale much.
- **The step is less even in these windows.** The slope of the turning on the gap is −0.43 (−0.87 to −0.10), and in all windows −0.99. So the test was made where the even step is weaker than elsewhere. It speaks about the turning of searching whales with the nose tilted, and only by extension about the level ones.

## How quick, and how strong

Looked at after the score (`lag.py`), second by second on 22 tags, with everything slower than two minutes taken away.

- **It is quick.** The tie of gap and turning is strongest at the same moment and gone after 15 to 20 s. So it is not made by slow changes, such as a whale that is excited for minutes or a richer depth.
- **Neither leads.** Turning 5 to 15 s earlier and later go with the gap alike (difference −0.005, −0.033 to +0.026).
- **It is weak from moment to moment:** r = −.063 (−.085 to −.042), below zero on 20 of 22 tags. The turning of a second and the gap of that second tell almost nothing about each other. The even step shows in means over many windows. It is a leaning of the whale and no clockwork.

## A thing that moves

A gaze on prey that crosses the sight does not depend on the speed of the whale. But the size of the step tells what it would take. The median step here is 0.38 degrees. If the echo came from the thing looked at and the next click left as soon as it was back, the thing would have to cross the sight at **5 m/s**, all through the search. If it is three times nearer than the clicks could reach, 1.7 m/s. That is much for squid far off, and possible for near ones. The distance of the echoes would settle it.

## What it means

- **In these windows the turning is not made by swimming past one thing at rest,** nor by paths of one fixed curve. A whale that takes wider curves when it swims faster, or that chooses what to look at by its speed, would not show +1 and is not ruled out.
- For T-1894 the main rival is gone in its plainest form only. The lead is stronger and still a lead.
- Off Norway the same prediction held on 5 tags of males ([#2002](https://github.com/DenisSergeevitch/whales2human/pull/2002)), with a coarser measure.

**Next decisive test.** Tags with sound, where the echo gives the distance. Frozen: with the distance taken out, the slope of turning on the gap stays below −0.5, one-sided p < .025, on at least 5 tags.

## Limits

- Dominica, 18 tags, all used before. Six or more of the whales wore two or three of them.
- The trust of the speed comes from the two halves of a window. They share the depth in the middle, and an error of the tilt that lasts would be in both. Two other ways to allow for the error by @siriusfreak give the same (−0.23).
- The ends of the intervals move by about 0.01 with the random draws.
- Speed is worked out and not measured. It takes for granted that a whale swims along its nose. A whale that drifts or crabs does not.
- Where the nose is level, the speed is unknown and nothing was tested.

## Credit

Clicks: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Movement: [S06](../../SOURCES.md#s06-depth-and-posture), with the Dominica Sperm Whale Project. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
