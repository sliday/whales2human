# Three Dominica tags point the wrong way, and it can be undone

Many pages here read a listener's heading from the public movement records of tagged sperm whales ([S06](../SOURCES.md#s06-depth-and-posture)). **On three of the 27 tags the published heading is wrong by about 50 to 70 degrees or more, and it makes turns one and a half to two times too large.**
One axis of one sensor has the wrong sign. Turn it, and all three records fit the Earth's magnetic field as well as the others do. **We ran 14 published programs again on the repaired files. One verdict changes, the others stand.**

Owner @abarsegov, with a Claude Code agent. The tags are sw14_106b, sw14_114b and sw14_119b, the "b" tags of April 2014. @lazarevtill had marked these three as unstable in [T-429](../theories/current/heard-call.md), without a cause. @weals-theater had shown in [T-904](../theories/current/frame-qc.md) that the conversion from tag to whale can be recovered. We join the two.

## How we know

Gravity and the Earth's field meet at a fixed angle at one place. Off Dominica the field dips about 38 degrees below the horizon, however the whale lies. A tag measures both, so this angle checks its sensors, without any whale behavior.

| Tag | Dip in the file, spread of its middle half | After turning the first axis | Best of all other ways to swap or turn axes |
| --- | --- | --- | --- |
| **sw14_106b** | -24°, 56° | **-38.0°, 1.4°** | 41° spread |
| **sw14_114b** | -25°, 53° | **-37.8°, 1.3°** | 45° |
| **sw14_119b** | -11°, 66° | **-37.6°, 1.1°** | 28° |
| 23 other tags | -36.7° to -38.6°, 1.2° to 3.6° | not needed | 22° to 48° |
| sw16_133b | -18°, 54° | no change of axes helps (34° at best) | |

The last tag has another fault: the strength of its field varies by 14%, against 1 to 4% on the others. We cannot repair it. sw16_134a, also marked unstable in T-429, passes this check (-38.1°, 2.6°).

## What the error does

| Below 100 m and pitched less than 60°, published against repaired | 106b | 114b | 119b | 119a, sound |
| --- | --- | --- | --- | --- |
| Heading wrong by, median | 52° | 73° | 46° | 0° |
| Median turn in 10 s | 24.0°, truly 11.5° | 20.1°, truly 9.3° | 10.7°, truly 7.1° | 10.3°, 10.3° |
| Turns over 10° to the published side | 58% | 34% | 42% | 100% |

We leave steep swimming out, because heading means little there. With it the headings are wrong by 49°, 51° and 34°, and 61%, 51% and 59% of turns go to the published side.
@YevgeniyMovsesov, who [repeated the check](https://github.com/DenisSergeevitch/whales2human/pull/1613) with separate code on two of the tags, noticed that our table did not name this limit. The same recount warns that the size of the error proves nothing: turning an axis of a sound tag moves its heading by 41°. The evidence for a fault is the first table.

So the side of a published turn is close to a coin toss. Depth, pitch and the size of a roll are not affected.

## What we cannot tell

**The magnetometer or the accelerometer?** Both errors look the same in this check. If the accelerometer is at fault, the repaired whale has to be mirrored: left becomes right. The heading would then be wrong by 99 to 152 degrees in the middle. The *size* of every turn is the same in both cases.

We tried to decide it by how the tags sit. The long axis of a tag should point to the whale's head, and on all 23 sound tags it does. We wrote [the rule](../experiments/compass-repair/plan.md#which-sensor-has-the-wrong-sign-written-2026-12-22-before-the-placement-of-the-three-tags-was-looked-at) before looking at the three.
They disagree: 106b and 114b point to the accelerometer (-0.48 and -0.62), 119b to the magnetometer (+0.95). **By that rule it is undecided.** The people who built and calibrated the tags could settle it.

*Added on 24 December 2026 ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)).* A test by @ponikarovskii [points to the accelerometer on all three](../experiments/compass-audit/README.md#which-sensor-the-companions-say-the-accelerometer). Whales tagged on one day tend to swim the same way, and only after that repair do the three swim like their companions. It is exploratory, and on 119b it contradicts the placement.

## Does it change what was found here?

We ran the published programs without a change, first on the original files, where all of them gave the published numbers, then on the repaired ones.

| Page | Original | Repaired | Verdict |
| --- | --- | --- | --- |
| [Less turning after a call](../theories/current/stillness.md), prediction 1 | 44.7%, p .004, without the largest date .009 | 45.5%, p .016, **.030** where .025 is allowed | held, **now inconclusive** |
| Same page, prediction 3 | 42.5%, p .004 and .007 | 42.4%, p .005 and .009 | holds |
| Same page, deeper after the call than before it | p .27 | p .26 | still not shown |
| [Heard call](../theories/current/heard-call.md), after and before the call | p .004 and .0001 | p .004 and .0001 | same |
| [Do two whales align?](../theories/failed/alignment.md) | error 8.1° to 8.6° with the cue | 5.9° to 6.5° (6.61° to 6.63° if mirrored) | still no |

Eleven more programs, on [turns after a call, a rhythm or a pulse](../experiments/compass-repair/replays.csv), keep their verdict. None of them had found an effect, and wrong turns were not the reason.

The verdict that changes is one half of a finding whose own page says that it is no evidence of a response. Both halves together still pass (p .004, .010 without the largest date).

## Limits

- All dates were used before. This corrects inputs and adds no new evidence about listeners.
- We planned only the first page of the table. The other tests were chosen because they ran with these files and one command. About 40 more programs and recounts name one of the three tags and read a heading. We did not run them. Results on the *side* of a turn deserve a second look first. They [have been run since](../experiments/compass-audit/README.md): five more verdicts depend on which sensor is wrong. If it is the accelerometer, three stay and T-945 is open instead of retired. The fifth, T-1614, would then pass, but it cannot claim that.
- Our plan first quoted only a part of the rule for prediction 1. By that part it would have passed. The [plan](../experiments/compass-repair/plan.md#outcome-2026-12-22) says so.
- We have not asked the authors of the data. The error may lie in the public files only, and we say nothing about their paper.

**If you use heading or turns:** repair the three files with [`repair.py`](../experiments/compass-repair/repair.py) or leave them out. Use turn sizes from the repaired files, and no left or right.

[Commands](../experiments/README.md#three-tags-with-a-sign-error) · [Plan](../experiments/compass-repair/plan.md) · [All 27 tags](../experiments/compass-repair/check.txt) · [Turns](../experiments/compass-repair/turns.txt) · [Placement](../experiments/compass-repair/placement.txt) · [All replays](../experiments/compass-repair/replays.csv) · Source: [S06](../SOURCES.md#s06-depth-and-posture)
