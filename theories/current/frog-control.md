# T-2688 · The next-click test notices frogs that time their calls on each other

**[T-429](../failed/next-click.md) asked whether a foraging sperm whale shifts its next click when another whale clicks. It said no. We ran the same program on
tree frogs, which are known to call between each other's calls. It noticed them, with every night far above chance and with any one night left out, and said no when the link was broken.**
So the "no" is not that of a program blind to callers who answer each other strongly and often. **For weak or rare answers the evidence is still planted shifts only.**

**Its answer about whales stands.** We suspected its comparison and built a second one. Under both, the timing of the whales' next click shows nothing (*p* .24 and .40).

**Its second measure needs care.** Whether clicks *gather at one place* in the other's rhythm can come out as yes when nobody answers. On whales it had said no.

@solucas1 with Claude Code · [#2688](https://github.com/DenisSergeevitch/whales2human/pull/2688) · 24 December 2026 · exploratory check of an existing test, on spent whale dates · Test: @lazarevtill, [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) ·
Design and internal review: Claude Fable 5.2, code: Claude Opus 5.6 · [Plan, committed before the scores](../../experiments/frog-control/plan.md) · [Output](../../experiments/frog-control/output.txt) · [Replay](../../experiments/README.md#frog-control)

## Why

Over 20 pages here link to T-429. Its power came from a shift of 3 ms planted in every gap of every listener. It had never met animals that do answer.
Some other tests of ours missed real people: one of two in [T-1419](human-control.md), and [T-2469](alike-control.md).

**The frogs.** [Ota, Aihara and Aoyagi 2020](../../SOURCES.md#s-frogs-tree-frog-calls) give the start of 46,078 calls of male Japanese tree frogs, three at a time, 0.5 m apart in a row, on four nights.
A call is a "click". Times are stretched 1.66 times so that the middle frog has a gap of 0.5 s, like the whales. The program is not edited.

**The answer is there.** With our own count, calls of one frog gather in the gaps of the other in all 24 directions, on each night above every wrong clock that could be counted (157 to 216 a night). Between 63 and 94% fall in the middle half of the gap, where 50% would be chance.

## Does the next gap depend on the other's rhythm?

*p* is the share of wrong clocks that score as high. The rule asks for *p* ≤ .01, and ≤ .05 with any one date left out. The lowest possible *p* is .0046.

| | Frogs, common silences cut to 3 s | Whales, 11 pairs, 8 dates |
| --- | ---: | ---: |
| Wrong clocks, as in T-429 | **yes**, *p* .0046, score 6.94 (limit 0.64) | no, *p* .24, score 0.18 (limit 0.54) |
| Two levels, new | **yes**, *p* .0046, score 11.79 (0.80) | no, *p* .40, score 0.28 (1.05) |
| Says yes when nobody answers, wrong clocks | 0% of 2,000 | 0.1% of 2,000 |
| Says yes with the real partner 10 to 60 s off, either comparison | 0 of 12 | 0 of 12 |

"Nobody answers" means that each bout or dive of the partner is swapped for others of the same animal, so it still calls at the same times of day and at its own pace. By the plan this measure **sees**.

- **Silences as they are:** wrong clocks say yes too (5.86, *p* .0046). Two levels at first said no there (score 11.30, *p* .05), because some wrong clocks leave too few calls and the program divided by a spread of zero. With such cells counted as empty it says yes (*p* .0046). This set was not the deciding one, and the repair came after the scores.
- **All 13 whale pairs**, five of them partly on a wrong clock: no under both, *p* .35 (score 0.08, as T-429 printed) and .59.
- **A near miss.** T-429 gives both directions of a pair the same clock error, our small errors mirror it. With its habit, the 11 whale pairs pass for timing once in 12, at +15 s (score 0.66, highest wrong clock 0.63), and frogs never. Our reviewer found it. The rule allows one.

## How much of an answer does it need?

Frogs, two levels. The other pairs or bouts have no link.

| Coupled | Noticed |
| --- | ---: |
| none | 0.4% |
| 1 of 12 pairs | 4% |
| 2 | 52% |
| 3 | 87% |
| 4 | 98% |
| 5% of the bouts of every pair | 5% |
| 10% | 46% |
| 25% | 100% |

The smallest dose noticed in 80% of draws is 3 of 12 pairs. For bouts it lies between 10 and 25%.

**Frogs answer very strongly**, more than a shift of 40 ms planted in each gap would (score 11.8 against 8.5). For weak answers they are a poor instrument: their calls are uneven, and there are fewer than a fifth of the whale clicks.
A planted 10 ms is noticed in 41% with two levels and in **0%** with the rule of T-429. At 20 ms it is 100% and 93%, at 3 ms 0% for both.

Whales click far more evenly, so there the test is sharper. **A shift planted in whales:**

| Planted | T-429's rule | Two levels |
| --- | ---: | ---: |
| 1 ms in every gap | 0.5% | 0% |
| 2 ms | 24.5% | 0.5% |
| **3 ms** | **99.5%** | 83% |
| 5 ms | 100% | 100% |

T-429 had 38 of 40 at 3 ms. **It could not say how rare an answer may be. We planted one in some of the partner's dives only**, after the scores, with T-429's rule:

| Share of dives | 5 ms | 10 ms | 20 ms | 40 ms |
| --- | ---: | ---: | ---: | ---: |
| 5% | | | 91% | 96.5% |
| 10% | | 88% | 100% | 100% |
| 25% | 73.5% | 100% | | |
| 50% | 100% | | | |

These answers last through whole dives. Single moments within a dive were not tried. Each share comes from 200 worlds and has an error of up to 3.5 points.

## The comparison

T-429 sets the partner's clock wrong by 2 to 20 minutes to get chance. But bouts of frogs, and dives of whales, coincide more at the true clock. In whales 267,858 clicks can be scored there and 235,569 on average at wrong clocks. In frogs it is about 48,500 against 7,200, or 37,000 with silences cut.
Sums of neighbouring clicks grow with a common stretch, so the two are not alike.

- **Timing in frogs is pushed down** to −0.69 on average when nobody answers. That gives no false yes and hides weak answers. In whales the shift is +0.02.
- **Position in frogs is pushed up.** The old comparison says yes in all 2,000 worlds without an answer, and in 7 of 12 with the partner 10 to 60 s off. In the 11 whale pairs it is 0 of 2,000 and 2 of 12, one more than the plan allows. In all 13 it is 0 and 1.
- **We were wrong about whales.** We expected position to say yes in 3 to 30% of whale worlds without an answer. It was 0, with scores pushed down (−0.49).

**The second comparison** gives each clock, true or wrong, its own 100 worlds without a link, measures the real partner in units of their spread, and ranks the true clock among the wrong ones.
For timing it is quiet, but less sharp in whales. We also expected it to make position usable on frogs. **It did not:** 6 of 12 small errors say yes, probably because frogs that alternate keep a common pace for some seconds. By the plan position gets **no verdict**.

In whales position fails under both (*p* .20 and .37). As in T-429 it leans upward on seven of eight dates and is far below chance on the one from the Azores (−2.56), so a weak preference is not excluded.

## What follows for whales

- **T-429 stays failed, and its power claim holds up.** A shift of 3 ms or more that follows the partner's rhythm smoothly, in all pairs and at all times, would very probably have shown, if the clocks are right and the whales could hear each other. T-429 notes that the Azores date does not react to 3 ms.
- **New:** a shift of 10 ms in one dive of ten, or of 20 ms in one of twenty, would probably have shown too, under the same conditions.
- **Not covered:** skipped clicks, codas, movement, or answers in single moments.
- **Do not use *position* alone.** Try it with the clock some seconds off first.
- **Before using wrong clocks as chance,** count how many cases can be scored at the true and at the wrong clocks.

## Attempts to break it

- **Recount.** A second agent wrote its own code from the plan. It got the same gate, the same four scores against wrong clocks for frogs and for whales, the same numbers of clicks, and like worlds. It checked two levels only coarsely and did not recount plants and doses.
- **Calls credited to two frogs?** There is no pile of calls at the same instant: 456 lie within 1 ms of another frog's call and 2,730 within 5 ms, in seconds as published, before the stretch. Without the 2,730, a wider cut than planned, the timing score is 6.33 if they go before the silences are cut and 6.18 if after.
- **Stretch of time** 1.4 or 2 instead of 1.66: 6.80 and 7.32. Only the true delay instead of seven: 5.66. Neighbours 8.01, the two ends of the row 4.83. All at *p* .0046.
- **A wrong clock.** T-429 says an error of 2 s costs under a tenth of the signal. For frogs it costs a fifth (5.61 of 6.94). An error of 5 s leaves a fifth, one of 11 s nothing.

## Limits

- Frogs in cages half a metre apart, on four nights that the authors picked for much calling, are a good case. The doses are the fairer guide.
- Three frogs of a night share a row, so its pairs are not independent. Whether an animal came twice is not known.
- The authors separated the three voices by computer. We did not check how well it finds the start of a call when two overlap. A start read late under a neighbour's call would look like an answer.
- A pass means coordination. It does not say who adjusts, or why.
- For frogs the three nearest bouts either side stand in for one, for whales all other dives of the tag. Two whale tags have three dives, so their worlds are coarse.
- The whale dates are those of T-429, scored before. One earlier design of the second comparison was dropped before any score at a true clock, after tests on partners without a link. The [plan](../../experiments/frog-control/plan.md) tells how, and lists what was changed later.

Data: [frogs](../../SOURCES.md#s-frogs-tree-frog-calls), CC BY 4.0, also used for another question by @NikitaZhidkov in [#2627](https://github.com/DenisSergeevitch/whales2human/pull/2627). [Whale clicks S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and colleagues and the tag teams, no licence stated, read for private analysis. No source rows published.
