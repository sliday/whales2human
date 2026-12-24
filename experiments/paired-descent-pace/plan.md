# Does the first whale's search pace tell how deep the second will hunt?

[49b5827f](https://github.com/Waland2/whales2human/commit/49b5827f74881598135a14b424a85ca3433229d0) · 23 December 2026 · @Waland2 with OpenAI Codex · exploratory · [T01](../../theories/current/dive-intention.md)

**Closest result and discriminator.** [T-1369](../../theories/failed/companion-depth.md) found that even a *future* companion hunt could predict depth, so on its nine Dominica and Azores dates below I ask whether longer search intervals on A predict greater depth on B **beyond both descents and prior hunting depths**, better than the same adjustment from the wrong A hunt.

[T-1827](https://github.com/DenisSergeevitch/whales2human/pull/1827) tested the **caller's own** descent beat and maximum depth, including Dominica and Azores tags here. Its forecast failed away from development despite positive slopes. [T-2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) reports related paces across whole hunts, including both August 2010 dates. [T-1581](../../theories/failed/depth-direction.md) tested a ten-second move **toward A**. Here the two animals can be going away from each other. If longer listening intervals reflect a deeper shared search target, A might tell us something B's own early clicks have yet to reveal. A common, slowly moving food layer could make an old cue look useful too.

## Recording audit before the score

I read the log, source and encounter registers, open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No newly verified paired track there. I saw the earlier results, checked hashes, format and counted openings using only their first 180 s. The time and opening-history screen alone gave 89 possible forecasts. I have not compared these cues with later depth. All dates have prior uses. No new test set, optimization or claim of independent replication.

One row per deployment date, both directions. Keep all excerpts, reannotations, overnight extensions and simultaneous tags together. No between-date fitting. Use the entire listed extent of each named tag, with the truncation rules below, no inferred coverage beyond it. Exclude unlisted pairs, notably the [disputed Gulf clocks](../../theories/failed/gulf-tag-depth-clock.md) and 078c/d with the [break in the clock chain](../../theories/failed/pace-transfer.md). The nine pairs are outside [#1953's sonar list](https://github.com/DenisSergeevitch/whales2human/pull/1953). Individuals can recur, including FORK on 078 and 090 and TBB on 119 and 091.

| Date | First / second tag | Add to second, s | Same encounter or related views kept together |
| --- | --- | ---: | --- |
| 2010-08-10 | pm10_222a/b | 960 | Azores, nominal minute clocks |
| 2010-08-16 | pm10_228a/b | 6600 | Azores, nominal minute clocks |
| 2014-04-29 | sw14_119a/b | 1870.17 | S01/S19A/S06 |
| 2015-03-02 | sw15_061b/c | 3833.84 | S01/S19A/S06 |
| 2015-03-19 | sw15_078a/b | 1224.22 | S01/S19A/S06, also c/d, only a/b used |
| 2015-03-31 | sw15_090a/b | 1449.72 | S01/S19A/S06 |
| 2015-04-01 | sw15_091a/b | 2011.47 | S01/S19A/S06, spent |
| 2018-05-20 | sw18_140a/b | 2093.46 | S04 including W03, spent |
| 2021-08-03 | sw21_215a/b | 13570.05 | Azores paired tags |

Use Tiago A. Marques and the original field and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), supplement f35af43, `clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No separate licence identified. Keep it external. Offsets from [T-1229](../companion-stop/plan.md#exact-definitions), relative to the first tag. Except 2010, earlier work used shared sounds. This is retrospective alignment, no independent evidence of synchrony.

A and B mean separate tag records. Independent pressure trajectories and the tag labels support separate tracks. Attachment throughout, wearer credit for each click, direct peaks, filtering delay, sample clocks, drift, masking, echoes, receipt and travel times cannot be verified from the table. No individual or causal assignment. A two-minute buffer would allow 60 s clock error plus 60 s for propagation and processing, assumptions only. B is already moving at decision. This predicts subsequent **recorded depth** conditional on descent, never initiation or hearing.

## Freeze at B's third minute

1. Per tag read finite `sss` (seconds) and `z` (m, positive down). First valid row wins equal times. Round times to nearest microsecond, ties even, and sort. An episode starts at the first mark or after a gap ≥300 s and ends before the next such start. Missing marks do not establish silence.
2. Use the [T-1827 opening](https://github.com/ponikarovskii/whales2human/blob/42894e2c8/experiments/descent-beat/plan.md). At elapsed 180 s require ≥30 gaps in [0.2,3] s between successive marks in [0,180], ≥10 of those ending in (120,180], ≥10 marks in (120,180] and an ordinary least-squares slope of depth on time with intercept ≥0.5 m/s on those late marks. Beat g is the median of those late-ending qualifying gaps in seconds. Movement m is last listed depth through 180 s plus 60 times that slope, a one-minute projection. An opening means one passing this screen, regardless of follow-up.
3. For each B opening take the latest A opening with start **120 to 3,600 s earlier**, inclusive. Earlier A's beat can thus come from a previous hunt. Never substitute an older opening if a later check fails. Require the immediately preceding opening on each tag too. Δg and Δm on each tag are current minus that preceding opening.
4. For each of those four openings flag possible copies using [T-1229's warning](../companion-stop/plan.md#exact-definitions). Five consecutive marks wholly inside [0,180] repeat five consecutive marks anywhere on the other tag, first marks within 2.5 s on the common clock, each corresponding gap differing by ≤2 ms. Use only marks available by B's decision on both tags. Abstain on any flag. This cannot rule out other copies. Repeat admitting flags and report the number affected. The nominal 2010 clocks cannot reliably screen copies.
5. Define Y per opening as the median of ten minute means of listed depth at elapsed [600,1200) s in that episode, using only bins with ≥10 marks, at least eight bins required. Use available bins equally. For history require the immediately preceding B opening's Y window to end by B's decision and Y to exist. Use the latest A opening with an available Y whose window ended **by B's decision minus 120 s**, falling back to B's prior Y if none. No future data in this selection. Freeze all predictions now. Only then exclude missing B outcomes, counting them by sign of ΔgA. Score one row per B opening. Report wins, ties, misses and local locators.

## One forecast, in metres

Baseline F = previous B Y + 0.25 × (available A Y − previous B Y) + 0.25 ΔmB + 0.125 ΔmA + 100 ΔgB.

Give B's own history most weight, as in the [dive memory comparison](../../theories/current/dive-memory.md). Downweight the minute-long extrapolations and give A's change half B's weight. The round 100 m/s is close to [T-1827's Azores own-tag slope](https://github.com/DenisSergeevitch/whales2human/pull/1827), borrowed as a scale only. **Add 50 ΔgA**, half the own correction, e.g. +5 m for a 100 ms increase. These are fixed guesses. Also report simply repeating B's prior Y, and B alone (F omitting both A terms).

Use mean absolute error per date, then average dates equally. Positive gain = F error minus updated error. Report each date, every date deletion, and the fraction of all whole-date sign flips of gains reaching the observed mean or higher (one-sided, equal within 1e−9 m). A symmetry reference, not independent whales. Also combine 119 with 091 and 078 with 090 by averaging each pair of date gains before flipping.

- Below 30 scored openings or five scored dates, inconclusive.
- Retire if gain ≤0, if repeating B or B alone does at least as well as the update, or if the wrong hunt matches or beats it.
- Retain only as an exploratory lead for ≥1 m gain (one fifth of the example correction), sign tail ≤.05, positive gain under every date deletion and clock stress, and better than the wrong hunt on ≥5 comparable dates. Otherwise inconclusive. No biological conclusion.

**Wrong hunt.** Where A has three openings including current, substitute the previous ΔgA, leaving F unchanged. Compare on identical cases. Also substitute the change at the first A opening *starting after* B's decision, as an impossible forecast on its available subset. The latter is a diagnostic only. For a pre-cue control, when B's previous target window ended before A's current start and B's preceding two Y values exist, add the same 50 ΔgA to the penultimate Y to predict the previous Y. Compare with repeating the penultimate Y. Report short (≤20 min) and longer start lags separately.

**Stress.** Rebuild at ±60 s on the second tag for 2010 and ±15 s elsewhere (all minus, all plus), including copy checks. Count changed assignments and exclusions. Drop the 2010 dates together. Bound how much missing outcomes could move gain using ±|50 ΔgA| per missing case and re-averaging all issued forecasts. Check decisions after replacing later marks. For a weight objection compute the best possible error in hindsight for F + c ΔgA, c ≥0, by trying zero and all nonnegative residual-to-cue ratios. Also minimize over every nondecreasing correction with value zero at ΔgA = 0, equal predictions for equal cues and the same date weights. These are sample bounds, never fitted forecasts.

**Pressure check.** Use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0, both tags for 119, 061, 090 and 091, files and hashes in [T-1528](../same-depth/inputs.sha256). Same records, another way to sample the outcome. On issued B windows keep forecasts fixed and replace only the target by the median of ten one-minute means of all finite pressure samples p at times i/fs from zero, adding 11.23 s to times >6432 on 091a per [T-1528](../same-depth/same_depth.py). Require ≥590 samples per minute at 10 Hz in all ten minutes. No interpolation. Compare with click sampling on common cases. A pressure discrepancy calls the movement reading into question. This does not establish attachment.

## Reproduction

Run `python -I experiments/paired-descent-pace/score.py "$D/clall.txt" --pressure "$D/S06" --cases` from the root. Check hashes first. Report all attempted rules. Reconstruct decisions and errors with a second implementation from the inputs, including a separate calculation of the best possible gain. Keep raw rows, traces and per-case files local.
