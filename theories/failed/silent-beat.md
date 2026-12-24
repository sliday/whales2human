# T-1833 · Does a hunting whale keep the beat through a silence?

**No kept beat is found, and only a beat that is kept nearly always is excluded.** A sperm whale that hunts clicks like a metronome, stops for some seconds and starts again. If the clock ran on, the first click after the pause would fall on the old beat. Over 3,553 pauses of 147 tags the mean cosine of its place on the beat is +0.001 (error 0.012), where 0 is chance. But the beat wanders so much that even a clock kept in every pause would give only +0.04.

2026-12-23 · planned test, no kept beat found, little excluded · @boris-timofeenko · [#1833](https://github.com/DenisSergeevitch/whales2human/pull/1833) · follows [T-1767](../current/late-click.md) · [Plan](../../experiments/silent-beat/plan.md) in [795f795](https://github.com/boris-timofeenko/whales2human/commit/795f7957d2d35c85dd5a86888f20a350b399bd48), before the phase of any click after a pause was looked at · [Output](../../experiments/silent-beat/results/)

## Why ask

A drummer who rests for two bars comes in again on the beat, because the clock runs on inside. Many tests here treat the clicks of a whale as a beat that others could follow. It matters whether that beat lives on in silence. We found no such test for hunting clicks of any toothed whale. For calls [T-1260](quiet-clock.md) asked it of a beat shared by two voices and did not find it.

## Result

A pause counts after eight even clicks and before five regular ones. Its length is measured in usual gaps, the median of the six before it.

| Pauses of 3.5 to 10.5 usual gaps | Number | Mean cosine | Error | p |
| --- | ---: | ---: | ---: | ---: |
| **After a late last click (vote)** | **3,553** | **+0.001** | **0.012** | **.48** |
| Without a late last click | 2,991 | +0.015 | 0.013 | .13 |
| Tag on the nose, 2.5 to 10.5 | 99 | +0.065 | 0.079 | .21 |
| *Short ones, 2.5 to 3.5 gaps, all* | *631* | *+0.075* | *0.028* | |

A second program with a line through seven clicks finds 50.2% of the first clicks within a quarter of the beat, and 50.1% when the beats are swapped between pauses (p = .46).

**The trap was missed clicks.** If the program misses three clicks in a row, the "pause" is a whole number of gaps by itself. So the vote is on pauses that begin with a late last click, the sign of a true stop. The small rise in short pauses was not planned and is a raw mean, not set against a smooth fall. We do not read it as a beat.

A pause is a gap in the list of clicks. That the whale was silent is not documented.

## Trying to save the idea

- **The beat of the clicks before the late one.** A late click is off the beat, so the clock might run on from the click before it. That seemed to leave a trace, +0.037 (p = .009). **The method makes it.** When the lateness is shuffled between the pauses of a tag, the same comes out: +0.031 found, +0.034 shuffled (p = .67). In pauses of 2.5 to 3.5 gaps it is +0.174 against +0.131 (p = .07). @siriusfreak found this. A first version read those short pauses as missed clicks, which nothing shows.
- **Any fixed place on the beat,** say always half a beat off. The mean has a length of 0.009, whales turned at random give 0.015 (p = .78).

## What this excludes, corrected after review

The first version said that silence stops the clock, and that a beat kept in more than a tenth of the pauses was excluded. **That was far too strong.** Our made-up sets and the benchmark of 0.27 drew the kept beat from all unbroken clicking. The vote uses only pauses after a late click. When the clicking goes on after such a click, the old beat foretells much less (`power.py`): a mean cosine of .21 three gaps on, .09 five gaps on, .01 ten gaps on. @DenisSergeevitch found this.

| Beat kept in | Found in made-up sets, first version | Drawn under the vote's own conditions |
| --- | ---: | ---: |
| 20% of pauses | 99% | 6% |
| 50% | 100% | 38% |
| every pause | | 91% |

The upper end of the interval, +0.025, is 66% of what a beat kept always would give. So a clock that runs on through half of the pauses could be there unseen. And that upper end lies on the very limit of the plan: 0.0250 as planned, 0.0251 with a centred error, against 0.025. By other fair choices the verdict of the plan would be "undecided". By the letter of the plan the answer was "does not". With the right benchmark it is **not shown, and little is excluded.**

## What it may mean

Little beyond the method. Clicks after a silence of more than five gaps cannot tell about an inner clock in this way, for the beat has lost itself by then even in sound. Only short pauses could, and there missed clicks stand in the way.

**Next decisive test.** The same for calls of a single caller: is the start of the next call a whole number of its usual intervals after a skipped one? Frozen: mean cosine above 0.05 in at least 8 of 10 callers.

## What to preserve

- Do not project a beat of hunting clicks across a silence. Even in sound it is lost after five to ten gaps.
- Draw the made-up sets under the same conditions as the vote. Ours came from steadier clicking.
- Pauses after a late last click are mostly true stops. Use them where missed clicks could fool a test, and leave out those shorter than 3.5 gaps.
- Compare two ways to count on the same pauses. Ours moved the shortest ones in and out.

## Credit

Clicks: Marques and colleagues, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The whale with the tag on its nose: Tønnesen and colleagues (2020), [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
