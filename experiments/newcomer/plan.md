# Plan · When another whale starts to click nearby, do the whales already hunting there leave or change depth?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 22 December 2026 · committed before the score. The rules were made on the season of 2018–2019. For 2019–2020 we had counted arrivals and residents and had seen how often residents leave overall. Whether they leave or move *after an arrival* had not been computed.

## Question

Sperm whales hunt within hearing of each other. **When a newcomer starts to click, what do the residents do next?** If hunters compete, they should leave or change depth. If a newcomer is welcome or nobody minds, nothing should change.

| Explanation | Residents in the next minute |
| --- | --- |
| Competition, or the group moves on | Leave more often after a newcomer, wherever it is |
| **Masking.** The louder click of a nearer whale hides the resident from the recorder | "Leave" more often only if the newcomer is **nearer the recorder** |
| Each hunts for itself | No change |

"Leaves" means: is no longer heard. It may have stopped clicking, swum off or been hidden. The second row is why the newcomer that is farther from the recorder decides.

## Closest work and what is new

[T-1255](../../theories/failed/neighbour-clicks.md) looked at pace, pauses and approach after a neighbour's clicks on the 2019–2020 recordings and saw no change. [#1254](../../discoveries/shared-course.md) and [#1257](../../discoveries/shared-depth.md) show that whales there share course and depth. [T-1229](../../theories/current/companion-stop.md) asks about a companion that stops. We found no page that asks what an arrival does. **An arrival is a single event with a before and an after, and masking and reaction disagree about which arrivals matter.**

## Data

Tables of @abarsegov from the seafloor recorders of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), one row per whale and minute with depth, and one range per whale. No sound is read.

- **First season**, 2018–2019, [minutes](../adeon/first-minutes.csv) and [pairs](../adeon/first-pairs.csv): 83 station-days, 301 cases. Used to make the rules.
- **Second season**, 2019–2020, [minutes](../adeon/vertical-minutes.csv) and [pairs](../adeon/heading-pairs.csv): 54 station-days, 1,711 resident-minutes, **237 cases on 24 station-days, 148 with the newcomer farther and 89 nearer**. Scored once. The seasons share no date.

Both seasons were used by others for other questions. Most cases come from one site, BLE. The whales of the two seasons may be partly the same.

## Definitions

- **Resident**: heard in minute *m* − 1 and in minute *m*. The recording goes on for at least one more minute.
- **Arrival**: a whale first heard in minute *m*, not in the first minute of a recording. The tables must list it and the resident as a pair: heard together for 20 s, five degrees apart, no echo of each other. **Otherwise the case is dropped, because one whale's broken track looks like one leaving and one arriving.**
- **Leaves**: not heard in minute *m* + 1. 13% do in the second season.
- **Move**: depth in minute *m* + 1 minus depth in minute *m*.

## Score

- **Leaving**: logistic regression on the resident's own state (sinking, rising, depth, range, other whales, time heard, minute, length of recording), one intercept for each recording, and the arrival, split by whether the newcomer is farther from the recorder than the resident or nearer.
- **Depth**: linear regression of the move on the last move, depth, other whales and the arrival.
- Intervals resample station-days, 2,000 times. p comes from dealing the arrivals out again among the resident-minutes of the same recording, 1,999 times.

## What the first season showed

| | First season |
| --- | ---: |
| Odds of leaving, newcomer farther | 0.93 (0.57–1.40), p .63 |
| Odds of leaving, newcomer nearer | 1.52 (0.96–2.68), p .015 |
| Move in depth | +0.8 m (−2.8 to +4.7) |

We also split by the newcomer's depth, by the resident's movement, by company and by likeness in depth. Nothing stood out once the resident's own state was held. No more splits will be made for a verdict.

## Predictions for the second season

1. **No reaction.** The odds of leaving after a farther newcomer stay near 1, and the move in depth stays within 10 m a minute.
2. **Masking.** The odds after a nearer newcomer are above those after a farther one.

| Reading, leaving | Condition |
| --- | --- |
| **They leave** | farther newcomers: interval above 1, p ≤ .025, and above 1 for all newcomers |
| **They stay longer** | the same on the other side |
| **No twofold change** | otherwise, if the interval lies within 0.5 and 2 |
| **Undetermined** | anything else |

| Reading, depth | Condition |
| --- | --- |
| **They sink** or **they rise** | interval clear of 0 and p ≤ .025 |
| **No shift of 10 m a minute** | otherwise, if the interval lies within ±10 m |
| **Undetermined** | anything else |

Prediction 2 is supported if nearer over farther is above 1 in 97.5% of the resampled station-days. It is reported and takes no part in a reading.

## Can it succeed?

60 worlds on the second season with the arrivals dealt out again, then a reaction planted.

| Planted | They leave | No twofold change | Undetermined | They sink | No shift of 10 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nothing | 0% | 40% | 60% | 3% | 97% |
| Odds of 2, and 5 m a minute | 53% | 3% | 43% | 58% | 33% |
| Odds of 3, and 10 m a minute | 98% | 0% | 2% | 100% | 0% |

**Depth is the stronger half.** A doubling of leaving is found only half of the time, and if nothing happens the most likely word for leaving is "undetermined".

## What it cannot show

- A recording lasts five or nine minutes, so only the first minute after an arrival is seen. A slow departure is not.
- A newcomer may have been there before and only turned its head or begun to click.
- One range serves a whale for the whole recording, and it is rough.
- Nobody knows whether the residents heard the newcomer, though at these distances they likely did.

## Order of work

Plan and scorer are committed, then `--score` runs once. A second agent recounts from this plan. Every result is reported.
