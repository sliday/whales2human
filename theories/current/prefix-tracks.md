# Which clicks could have arrived before the second train began?

[T02 · Shared rhythm](shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · one reused Hawaiian encounter

**Neither start can be a reaction to the other train's completed two-gap opening if these are two direct paths.** Even allowing a missed first click, a moving recorder and 15 m between hearing and sound production, the necessary clicks arrived in the wrong order by a wide margin. An earlier cue is harder. Two geometries reproduce the same six-channel timings. In one there is time for the first click to reach the second source before it starts. In the other it arrives too late. The same ambiguity affects the next decision, whether the second source could use the first gap by its own third click.

The recordings do **not** establish two animals. A fixed flat surface echo from one emitter fails a separate timing check at ±5 ms per pick, if the array ends were within 2.24 m of the same depth and each mark followed the same path type to both end phones. A steep reflector and missing copies can still reproduce all ten sets of times. The planned test for recurrence failed.

## How we found the pair

[Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8) describe coda timing in exchanges. [W03](../../discoveries/paired-starts.md) asks what information was available when two roles began. [#1352](https://github.com/DenisSergeevitch/whales2human/pull/1352) tested close starts on tags in Dominica. Off Hawaii, #1437 tests joining rates, #1702 compares candidate responders and #1722 tests first-gap resemblance before a modeled response deadline. The Hawaiian comparisons draw on the same survey. #1738 asks whether a tag wearer's opening could precede another caller's last gap. It addresses a different decision. Here a pair need not resemble one another. We look for starts that **cannot** wait for two gaps and then use other channels to challenge the timing interpretation.

1. [Screen](../../experiments/prefix-tracks-plan.md) the amended #1539 catalogue of @yesetsissenov from NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array). Of 2,802 candidates, 759 passed the primary screen. Four overlapping pairs had delays too far apart for one smooth path under the chosen bounds. They occupy just **one minute** on July 19, 2017, field encounter 1706-58. Three rows must be deleted to erase all four pairs, yet one bad minute suffices. We required three disjoint pairs on each of three encounters. Even the most favorable grid setting reaches only two encounters.
2. [Check the seven rows](../../experiments/prefix-phones-plan.md) on phones 1, 2 and 6. The original timing and delay detector used 3, 4 and 5. Only the pair **420 and 421** passes for both three-click openings with every mark failing under the competing delay. With the planned phone 2 search centered on zero delay the same pair survives at half and twice the search width. [Centering on the predicted delay](../../experiments/prefix-checks.md#phone-2-search-center) preserves both openings at the primary width but removes uniqueness for the second click of 421 at twice the width. All four and six marks respectively pass. Row 421 carries a loose timing flag. Excluding flagged rows removes this pair. Displacing both front channels together six ways yields zero complete openings. All seven are recovered with planted half-scale templates. This checks for coherent sound along the two paths. A reflection can pass.
3. [Search for copies](../../experiments/prefix-partners-plan.md). The first two marks of A (420) have possible delayed copies on B (421) roughly 105 ms later on phone 6. This account predicts six more arrivals if all copies are loud and distinct. Only two of six windows pass. In a later check the two peaks together violate the allowed timing change at ±.25 ms per pick. At ±1 ms that test cannot exclude them. Lowering the amplitude threshold admits another peak that also removes this particular violation. At ±.25 ms all three proposed peaks separately fail an additional check assuming accelerations at most 10 m/s². [Other explanations and all controls](../../experiments/prefix-checks.md).

## What the recording can rule out

A reply cannot beat its cue to the same phone by more than **10.417 ms** under the following assumptions. Sound follows direct paths at a common speed of at least 1,450 m/s. The receiver moves at most 10 m/s. The listener moves slower than sound and its ear stays within 15 m of its emission point. These are sensitivity assumptions. We additionally allow .25 ms of uncertainty on each picked time in this comparison.

| Proposed cue and action | How much later the cue reached the same phone | Verdict if picks represent first arrivals |
| --- | ---: | --- |
| A click 2 before B starts | 170.658 ms, phone 1 | Too late |
| B click 2 before A starts | 223.460 ms, phone 6 | Too late |
| A click 2 before B click 2 | 52.670 ms, phone 1 | Too late |
| A click 3 before B click 3 | 125.772 ms, phone 1 | Too late |
| A click 3 before B click 4 | 4.626 ms, phone 1 | This comparison cannot decide |

Even if the very first click was missed, a two-gap cue ends no earlier than listed click two. Missing a first click on the responding side only moves the start earlier. Assigning false marks, mistaking indirect paths for first arrivals or missing two earlier cue marks can defeat the argument.

## What the recording leaves open

**Added after scoring.** We matched the other channels as well and built two moving geometries with the same array. Reflecting B across the vertical plane of the receivers preserves every modeled arrival. It changes the distance the sound must travel between the sources.

| Sound available at B | One fit | Its reflection |
| --- | ---: | ---: |
| A click 1 when B starts | 17.858 ms early | 17.897 ms late |
| A click 2 at B click 3 | 19.485 ms early | 15.519 ms late |

These examples use 1,450 m/s and the emission point for hearing. Both signs survive a 15 m ear offset. They also survive **at every constant sound speed from 1,450 to 1,530 m/s** if we refit the source tracks. Each refit matches all 50 measured delays relative to phone 6 within 8.26 µs. A separate local delay check rules out errors as small as 6 µs on every direct phone 2 versus 1 match along an ordered straight track. The two error measures differ. [Proof and numerical limits](../../experiments/prefix-geometry.md).

The delay tolerances describe fits. Actual peak accuracy, array shape, range, water profile, audibility and response latency are unknown. No confidence interval for whale behavior follows from this one selected minute. Earlier calls, a shared schedule, coincidence and a response to an earlier cue all remain possible.

**Next test.** Obtain independent source locations on both sides of the array plane and identify first arrivals on new encounters. Separate the decision to begin from a possible change to click three. Predict that change from a gap demonstrably available before click three, against the recipient's own previous gaps and the shared rhythm. Require the prediction to fail when the same gap arrives too late. Leave the existing discovery unchanged.

[Replay](../../experiments/README.md#two-overlapping-openings)
