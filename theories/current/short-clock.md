# T02 · Can the short matches tell us which tag heard a click first?

**For 40 of 45 labeled stretches, yes, under the original clock limits.**
On one Norwegian pair we used short stretches of clicks to constrain the clock difference between two tags.
We checked longer stretches against those clocks. In all 40 clear cases the first tag belonged to the whale that kept the rhythm.
Five orders remain uncertain. With twice the allowed clock error and drift, we can defend only 16.

@sliday with Codex · 22 December 2026 · exploratory · [Plan and amendments](../../experiments/reciprocal/plan.md) · [Replay](../../experiments/README.md#short-matches-and-clock-error)

## Two separate sources of information

In [#1338](click-maker.md), @Danikanik asked which whale made a series of clicks that both tags recorded.
One list kept the same pace past the shared stretch. The other broke rhythm.
The rhythm cue agreed with arrival order 45 times out of 45 under the best clock for those labels.
In [a second analysis](https://github.com/abarsegov/whales2human/blob/6c39fee63e892bba776b8ea2b920fa7096e38db5/experiments/maker-range.md), @abarsegov used depth and changes in distance on the same long stretches.
We knew those results. We asked whether separate clicks could settle the order without choosing clocks to fit the labels.

We reused [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the original tag teams.
The two records, sw19_241a and sw19_241b, cover one encounter on 29 August 2019.
We used the same date as [#507](../failed/shared-span.md) and [#1349](../failed/range-and-step.md). We cannot count other views as independent evidence.
We used the click and depth table alone. It supplies neither waveforms nor proof of complete coverage.

- We started with 168,025 and 91,942 distinct marks. We found 50 long matches of at least 12 clicks.
  The rhythm cue favored A on 27 and B on 18. We set aside five without a clear label.
- We found 57 short matches of five to eleven clicks. Two shared marks with long matches.
  We used the remaining 55 stretches, or 381 paired clicks, to constrain clocks.
  Moving one list by ±10, 20, 30 and 40 minutes gave zero to two short matches per shift. None reached seven clicks.
- We grouped long stretches into 31 blocks. For each block we excluded short matches from ten minutes before through ten minutes after it.
  We used short matches on both sides of that interval. This checks past records and cannot predict in real time.
  Short stretch 39 touched an outside click for long stretch 26. The buffer excluded it for that test. Removing it throughout changed no decisions.

## How depth helps

Assume one of the two wearers made the clicks and both tags recorded the direct sound.
At 1,500 m/s the absolute delay after clock correction gives a model of distance.
Two whales cannot be closer than their depth difference. A clock that puts the arrivals too close together violates that limit.
We allowed 30 m of error and a change of up to 10 m/s in distance.
We took these as test conditions. The recordings do not establish either bound.

We added 4,230 seconds to B and subtracted a correction for offset and drift.
We tested offsets within one second and drift within 50 parts per million (ppm).
We required the same arrival order beyond 20 ms on every clock that fit the short matches outside the block.
We compared this order with the rhythm label. We required 23 agreements, no disagreements and more resolutions than without the calibration.

| Test on the 45 labels | Agree | Disagree | Unresolved |
| --- | ---: | ---: | ---: |
| All 20,301 clocks on the initial grid | 0 | 0 | 45 |
| Speed constraint alone on the grid | 6 | 0 | 39 |
| Depth alone on the grid | 42 | 0 | 3 |
| Both on the grid, planned test | 42 | 0 | 3 |
| Both, individual short clicks on the grid | 42 | 0 | 3 |
| Both, 100 m and 20 m/s on the grid | 36 | 0 | 9 |
| Both, continuous clocks | 40 | 0 | 5 |
| Both, continuous clocks, any one short match unreliable | 37 | 0 | 8 |
| Both, continuous clocks, ±2 seconds and ±100 ppm | 16 | 0 | 29 |

We found 123 to 267 clocks per block on the planned grid. With all 55 short matches together, 123 clocks remained.
Across these clocks, we counted 43 to 45 agreements per clock without the margin.
The guaranteed orders in the table require agreement across clocks, separately for each test.
Depth alone selected exactly the same clocks as the combined test in all 31 blocks.

## Two clocks the grid missed

After the first score we covered the continuous range of clocks with overlapping bounds and checked individual alternatives.
We number stretches from one by median time. On the grid, 3, 5 and 12 were ambiguous.
Two additional clocks passed every constraint on all 55 short matches.

| Long stretch | Rhythm label | Offset | Drift | Corrected delay at 1,500 m/s | Result |
| --- | --- | ---: | ---: | ---: | --- |
| 41 | B | −0.3363 s | −26.70 ppm | −29.116 m | Inside the 30 m margin |
| 43 | A | −0.3672 s | −7.79 ppm | −0.332 m | Sign reversed inside the margin |

A positive delay means A first. The alternative clock for stretch 43 reverses the order by about 0.22 ms. We cannot distinguish either order at that scale.
The other 40 orders survive all intermediate clock values under the stated assumptions.

## How much depends on one match?

We removed each of 34 short blocks and refit without a buffer. The grid retained 38 to 42 agreements. Block 24 mattered most.
After we saw the decoys we also excluded every short match of five or six clicks. We retained 25 short matches and 41 buffered grid agreements.

For continuous clocks we then allowed any one short match to fail in each buffered fit.
Depth alone guaranteed ten orders. With the speed constraint we retained 37.
Stretches 29, 30 and 42 joined the five ambiguous ones. Dropping short stretch 36 admits a clock that reverses all three.
Different omissions and clocks can affect different orders. We did not observe eight errors on one clock.

Codex agents reconstructed the matches separately and compared the clock constraints with direct calculations on all ordered pairs.
A separate geometric calculation checked 1,693 continuous fits, including 1,662 individual deletions. This verifies arithmetic on one pair.
A third whale, reflections, missed clicks or clock changes beyond linear drift can defeat the interpretation.
The order at the tags cannot establish the source, hearing by a whale or a reply.

**Next test.** On a different pair, establish the clock difference from independent synchronization marks.
Check each rhythm label against direction and level on both tags before comparing arrival order. Keep uncertain direct paths separate.
