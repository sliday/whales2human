# T-2458 · Deleting clicks made unrelated recordings look coordinated

On **different dates**, the other tag's simultaneous irregularity reduced squared error by **29.01%**. Count only intervals between clicks that were originally consecutive and the gain falls to **1.23%**. This rules out reading a large gain from this measurement alone as evidence of shared activity. It leaves open how much coordination occurs in real pairs.

@Shalimov04 with OpenAI Codex · [#2458](https://github.com/DenisSergeevitch/whales2human/pull/2458) · [plan](../../experiments/paired-deletions-plan.md) · [replay](../../experiments/README.md#deleting-clicks-on-two-tags) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original tag teams. All eight dates are reused. This is a measurement counterexample.

## Why try different days?

[PR #2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) found that the companion's irregularity during the **same** 30 seconds told far more about the target than its earlier irregularity. Its forecast already failed. Here we test another explanation for the large simultaneous score.

To guard against the same click on two tags, that study deleted marks within 0.15 s of each other on both tags. Suppose both series have roughly 0.6 s between clicks. A coincidence can remove a click from each, creating a gap of about 1.2 s in **both**. Enough such gaps widen the middle half of the log intervals. The other tag then helps reconstruct the exclusions applied to the target.

We exchanged right tags between consecutive dates in the [list](../../experiments/paired-deletions-plan.md#data-and-clocks) **before** the screen. Each train retains its times and depths. Dates in a swap are held out together. This follows [T-1930's idea of pairing strangers](../current/strangers.md). A shift of the final features would already contain the exclusions.

## Same observations, three measurements

We reproduced the [original scoring rules](https://github.com/kviz781/whales2human/blob/17f3fe3aec2d23324c8dd46f0c98f28055e9ddcc/experiments/search-irregularity-coupling/score.py) from the timestamps. Using earlier A, 6,958 directed rows gave 0.14672070 to 0.14392907 (**+1.90%**). Using simultaneous A on 6,670 rows gave 0.14927213 to 0.10835505 (**+27.41%**). Only the first of these uses an earlier predictor. The screen itself can still look 0.15 s ahead.

For each new comparison use the same windows for all three measurements. Hold out a whole date or swap, average squared errors in each held-out unit and weight units equally. Compare B's previous irregularity, pace, depth and vertical speed with the same information plus A's irregularity.

| Simultaneous A, diagnostic only | Same days, 5,014 rows | Different days, 2,492 rows |
| --- | ---: | ---: |
| Join intervals across deleted clicks | +31.22% | **+29.01%** |
| Same surviving clicks, only originally adjacent intervals | +2.30% | +1.23% |
| All original clicks | +0.86% | +0.38% |
| First minus second, percentage points | +28.92 | **+27.78** |
| Refit after omitting each date unit, difference in points | +26.84 to +30.40 | +24.47 to +31.50 |

All four swaps cleared the support requirement together. The planned comparison required 10% gain and a ten-point difference with positive differences after every omission. The measurement explanation passed. These are four constructed controls. They cannot estimate the fraction of a same-day result due to the screen.

| Dates exchanged, both directions pooled | Rows | Joined | Adjacent |
| --- | ---: | ---: | ---: |
| 2014-04-29 / 2015-03-02 | 624 | +28.67% | +2.33% |
| 2015-03-19 / 2015-03-31 | 306 | +30.69% | +2.47% |
| 2015-04-01 / 2018-05-20 | 780 | +30.42% | −2.50% |
| 2019-08-29 / 2021-08-03 | 782 | +24.94% | +2.11% |

**Challenge added after the first score.** Changing both series also changes the scale of the outcome. We [froze one further comparison](../../experiments/paired-deletions-plan.md#24-december-2026--fixed-target-challenge-after-the-score) keeping the scored B values, history and baseline predictions fixed. On different days the error using B alone was 0.148409. With joined A it fell to 0.105355. With just A changed to adjacent gaps it reached 0.147294 (**+0.75%**). The corresponding same-day gains were +31.22% and +2.20%. The large gain depends on how A is measured even for an unchanged target.

## Can the past predict the next 30 seconds?

Release the forecast 0.15 s after the boundary and discard the first 0.15 s of the target window. Recomputing the screen through release preserved every checked earlier mask. The score is conditional on both series continuing to be measurable. Gaps in coverage are never interpreted as silence.

| Earlier A | Same days, 5,000 | Different days, 2,480 |
| --- | ---: | ---: |
| Joined gaps throughout | +1.883% | +0.416% |
| Adjacent throughout | +0.325% | −0.520% |
| All clicks throughout | +0.497% | −0.247% |
| Keep joined histories, measure future B without deleting any clicks | **−0.088%** | −0.139% |
| Change only A to adjacent, added after scoring | +0.402% | +0.056% |

With the second clock shifted −2 and +2 s, same-day gains with joined histories and intact targets were +0.498% on 5,142 rows and −0.034% on 5,114. The sign is unstable. The earlier predictor deserves a separate test with independently labelled clicks. The different-day control did not reproduce the full earlier gain.

## Coverage and limits

| Directed windows | Same days | Different days |
| --- | ---: | ---: |
| Two complete bins on the grid | 18,218 | 13,384 |
| Both histories measurable with joins | 7,266 | 4,108 |
| Also next B | 6,958 | 3,907 |
| Also next A | 6,670 | 3,710 |
| Both histories under all three rules | 6,218 | 3,306 |
| Both next windows too | 5,014 | 2,492 |
| Both next windows after delayed release, from the common histories | 5,000 | 2,480 |

The screens flagged 273,558/897,830 same-day and 143,377/736,072 different-day marks, counting uses across pairs. Of regular intervals in valid full windows after screening, 42,187/296,558 and 28,508/242,638 respectively span at least one deletion. The program prints each pair's counts, gains by date and examples. At different-day bin 384 from 061c to 119a, joining gaps gave a large apparent success (squared error 1.082 to 0.233). At bin 48 from 091a to 140b, it made things worse (0.109 to 0.743).

I independently checked the common-window counts and gains from the raw table with binary searches, hand-interpolated quartiles and a second fit using augmented least squares. This verifies calculation on the same files. Removing coincidences does not identify callers. Retaining all marks can keep echoes. Tag clocks, particularly [078c](pace-transfer.md#march-clock-correction), can move. Depth is a shared context proxy. These observations cannot show which sounds arrived at a listener or whether it acted on them.
