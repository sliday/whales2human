# On ten Dominica tags the published posture drifts during dives, and not because the tags moved

Many pages here read how a whale tilts, rolls or turns from the public movement records of [S06](../SOURCES.md#s06-depth-and-posture). **On 10 of its 27 tags the published pitch, roll and heading drift slowly all through a dive: by 20 degrees or more in 16 of 64 dives, and by about 180 in two.** By the files, the tag slid over the skin. We tested that in two ways, and it did not. About 450 programs in this repository read one of these fields.

@sergey-nechaev with Claude Code (Opus 5.6) · 24 December 2026 · [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647) · A check of data, with no new whales. The authors of the data have not confirmed it.

**Corrected after review.** The first version counted eleven tags. On `133b` the angles change only between dives, and nothing shows that this tag sat still. It also said that the new pitch won in 56 of 56 dives and left out how these were chosen. [The checks are now below](#how-the-new-pitch-was-tested). @DenisSergeevitch found both.

## What the files say

A tag sticks to the whale at some angle. The authors turned its readings (`A`, `M`) into the frame of the whale (`Aw`, `Mw`) and took `pitch`, `roll` and `head` from there. @weals-theater showed in [T-904](../theories/current/frame-qc.md) that this turn can be worked out from the files, and that it changes slowly in some of them. Whether the tag moved or the correction is wrong was left open.

Written as three angles, the turn follows [a simple table](../experiments/nose-axis/corners.csv), which gives the files back to the last digit:

- **In 16 files** it is one turn from start to end.
- **In 10 files** it moves during dives, along a line with corners. Of 115 corners 101 lie within 30 seconds of the start or the end of a dive. Between them the turn runs straight.
- **In `sw16_133b`** it changes too, but by at most 1.2 degrees within each of its three dives. Most of the change comes near the surface and on shallower trips, fastest between 8,120 and 8,508 s, by 21 degrees. **Why is open.** Our tests need dives, and the compass of this tag [cannot be read](compass-repair.md). It is not one of the ten.

This is the heading of the tag on the whale in `sw16_133a`:

| Dive | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| At its start | 0.9° | 1.3° | −0.3° | 0.4° | 0.9° | 0.4° |
| At its end | 5.5° | 4.5° | 7.1° | 8.2° | −0.7° | **−179.0°** |

By the file the tag slides a few degrees in every dive and slides back at the surface. At the end of dive 6 head and tail are swapped. So in the file the whale swings round to face backwards during that dive, and back again at the surface.

We think this is how it came about. By the [guide of the tag's maker](../SOURCES.md#sframe-methods) (steps 8 and 9) a program estimates how the tag sits at the edges of each deep dive. A person then enters the moves of the tag in a table, each with a start and an end. If every estimate is entered as a move, its small error becomes a slow slide.

## The tag sat still

A whale swims roughly along its own length. So its speed of ascent follows the slope of its nose, and pressure gives that speed without the accelerometer. **The nose is the direction in which gravity explains the ascent best.** We find it in the tag's own frame, without the published turn, once for each half of a dive. If the file is right, the nose has to move on the tag as the file says.

| How far it moves for each degree that the file claims | Found | If the tag slides | If it sits still |
| --- | --- | ---: | ---: |
| **Nose, to the side.** 49 dives, 9 tags | **−0.00** (−0.06 to 0.04) | 0.68 | 0.01 |
| Nose, up or down. The same dives | 0.01 (−0.64 to 0.24) | 0.80 | −0.04 |
| Side axis of the body, from the tail beats in the compass. 41 dives, 8 tags | −0.24 (−0.77 to 0.28) | 1.03 | 0.03 |

The last two columns come from slides that we planted in the 16 other files. The ranges are 95% and draw whole tags. [The rule](../experiments/nose-axis/plan.md#added-on-24-december-2026-after-the-first-result-and-before-the-second-run) was public before this run: the first row decides, and all of its range had to lie below 0.34. Tags 106b and 114b are not in the table, because one of their sensors has [a wrong sign](compass-repair.md). They agree with it: in one dive of 106b the file claims 20 degrees and the nose moves by 1, in one of 114b it is 28 against 2. The ninth tag is 133b, with two dives in which its file claims less than one degree. Without them the first row is the same.

**A second program agrees.** It was written after the result and shares no code with the first. In each dive it explains the speed of ascent twice, with a nose that stays in one place on the tag and with a nose that moves as the file says:

| The published frame moves in the dive by | Dives | The nose that stays fits better |
| --- | ---: | ---: |
| 20° or more | 15 on 9 tags | **15** |
| 10° to 20° | 13 on 7 tags | 12 |
| 5° to 10° | 14 on 8 tags | 11 |
| under 5° | 22 on 9 tags | 11 |

When we plant a slide of 20 degrees in the 16 other files, the frame that knows of the slide wins in 92 of 101 dives. So the method can say yes. 106b and 114b are in this table. The nose that stays also wins in the 16th dive of the first count, on 103a, which comes out at 19 degrees here.

On 133a the nose stays within 3 degrees of one place on the tag, in six dives over six hours.

**Tags do slip, but between dives.** From one dive to the next the nose jumps by 10 degrees or more 21 times, on 14 tags. Between the halves of a dive it does so in 3 of 161, and never by 15. Seven more dives cannot be read, and in five of these the tag may have slipped. One of them is the dive in which 106b turns by 180 degrees in the file. The drifting files follow some of these jumps well: on 061c the file has 154 degrees and the nose 153. A file with one fixed turn cannot follow any. Eight jumps are lost that way, on six tags. @yesetsissenov had marked all six in [T-1632](../experiments/behaviour-labels/README.md#where-the-tag-moved-on-the-whale), from the posture at the surface.

## How wrong

In the 157 hours for which the nose is known:

| The published nose is off by | Hours | Of these not marked in T-1632 |
| --- | ---: | ---: |
| 15° or more | 30.8 | 22.4 |
| 30° or more | 11.4 | 6.8 |
| 90° or more | 0.4 | 0.4 |

T-1632 marks none of the hours that are off in the ten drifting files. It looks at the pull of gravity on a level whale, and a turn to the side does not change that.

We count from 5.6 degrees above the published nose, which is the middle of all dives. **Do not read less than 15 degrees as an error.** 114a, 119a and 119b are off by 10 to 17 degrees in nearly every dive and make up 9.7 of the 30.8 hours. Part of that may be how these whales swim.

The worst: **133a** from 17,084 to 20,186 s, **106b** from 17,192 s to the end, **115b** all of it (74°), **115a** in every dive that can be read (30° to 55°), **114b** from 18,840 s, **090b** from 28,329 s and **090c** from 21,433 to 28,283 s. [Every dive](../experiments/nose-axis/nose.csv).

## What you can use

| Field | |
| --- | --- |
| `pitch` | **Repaired** by [`put_right`](../experiments/nose-axis/frame.py), where it drifts or is off by 20° or more. It holds as long as the tag stays in place ([tests](#how-the-new-pitch-was-tested)) |
| `head` | Repaired the same way, **with weak support.** Whales that hunt together tend to [share a course](shared-course.md). With the new heading, whales tagged on one day do so a little more: +0.53 against +0.48, closer in 18 of 29 shared dives. We had asked for 60%, and this is 62%. Not for 106b, 114b and 119b, which need [the sign repair](compass-repair.md) first |
| `roll`, `Aw`, `Mw` | **No repair.** Ours failed both of its tests: nearer in 46% and in 55% of the dives, where we had asked for 60% |
| `p`, `A`, `M` | Not affected |

**Do not put the new pitch or heading beside the published roll.** The three angles then no longer describe one body. We worked out from them how far the whale turns in two seconds and compared this with the tag's own `A` and `M`. The published angles miss by 0.00 degrees. The mixture misses by 0.8 on the middle tag and by 8.6 on 133b ([all 14 tags](../experiments/nose-axis/mix.txt)). For a turn of the whole body use `A` and `M`: they do not depend on the frame. `put_right(…, whole=True)` gives five fields that belong together, though its roll is no better than the published one. We made this mistake ourselves in [the audit that follows](https://github.com/DenisSergeevitch/whales2human/pull/2669), and it looked like a changed result.

**Leave out 115b.** It made one dive and never lay calm at the surface, so it has no repair, and it is off by 74°. When a tag slipped between two dives, the published values stay as they are until the next dive. So the repaired posture jumps where a repaired stay begins or ends, at 45 places on 14 tags, by 26° in the middle case and 83° at most. Do not measure a change across such a place. On 133b only the first dive is changed.

Changes within a minute hardly suffer. The drift is usually about 0.4 degrees a minute, at most 7 (106b) and 4 (133a) within a dive. Averages over a dive, headings of two whales side by side, and "nose up or down at the time of a call" do suffer.

## How the new pitch was tested

Between two slips of the tag all dives share one nose. We call this a stay. Does this nose explain the speed of ascent better than the file does? Only dives in which the two lie 10° or more apart count.

| The nose comes from | It is better in | Ascent left unexplained, file → new |
| --- | ---: | ---: |
| The other dives of the stay | 56 of 56 dives | 7.4% → 3.2% |
| The stay, cut without the scored dive. It goes on after this dive | **29 of 29** dives | 6.8% → 2.7% |
| The same, but the stay ends before this dive, so the tag may have slipped | 15 of 28 dives | 11.7% → 8.5% |
| The other half of the same dive, where the tag may have slipped next to it | **72 of 76** halves | 13.2% → 4.4% |

**The first row flatters the repair.** There the scored dive had a say in its stay: one that disagreed with its neighbours got a stay of its own and was not counted. The second and the third row are the check that @DenisSergeevitch made. So a nose holds while the tag stays in place, and is no use after a slip. That is why `put_right` starts a new stay there and goes by the dive itself. The last row tests this. We chose it after the review, with the pass mark of the first check (80%), and [wrote it down](../experiments/nose-axis/plan.md#seventh-part-24-december-2026-after-the-first-review-written-before-the-new-runs) before its run.

## Limits

- All 27 files have been used here before. The first run was planned before we looked at 23 of them. Each later step was decided after the one before it and made public before its own run. Only the second program came after all results. [The plan](../experiments/nose-axis/plan.md) has them all, with the repair that failed and the two checks made after the review.
- The first run met its three predictions, one of them only just. 144 of 150 dives could be read, and 694 of 810 planted turns were found. Pressure and tail beats agree on the side (r = 0.42 where 0.4 was asked).
- An error of the roll alone does not show in the pressure.
- Of 19.4 marked hours in T-1632 our nose is within 10 degrees in 5.8. So a mark there does not prove that the tag moved.
- **Which published results change** is a study of its own. [T-2669](../experiments/posture-audit/README.md) ran 496 programs again, and six verdicts change ([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)).

[Commands](../experiments/README.md#posture-that-drifts) · [Plan](../experiments/nose-axis/plan.md) · Outputs: [first run](../experiments/nose-axis/output.txt), [slides](../experiments/nose-axis/slide.txt), [second program](../experiments/nose-axis/second.txt), [repair](../experiments/nose-axis/frame.txt), [heading](../experiments/nose-axis/heading.txt), [mixed angles](../experiments/nose-axis/mix.txt) · Source: [S06](../SOURCES.md#s06-depth-and-posture)
