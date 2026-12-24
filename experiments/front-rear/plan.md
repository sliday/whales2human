# Plan: does the whale behind copy the dive of the whale ahead?

Written on 2026-12-23 before scoring. Claude Code (Claude Opus 5.6) for @Anarh2404. The [program](front_rear.py) and its [blind design run](design.txt) are in the same commit.

**Why.** Whales that hunt together share a course and a depth, so a neighbour's movement forecasts a whale's next one even if neither attends to the other. Every test on these tables had to subtract that shared part. Here it drops out by construction. If whales only share water, food and habits, swapping the two whales of a pair changes nothing. If one follows the other by ear, the whale behind should repeat what the whale ahead has just done, more than the reverse.

**Closest result, shared encounters, what separates the explanations.** [T-1522](../../discoveries/group-keeps-course.md) found that neighbours add +0.01 (-0.03 to 0.06) beyond one pooled course, and [T-1257](../../discoveries/shared-depth.md) that hunting whales share a depth. All recordings here were scored there, in #1692, #1789, #1954, #1999 and in my #2289. None sorted pairs by who is ahead (searched in LOG.md and in open and merged PRs). The separating observation is a difference between the two directions inside the same pair and minute: zero for a shared situation, positive for a rear whale that follows. #1931 asked which of two GPS-tagged companions goes first, not which one swims ahead.

## Data

Six tables by @abarsegov from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive): `heading-windows`, `heading-pairs`, `vertical-minutes` (2019-2020) and `season-windows`, `season-pairs`, `season-minutes` (2017-2018), in `experiments/adeon`. SHA-256 are in the program. **Spent recordings, exploratory at best.** No audio. 2018-2019 has no published bearings and cannot enter.

A window is 30 s in 2019-2020 and 60 s in 2017-2018. Window or minute n covers n to n + 1 lengths from the start of the recording. The listed range took the depth out twice ([#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272)), so range R = sqrt(listed² + (recorder depth − whale depth)²), and speed and its error are multiplied by R / listed. Recorder depths: BLE 868, SAV 790, WIL 460, CHB 401 m. The listed depths keep the small effect of that fault.

## Who is ahead

The forecast time is the start of minute k, from k = 3. Everything here uses only windows that end at least 60 s before it.

1. **Course.** U solves (I + Σ M) U = Σ b. Each whale with two windows or more gives M = mean of w·q·qᵀ and b = mean of w·v·q, with q = (−sin a, cos a), a its bearing, v its sideways speed, w = 1 / (error² + 0.7²). Whales of this recording enter with the allowed windows, whales of recordings at the same site that started up to 1.5 h earlier with all of theirs.
2. **Place.** R·(cos a, sin a) in the last allowed window of each whale.
3. **Ahead.** The second whale is ahead by the part of the line between them that lies along U.
4. **A pair-minute counts** if |U| ≥ 0.3 m/s, the distance along the course is at least 200 m, and it is at least half of the whole horizontal distance (within 60° of the course). Pairs are those of the two pair tables.

## Score

Depth z of minute n. Last rate p = (z[k−1] − z[k−3]) / 120 s. Next rate f = (z[k+2] − z[k]) / 120 s. All eight depths of a pair must exist. For rear r and front h

**index = Σ (f_r·p_h − f_h·p_r) / Σ ½ (p_r² + p_h²)**

A movement that both share, one whale's habit of going on as before, and a steady error in the rate of either whale cancel in the top line. A front whale that copies the rear one gives a negative index.

**Uncertainty.** If front and rear do not differ, turning the course of a whole station-day round only changes the sign of its top line. All 2¹³ sets of turned days give a two-sided p. The interval holds the values, on a grid of 0.01, that this test does not reject at 5% after value × bottom line is taken from each day.

## Known before the score

[Design run](design.txt), with a front label drawn at random for each pair, so the real order stays unseen: 255 pair-minutes, 90 pairs, 43 recordings, 13 station-days. One day has 35%.

| Share of the front's movement that the rear copies | Mean index | Seen |
| ---: | ---: | ---: |
| 0 | 0.00 | 5.0%, and 4.0% the wrong way |
| 0.3 | +0.27 | 65.5% |
| 0.4 | +0.36 | 81.0% |
| 0.5 | +0.44 | 90.0% |

So weak copying, 0.2 or less, would be missed in most tries. The first design used a bootstrap of days. It gave 14% false alarms and was replaced before any real label was used.

## Verdict, scored once

- **The rear whale follows:** interval above 0, and the index is positive in each season and without the heaviest day. The mirror image: the front whale follows.
- **Not shown, copying of half is excluded:** interval includes 0 and ends below the index of a rear whale that copies half.
- **Undetermined:** anything else.

**What a pass would not show.** A front whale that meets the food first and dives first gives the same sign without any listening. A pass would need a test of that.
**What a miss would not show.** That whales ignore each other: both may copy equally, copy after more than about four minutes, or copy something other than depth.

**After the score, deciding nothing:** pairs beside each other, the horizontal movement scored the same way, a later and a closer response, and other limits for distance and course. A second program from this text, sharing no code.
