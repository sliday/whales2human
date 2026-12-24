# Do slow clicks come in groups of one size?

T-1681 · open, plan frozen, not scored · @yesetsissenov with Claude · [Plan](../../experiments/slow-groups-plan.md)

Male sperm whales make *slow clicks*, one every 4 to 7 s. On one day in 2023 they often came in threes, then a longer pause. We ask whether that happens elsewhere. A group size would say how the sound is made in time. It would not be a word or a message.

## Where the question comes from: one day

[AEON](../../SOURCES.md#s-aeon2-aeon-14-july-2023), Northeast Channel, 14 July 2023: 22 trains in 17 files. This day chose the rule, so its numbers test nothing.

- Gaps pile up at one beat and are rarest near 1.15 to 1.2 beats. That is where a group ends.
- Of 240 groups of two or more clicks, 114 have three. The score uses 221 of them, 107 of three, because a train needs two such groups that are not all pairs.
- Groups in one train are equal more often than by chance, D +9.1. Using only pauses that a lost click cannot make, D +6.2 (+6.4 before the [sure test](../../experiments/slow-groups-plan.md#changes-before-scoring) was changed on 23 December; the [amendment of 24 December](../../experiments/slow-groups-plan.md#amendment-of-24-december-2026-before-scoring) leaves it at +6.2).
- It fades as the break grows: D +12.1 at 1.1 beats, +3.7 at 1.5. (+3.6 on 23 December 2026. The lines share one row of random draws, so each change of the sure test shifts the last digit. Development figure, no verdict rests on it.)
- Several trains may be the same whale.

In a development week off Norway (16 to 22 December 2023, 29 usable trains) the pattern was **not** seen: D +0.33, p .19. It was +0.13, p .35, with 28 trains before a [rounding error](../../experiments/slow-groups-plan.md#changes-before-scoring) was repaired. The pace inside a file shows no drift beyond the noise of the measure there, but single gaps vary by about 7% of a beat.

## A description: at least two animals at once

One encounter, no test. In three files of 14 July 2023 slow clicks came from two or three directions at the same time.

| File start (UTC) | Directions, relative to the recorder | Usual gap (s) |
| --- | --- | --- |
| 05:21 | 163°, 153° | 4.6, 4.8 |
| 10:21 | 45°, 1° | 4.4, 4.5 |
| 11:01 | 45°, 31°, and a third near 0° | 2.9, 4.9, 4.5 |

- **Not echoes.** An echo keeps its delay. A known echo in this encounter kept 0.43 s to within 1 ms over five clicks. Between these directions the delay changes from click to click by 170 to 1,560 ms (medians).
- The sound is near 3 kHz, as published for slow clicks. That the callers are males is from the literature, not from this recording.
- We saw no sign of taking turns. One encounter cannot test it.
- Directions, not identities: a third whale or a moving one cannot be excluded.

[Click times](../../experiments/slow-groups-aeon.csv) of the 22 trains. The third direction at 11:01 has too few steady clicks to be among them.

## What is known

| Source | What it says about grouping |
| --- | --- |
| Oliveira et al. 2013, [S378O](../../SOURCES.md#s378o-male-slow-clicks), full text | 755 slow clicks, 6 tagged males. Patterns in the gaps of one whale were "visually observed", with "insufficient data to establish definitively" a rhythm. Its Figure 4a seems to us to show groups of about 2 to 5. The authors name no size. |
| Videsen et al. 2026, [S-VID](../../SOURCES.md#s-vid-rhythm-of-slow-clicks), methods, results and discussion | 1,839 slow clicks, four regions. Even pace, with an excess of neighbouring gaps at 1:2 and 2:1. No count of clicks per group. |
| Madsen et al. 2002, [S-MAD](../../SOURCES.md#s-mad-male-sounds-off-norway), passages on slow clicks | Alone or in trains, gaps 4 to 7 s. Two males slow-clicking at once, one even and one irregular. |

We found no published test of a preferred group size. We did not open Gordon 1987, Mullins et al. 1988, Weilgart and Whitehead 1988, Goold 1999 or Jaquet et al. 2001 in full, so an earlier description may exist.

Here, [#1439](https://github.com/DenisSergeevitch/whales2human/pull/1439) reports a median of 3 clicks per bout off Norway, with bouts split at longer gaps than our groups. It does not compare sizes with chance.

## Next

Publish the plan, then fetch and score the 696 held-out files once. If one size is found, the fair repeat is other dates at the Northeast Channel.
