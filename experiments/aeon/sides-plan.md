# Plan: do whales on the same side of a recorder share a pace more than whales on opposite sides?

Written on 2026-12-23 after the score of [the first plan](plan.md), before any whale of the recordings below was formed. Owner @abarsegov, with a Claude Code agent.

## Why

At the Northeast Channel the shared pace held, +0.26 (0.15 to 0.40). Looking at the same recordings again, whales less than 90 degrees apart scored +0.38 and whales further apart 0.00. **This was found by looking, so it needs new recordings.**

It matters for the cause. Noise, the detector, the hour and the season act on every whale of a recording alike, wherever it is. If only whales on one side share a pace, those cannot be the whole reason. The pace then goes with something local, a group or a patch of food.

What we have seen on all recordings used so far:

| Recordings | Near, < 90 degrees | Far, ≥ 90 degrees | Near minus far |
| --- | ---: | ---: | ---: |
| ADEON, development | +0.43 | +0.31 | +0.11 (-0.06 to 0.28) |
| ADEON, test seasons | +0.55 | +0.03 | +0.52 (0.12 to 0.85) |
| Northeast Channel 2023 | +0.38 | 0.00 | +0.39 (0.17 to 0.54) |

**Against it:** at Blake Escarpment, where distances can be measured, the likeness does not fall with distance. It is +0.33 at 1.0 to 1.5 km and +0.39 beyond 2.5 km (1,842 pairs in all). In recordings of the ADEON test seasons that hold both kinds of pairs the difference is only +0.07. So we do not expect a sure pass.

## Recordings

Three recorders of AEON, all their hours, none scored before.

| Recorder | Place | Time |
| --- | --- | --- |
| AEON1 AMAR511 (WAV files) | Northeast Channel | January 2022 to February 2023 |
| AEON1-NEC AMAR370 | Northeast Channel | April 2024 to April 2025 |
| AEON2-ECS AMAR705 | second AEON site | February 2023 to February 2024 |

Seen so far: the number of clicks in the first 45 s of 5,000 hours of AMAR370, 789 of them pass the entry rule. Nothing of the other two. AEON2 runs in the same months as the recorder already scored, at another place. If one whale is heard at both, the two are not fully independent.

## Rules

Programs, entry rule, pairs, weights and weeks are those of the first plan. [`sides.py`](sides.py) scores all three recorders together, each centred on its own mean.

1. **The side matters** if near minus far lies above 0 with its whole 95% interval. Weeks are drawn, with all their pairs of both kinds.
2. **The shared pace is found again** if the near pairs alone lie above 0 and at most 2.5% of the draws with whales of other days score as high.

- Fewer than ten weeks with far pairs: no verdict on rule 1.
- If rule 1 fails and the far pairs alone lie above 0, the pace is common to the whole neighbourhood, and the claim about sides is dropped for all recordings.
- If rule 1 fails and the far pairs do not lie above 0, the question stays open.
- A recorder whose array cannot be calibrated (fewer than half of the loud clicks fit) is left out and named.

**Reported without a vote:** finer angles, without the closest pairs (12 to 25 degrees, where one whale could be taken for two), only recordings with both kinds of pairs, number of whales and noise and loudness and clock taken out, both slower than 0.45 s, each recorder alone. Also the shared course at each recorder by [`aeon.py`](aeon.py). At the Northeast Channel in 2023 it was not confirmed, +0.01 (-0.14 to 0.24).

## What it cannot say

Two whales on one side may be a group, or feed in one place. A pass does not tell these apart and is no evidence that whales listen to each other. "Side" is an angle and not a distance.

## Before the score

Written on 2026-12-23 after the whales were formed and before any pace or pair was looked at. Only what the plan's gate needs was read.

| Recorder | Loud clicks that fit one array | Recordings with whales | With two or more |
| --- | ---: | ---: | ---: |
| AEON1 AMAR511, 2022 | 97% | 1,495 | 495 |
| AEON2-ECS AMAR705, 2023 | 91% | 189 | 36 |
| AEON1-NEC AMAR370, 2024-2025 | **0%, the fit fails** | | |

**AMAR370 is left out**, as the rule says. We do not repair its array now, although that may be possible. Its year stays unread and can serve a later test. The verdict comes from the other two, and nearly all of it from the Northeast Channel in 2022.

## Outcome

Scored once on 2026-12-23 at 08:23 UTC, 368 pairs of 2022 and 2023, 13 of them at the second site ([output](sides.txt)).

| Rule | Result | |
| --- | --- | --- |
| 1. Near minus far | +0.26 (**-0.01** to 0.55) | **not confirmed**. The far pairs alone do not lie above 0 either (+0.15, -0.12 to 0.41), so the question stays open |
| 2. The shared pace again | +0.41 (0.23 to 0.59), 0.05% of draws as high | **held** |

## The last recorder

Written on 2026-12-23 after that score, before any pace or drift of AMAR370 was read.

**The array.** The fit failed because all whales there were near the horizon. Their clicks fill a ring and not a ball, and the ellipsoid stays open at the top. [`flat.py`](flat.py) lays an ellipse through the ring, which is enough for bearings. On the three recorders already scored it finds nearly the same whales, and after one common turn their bearings agree within 0.3, 0.7 and 0.3 degrees (middle; 95% within 1.6, 2.9 and 1.5). At AMAR370 91% of the loud clicks now fit, 1,436 whales in 994 recordings, 334 with two or more. We decided on this repair after we saw that rule 1 had just missed, so AMAR370 is judged **alone** and is not added to the first score to push it over the line.

**Supply**, counted without a score: 97 near pairs in 16 weeks and 82 far pairs in 12 weeks. If the true difference is +0.26, the test passes in about half of all cases. This is the last unread year of the Northeast Channel that we know of, so there will be no third try.

**Rules**, for AMAR370 alone, the measures unchanged:

1. **The side matters** if near minus far lies above 0 with its whole 95% interval.
2. **The shared pace** if the near pairs alone lie above 0 and at most 2.5% of the draws with whales of other days score as high.
3. **The shared course** by rule 1 of [the first plan](plan.md). It gave +0.01 (-0.14 to 0.24) in 2023 and +0.16 (-0.01 to 0.36) in 2022, not confirmed twice.

All three years together are reported without a vote.
