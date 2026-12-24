# T-1927 · Where the depth records of S06 break

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) · exploratory check of data · [Plan](plan.md), public before the first run · [Every fault](faults.csv) · [Program](faults.py) and its [output](output.txt) · [Second program](second.py)

**In 20 of the 27 depth records of [S06](../../SOURCES.md#s06-depth-and-posture) the first moment is false. Ten of the 179 "dives below 200 m" in the raw files are sensor faults.** They sit in seven tags. A program that looks for dives by a depth line should mend the pressure first.

A list of faults shows where to look. It does not show that a published result is wrong, and it says nothing about whales.

## The false dives

A dive here is a run deeper than 10 m that somewhere passes 200 m.

| Tag | Own time | Depth shown | On the whale | What it does |
| --- | --- | ---: | --- | --- |
| 114b, 103a, 115a, 133a, 134a | first 0.3 s | 315, 698, 801, 403, 392 m | yes | a false dive at the start |
| 133b | first 4 s | 299 m | no | the same |
| **078b** | 3,526 s | 239 m | **yes** | a false dive in the middle of the day |
| 133b | 20,461 s | 291 m | no | a false dive, and the last moment below 20 m comes 62 min late |
| 134a | 25,078 and 25,094 s | 2,141 and 2,145 m | no | two false dives more than three hours after the tag came off |

"On the whale" follows [our behavior labels](../behaviour-labels/deployments.csv).

**The start has one shape.** In 20 files the first sample is false, by 27 to 852 m and of either sign. In 19 of them the next samples fall fast, in most to about a fifth and a tenth of the first, and only these first three (0.3 s) are far off. Errors of a few metres can last up to a second, so the list gives 1.0 to 1.3 s for these faults.

**133b is the exception. Its start is false for 4.6 s**, reaches −4,024 m and shows a false dive to 299 m at 3.3 s. Leaving out the first 0.3 s does not remove that dive.

The first shape looks like a filter starting up and not like a sensor that broke. The authors could say. Seven files start clean: 061c, 078c, 085a, 090a, 091a, 097a and 100a.

There are 33 faults in all. The other 13 come later, and four of them are the later false dives above. The rest change no dive. Some of the small ones, such as 381 m against 376 m around it in 119b, may be real movement.

**Other sensors break in 10 of the 33.** Five pass the planned line, more than twice the median of the file in either sensor. In the three largest faults of 133b the accelerometer and the magnetometer show about four times their usual size. At the start of 115b and of 103a only the magnetometer passes, with 2.39 and 2.01 times. In five more, acceleration and pitch are missing for about 2 s: 078b at 3,524 s (21 samples), 115b at 7,038 and 7,092 s (22 each), 134a at 25,076 and 25,093 s (22 and 23). S06 has no other missing samples of either. A program that skips samples without acceleration therefore already avoids the later false dives of 078b and 134a. It does not avoid the false starts. Earlier versions of this page left the missing samples out, and then the starts of 115b and 103a.

## How to use it

```python
from faults import mend        # with experiments/pressure-faults on the path
p = mend(p, fs)                # depth in m and samples a second, as stored in the file
```

It draws a straight line over each fault, one second wider on both sides. All 169 dives of five minutes or more keep their start, end and depth within the planned 5 s and 5 m. If you do not want to change the data, leave out the seconds in [faults.csv](faults.csv).

Mending does not tell you when the tag was on a whale. Use [the labels](../behaviour-labels/deployments.csv) for that.

## Against the plan

| Planned check | Result |
| --- | --- |
| Find all 13 faults known before | **Failed: 11 of 13.** Missed are 133b at 16,298 s and 21,052 s, 2 to 3 m high. The rule asks for 5 m. The second one may be real movement |
| Every long dive survives mending | Held, 169 of 169 |
| Second program gives the same faults | Held, all 33 to a tenth of a second, and the same 179 dives |
| My guess: at most 5 tags with a fault that matters while on the whale | **Failed: 6.** Five of them are the first 0.3 s, where "on the whale" is only the default of our labels |

**Planted faults, changed after the plan.** The plan drew them with seed 1, and the program started that seed again in every file. So the 2,700 plants had only 102 different sizes and lengths. @siriusfreak and the maintainer found this in review. The second row draws anew for every file, with two seeds.

| Found | 10 m or more | 5 to 10 m, under 1 s | 1 to 2.5 s | 2.5 to 10 s |
| --- | ---: | ---: | ---: | ---: |
| As planned, 102 different | 2,241 of 2,241 | 270 of 270 | 96 of 108 | 6 of 81 |
| **Independent, 5,400 different** | **4,565 of 4,565** | **391 of 407** | **151 of 182** | **51 of 246** |

So a small step that lasts can still be in the files. After mending, 61 jumps of 1 to 4 m between neighbouring samples remain, all below the 5 m rule. The largest is in 091a at 6,432 s, a file that skips seconds.

No sample of the pressure is missing, and no depth is stuck at one value for 10 s or more.

## Does it change published results?

Not tested here. [#1871](https://github.com/DenisSergeevitch/whales2human/pull/1871) ran 21 studies again with the 133b fault removed. Eight had read it, no verdict changed and two tables did.

## Limits

- The rules were written after I had seen about a third of these faults, so the 11 of 13 is no independent test.
- One agent wrote both programs. In review @siriusfreak and the maintainer each found the same 33 faults and 179 and 169 dives with their own code.
- Not covered: slow drift of the zero, seconds that a record skips, and the [wrong axes](../../discoveries/compass-repair.md) of three tags.
- Only S06 was read. Other tag collections here were not checked.

## Repeat it

Python 3.15.2, numpy 2.5.5, scipy 1.18.1. `D/S06` holds the 27 `prh` files, with the checksums in [inputs.sha256](inputs.sha256). Each command takes a few seconds.

```sh
python3 -I experiments/pressure-faults/faults.py "$D/S06"     # expect output.txt, writes faults.csv
python3 -I experiments/pressure-faults/second.py "$D/S06"     # expect second-output.txt
```

Data belong to Jacobs and colleagues and are not included, [S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0. The list holds times and depths of faults only.
