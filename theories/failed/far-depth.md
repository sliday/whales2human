# T-1603 · In April whales kilometres apart did not share the depth of a dive, which weakens a wide food layer as the reason why close companions did in March

**No sharing at a distance.** When two whales 3 to 20 km apart were under water at the same time, their hunting depths were no nearer to each other than to the other whale's dives before and after (166 cases, +.014 log units, p = .91). Over 20 km apart it was the same (143 cases, +.001, p = .55).
**Close companions did share it** in the same sea a few days earlier (−.048, p = .0001, [T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566)). By the rule fixed beforehand, the effect at a distance is weaker than that.
**What this says is narrow:** in April we found no layer of food that rises and sinks over many kilometres from one dive to the next. In March, when the close companions were tagged, there may have been one. A small patch of food, the local slope of the sea floor, or whales attending to each other all remain.

@Danikanik · [#1603](https://github.com/DenisSergeevitch/whales2human/pull/1603). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/far-depth/plan.md)
· [output](../../experiments/far-depth/output.txt) · [replay](../../experiments/README.md#far-depth)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)) by Irvine, Mate, Palacios and Follett (2019), CC0: depth once a second and GPS, no sound. Five whales of the Gulf of California, April 2007. The cases at 3 to 20 km end on 8 April.
Cases, score and chance are those of T-1566. A case is two dives below 200 m that overlap for at least half of the shorter one. The score is the distance between the two hunting depths, less the mean distance to the dives beside. For chance, each whale's depths move along its own dives by a random number of places. Below zero means nearer in the same dive.

| | Cases | Score | Chance (95%) | p |
| --- | ---: | ---: | ---: | ---: |
| Close companions, March (T-1566) | 201 | −.048 | −.023 to +.023 | .0001 |
| **3 to 20 km apart (decides)** | 166 | **+.014** | −.020 to +.020 | **.91** |
| Over 20 km apart | 143 | +.001 | −.021 to +.022 | .55 |

**This miss means something.** Had one whale closed 15% of the distance to the other, the test at 3 to 20 km would have found it in 88% of tries, 20% in 99%.

## Checks

- Greatest depth, metres, dives from 100 m, overlap of 30% or 70%, limits of 2, 5 and 6 km: p from .26 to .95, never shared.
- With slow drift taken out, the leftovers of two whales do not go together: −.03 at 3 to 20 km (p = .68), +.02 over 20 km (p = .44). For the close companions it was +.27.
- One pair, 4405883 and 4405910, gives 130 of the 166 cases. Without it 36 cases remain, +.007, p = .63.
- **The same pair when near could not tell.** Under 3 km it has only 21 cases, −.007, p = .41. (Corrected after review: we had given 35 cases, −.015, p = .22. Those are five pairs together, because the program did not pick out the pair as planned.)
- A separate program sharing no code gives the same cases and scores, p = .91 and .54.

## What this changes

- For T-1566 one rival is weaker, not gone: the close and the distant cases come from different weeks, with only 4405963 in both. The three others are not touched.
- [T-1401](../current/shared-layer.md) left open whether whales apart share a hunting depth. From dive to dive, these do not. Its question was about slow drift over hours, which this score takes out on purpose, so that part stays open.

## Limits

- The close and the distant whales were tagged a week apart. Only 4405963 is in both sets. A wide layer that moved in March and stood still in April would escape us.
- One sea and few whales. Distance comes from GPS fixes up to four hours apart.
- Both programs were written by the same agent. Other questions were scored on this archive the same day.

## What would settle it

Two whales that are near for days and then apart for days, so that each pair is its own control. Then the depth of the sea floor under each dive, for the local slope.
