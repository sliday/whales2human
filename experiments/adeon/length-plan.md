# Plan: are whales that hunt together of similar length, and is that why they click at a similar pace?

Written on 2026-12-23, before the length of any whale outside Blake Escarpment was computed. Owner @abarsegov, with a Claude Code agent.

## Why

Whales that hunt at the same time [click at a similar pace](../../discoveries/shared-pace.md). Two rivals explain it without any listening: bodies of similar size, or the same food. Size can be measured from the same recordings. Each click of a sperm whale is a series of pulses, and their spacing grows with the head and so with the body ([Gordon 1991](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x), [Growcott et al. 2011](https://doi.org/10.1121/1.3578455)).

## Measure

[`length.py`](length.py), in this commit. The mean cepstrum of up to 600 clicks of one whale has a peak at the pulse spacing. We keep it only if it is clear: between 1.9 and 9 ms, at least 6 times the scatter where nothing is expected, the same within 0.08 ms in both halves of the clicks and within 0.12 ms on three of four hydrophones.
A pair, the score, the interval and the whales of other days are those of [the plan for the pace](pace-plan.md), with the logarithm of the spacing in place of the pace. Every station-day counts once.

## Data

| Recorders | Use |
| --- | --- |
| Blake Escarpment AMAR384 and AMAR705, 2018-2020 | Development, all looked at |
| SAV AMAR509 and AMAR679, WIL AMAR504 and AMAR532, HAT AMAR378, VAC AMAR510, JAX AMAR495, CHB AMAR706, 2018-2020 | **Test.** Their paces are known, except at AMAR679 and AMAR532. No length has been computed |

The recorders of 2017-2018 were sampled at 8 kHz, too low for this measure. While this is written the audio of the test recorders is being reduced to cepstra. Nobody has looked at them.

**Development** ([output](length-development.txt)): whales with company have a clear spacing in 38% of cases, middle 3.07 ms. Likeness of length +0.46 (0.28 to 0.63) on 48 station-days, whales of other days -0.04. Longer whales click more slowly. With length taken out, the likeness of pace falls from +0.44 to +0.31 (0.13 to 0.47).

**Tried to break it in development.** The spacing does not go with the angle above the horizon (r +0.06), the distance (-0.06) or the depth (-0.05), so it is no reflection from the sea floor. *(Note of 24 December 2026: the figure for depth was wrong. Among these whales log spacing and depth go together by r -0.24, -0.36 to -0.09, [output](length-depth.txt). Within one recording it is +0.04. The rules below are unchanged.)* It goes with noise (r -0.42 and -0.26 in the two seasons). With noise and loudness taken out the likeness of length is +0.44 (0.24 to 0.63). Whales on opposite sides of the recorder are as alike as neighbours (+0.63 and +0.30), so clicks of one whale in the beam of the other do not make it.

## Rules

1. **Whales of one company are of similar length** if the interval lies above 0 and at most 2.5% of the draws with whales of other days score as high.
2. **Longer whales click more slowly** if the interval of the change lies above 0.
3. **Length does not explain the whole likeness of pace** if the interval of "pace, length taken out" lies above 0. If it includes 0, nothing is decided, because taking length out also costs whales. A curve fitted to the test whales themselves is taken out, which gives size as much as it can take.
4. With fewer than 10 station-days that have a pair with both lengths, no verdict.

Without a vote: both spacings below 3.4 ms (no grown males), each site.

## What it cannot say

- Length in metres is uncertain by some 5 to 10%. We report milliseconds.
- Why whales of one size hunt together. Families and groups of young males are well known.
- That what remains of the common pace is food. It could also be anything else the whales share.

## Outcome

Written on 2026-12-23 after the [score](length-test.txt). The rules are unchanged since commit 144d23433. Afterwards only two wrong DOIs were corrected.
The list of files of AMAR509 and AMAR504 was empty in our working folder, so their audio was fetched after the plan was frozen and before anything was scored.

| Rule | Result | |
| --- | --- | --- |
| 1. Similar length | +0.29 (**-0.03** to 0.61), 0.15% of draws as high | **not confirmed**, one of two conditions met |
| 2. Longer whales click more slowly | +0.3% (-1.8 to 3.0) per 10% of spacing | **not confirmed** |
| 3. Length does not explain the whole likeness of pace | +0.37 (0.11 to 0.60) with length taken out, +0.39 before | **met** |
| 4. At least 10 station-days | 46, 140 pairs | met |

**Rule 3 is met, but weakly tested here.** Measured length told nothing about pace at these sites, so taking it out could change little. If only 20% of the spread in measured length were true, size could still carry the whole likeness. At Blake Escarpment that limit is 45%. We thought of this only after the score.

The whales of the test are longer, middle spacing 4.05 ms against 3.07 ms at Blake Escarpment. Only 10 pairs have both spacings below 3.4 ms, so the line without grown males says nothing.
By site, no vote: VAC +0.65 (0.30 to 0.84), SAV +0.14 (-0.37 to 0.80), JAX and WIL have few days ([checks](length-after.txt)).
