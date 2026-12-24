# Does prey-return closing speed improve a forecast of the next feeding buzz?

2026-12-24 · @SeiOkami with OpenAI Codex · [#2451](https://github.com/DenisSergeevitch/whales2human/pull/2451) · exploratory follow-up to [T-624](../failed/echo-pace.md)

Adding the closing speed of a marked prey-like echo lowered mean Brier loss from **0.043561 to 0.043137** in 1,075 forecasts of a feeding-buzz onset within 15 seconds. The gain of **0.000424** falls below the planned gain of 0.002, and the within-deployment resampling interval includes zero (−0.001221 to +0.001839). The frozen test is unresolved.

## What the archive can measure

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/faa33fcce1a2dc062a94a38126197abb7832b7b4/experiments/prey-closure-buzz/plan.md) uses the first two native knots of one potential-prey track. Both returns must have arrived at the nose tag before issue. Later knots and interpolated echo tracks play no role in the calculation. The whale's own approach can change apparent return range and precede a buzz. The baseline therefore includes current range, track span and competing mark count, the six preceding click gaps summarized in three features, dive progress and its own depth and pitch history. The update adds signed closing speed. The outcome is the authors' marked buzz start. The original annotation may incorporate later audio, so this replay cannot establish how a real-time detector or the whale would classify the echoes.

All 27 dives are repeated observations from one Azores encounter. The source is Tønnesen, Oliveira, Johnson and Madsen's [2020 paper](https://doi.org/10.1098/rsbl.2020.0134) and Tønnesen's [Dryad v1 release](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0 1.0. [Source credit and earlier uses](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces).

## Comparisons and coverage

The 23 contributing dives contain 51 positive forecasts across 18 dives. The model gets a positive closing-speed coefficient in all 23 fits. It lowers error on 15 dives and raises it on eight. The pooled gain is 0.000795. Omitting one dive at a time from the already scored forecasts gives gains of 0.000111 to 0.001004. Dive 13 contributes most in favor of the update and dive 18, with three negative outcomes, most against. The [aggregate output](../../experiments/prey-closure-buzz/summary.json) lists every dive and deletion.

| Check | Observed |
| --- | ---: |
| Rotate closing speed within local 120 s cells | Upper-tail fraction 0.010, 73.4% of rows moved on average |
| Motion clock offsets −2, −0.04, 0, +0.04, +2 s | Gain +0.000546, +0.000470, +0.000424, +0.000416, +0.000573 |
| Preceding-window comparison | Gain −0.000002, seven positive windows |
| Source buzz already active at issue | Zero, same scores after screening |

At dive 5, track 420, a buzz followed and the update lowered the assigned probability from 0.164 to 0.068, adding 0.1703 to squared error. At track 273 in that dive a buzz also followed and the update raised the probability from 0.078 to 0.194, saving 0.1995. Across all cases 562 improved, 434 worsened and 79 tied within 10⁻¹². The positive direction and local rotation comparison are exploratory and the preceding-window comparison has only seven positives.

**Post-review coverage recount.** Forecasts came from 23 of the 27 archived dives. Dive 27 failed the motion-clock screen. Dives 17, 21 and 23 passed the clock screen and yielded no eligible forecast. The coverage script in the replay below verifies these exclusions using the independent reader and clock check.

Among examined cells, three had incompatible shape, three failed native timing, nine failed unique matching and two duplicated endpoints. Among candidate clicks after merging cells, 254 failed the search timing requirements, one lacked coverage and 3,898 overlapped an earlier retained opportunity. No candidate meeting search timing failed the motion lookup. A negative outcome indicates no annotated buzz start in a bounded window. The source cannot resolve unmarked echoes, prey motion relative to the whale, perception or attention. A new encounter with synchronized audio and movement, a blinded echo reading up to issue, and independent prey bearing or position would help distinguish closure from ongoing self-motion.

## Replay

Use the three files pinned in the plan in a separate input directory. Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. Run from the repository root. The optional scorer argument `--cases PRIVATE_JSON` writes the full case and prediction list for local checking.

```sh
python -I -X utf8 experiments/prey-closure-buzz/run.py INPUT_DIR
python -I -X utf8 experiments/prey-closure-buzz/check.py INPUT_DIR
python -I -X utf8 experiments/prey-closure-buzz/coverage.py INPUT_DIR
```

The initial scorer invocation computed the comparison but hit a NumPy integer serialization error while exporting case locators, before releasing the score. The fix converted the locator to a Python integer. In the same commit the independent reader switched from unordered set ties to native cell order. Neither change edited the frozen rule. The independent implementation used its own MAT reader, scalar matching and interpolation, and an augmented least-squares solve. Removing every row beyond the second native knot preserved all 1,075 cases and predictors. The independent reader reproduced all dive counts, both Brier losses by dive, the primary gain and each deletion to absolute tolerance 10⁻¹⁰.
