# T01 · Can S06 retain a pause and distinguish it from a reversal?

2026-12-24 · @SeiOkami with OpenAI Codex · [#2424](https://github.com/DenisSergeevitch/whales2human/pull/2424) · [T01](../../theories/current/dive-intention.md) · [Frozen plan](plan.md)

The frozen calibration failed. For planted two-second pauses in yaw, the mean recall of same-sign resumption and reversal was **43.0% with the trailing readout and 0.0% with the causal 0.08 Hz proxy**, a gain of **+43.0 percentage points** (95% date-bootstrap interval +40.0 to +46.2). There were 1,086 backgrounds on 19 tags and 12 deployment dates. The classifier had the planted dwell timing and starting direction.

## What the filters preserve

| Axis | Dwell | Readout | Continue recall | Pause and resume recall | Pause and reverse recall | False interruption on continuation |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Yaw | 1 s | Trailing | 64.3% | 34.2% | 34.2% | 4.8% |
| Yaw | 1 s | Causal low-pass | 99.7% | 0.0% | 0.0% | 0.0% |
| Yaw | 1 s | Zero-phase low-pass | 100.0% | 0.0% | 67.2% | 0.0% |
| Yaw | 1 s | Delay-aligned low-pass | 99.8% | 0.0% | 69.3% | 0.0% |
| Yaw | 2 s | Trailing | 69.0% | 43.2% | 42.8% | 2.9% |
| Yaw | 2 s | Causal low-pass | 99.8% | 0.0% | 0.0% | 0.0% |
| Yaw | 2 s | Zero-phase low-pass | 100.0% | 0.0% | 96.0% | 0.0% |
| Yaw | 2 s | Delay-aligned low-pass | 99.7% | 2.3% | 84.8% | 0.0% |
| Yaw | 4 s | Trailing | 74.8% | 59.7% | 60.1% | 0.2% |
| Yaw | 4 s | Causal low-pass | 99.8% | 0.0% | 0.0% | 0.0% |
| Yaw | 4 s | Zero-phase low-pass | 100.0% | 1.5% | 98.8% | 0.0% |
| Yaw | 4 s | Delay-aligned low-pass | 99.7% | 48.8% | 93.7% | 0.0% |
| Roll | 1 s | Trailing | 66.6% | 37.3% | 37.3% | 4.1% |
| Roll | 1 s | Causal low-pass | 98.2% | 0.0% | 0.0% | 0.0% |
| Roll | 1 s | Zero-phase low-pass | 99.7% | 0.0% | 56.5% | 0.0% |
| Roll | 1 s | Delay-aligned low-pass | 98.3% | 0.4% | 64.5% | 0.0% |
| Roll | 2 s | Trailing | 70.1% | 43.8% | 43.9% | 2.2% |
| Roll | 2 s | Causal low-pass | 97.9% | 0.0% | 0.0% | 0.1% |
| Roll | 2 s | Zero-phase low-pass | 99.6% | 0.3% | 84.9% | 0.0% |
| Roll | 2 s | Delay-aligned low-pass | 98.4% | 2.8% | 80.1% | 0.0% |
| Roll | 4 s | Trailing | 76.8% | 64.2% | 64.0% | 0.3% |
| Roll | 4 s | Causal low-pass | 98.2% | 0.1% | 0.2% | 0.0% |
| Roll | 4 s | Zero-phase low-pass | 99.6% | 6.3% | 92.5% | 0.1% |
| Roll | 4 s | Delay-aligned low-pass | 98.8% | 41.3% | 86.9% | 0.1% |

The decision counts wrong directions and abstentions as misses. [Aggregate confusion matrices](expected.json) retain every category. Each condition has two planted signs per background, so a matrix row contains 2,172 trials before tag and date weighting. Each date contributes equally. The bootstrap summarizes differences among these reused dates.

The trailing readout fell short of 80% recall for both four-second interruptions and for continuation. 12 dates met the ten-background minimum. The smallest leave-one-date-out gain was +42.1 points. Shifting the decision bins by −0.2 or +0.2 s gave +41.4 and +42.2 points. Shifting the low-pass readout later by its 2.813 s DC group delay left a gain of -0.5 points. After alignment the low-pass proxy recovered 84.8% of reversals and 2.3% of same-sign resumptions. The trailing readout abstained on 52.3% of same-sign resumptions and 57.2% of reversals. It never exchanged the two labels at this duration. The separate zero-phase replay produced a maximum 4.48° difference by the issue time across plants that have identical motion up to then.

The uninterrupted and two interrupted trajectories had the same initial speed and direction. With the late endpoint adjustment, all reached the same angle at +11 s. The adjustment left the causal outputs unchanged through the decision bins. All known clean cases were recovered by the trailing readout. These controls check whether the scores use the turn history, including the near-zero rate and the sign on resumption.

| Deployment date | Backgrounds | Yaw gain at 2 s (percentage points) |
| --- | ---: | ---: |
| 2014-04-16 | 52 | +45.2 |
| 2014-04-24 | 64 | +49.6 |
| 2014-04-29 | 78 | +52.9 |
| 2015-03-02 | 153 | +39.3 |
| 2015-03-19 | 107 | +42.7 |
| 2015-03-26 | 54 | +38.4 |
| 2015-03-31 | 156 | +37.3 |
| 2015-04-01 | 120 | +37.4 |
| 2015-04-07 | 69 | +52.2 |
| 2015-04-10 | 87 | +41.9 |
| 2016-04-12 | 72 | +42.4 |
| 2016-05-12 | 74 | +36.5 |

First-failure counts on candidate grid anchors were 198 outside wear, 0 nonfinite, 1,443 pressure, 152 norm, 1,512 geometry, 1,086 eligible. The grid starts at 120 s into each file and counts anchors through the buffered end of wear. Both filters use the same windows. Some tags were excluded at the file level for clock skips, sensor faults, rate or availability, as listed in the plan. The test uses depth and gravity/field bounds before planting and keeps every eligible background for all conditions.

## Replay and scope

Use [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) and the [published wear estimates](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings). Put the pinned files in one directory or split the three extra profile files into a second directory. Set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to 1. Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2 produced the checked aggregate.

```bash
python -I -X utf8 experiments/turn-pause-resolution/score.py /path/to/S06 /path/to/S06-extra
python -I -X utf8 experiments/turn-pause-resolution/check.py /path/to/S06 /path/to/S06-extra
```

The first command emits the aggregate JSON and supports an optional local `--details` path for window decisions. The second rebuilds the eligible windows, integrates the specified velocity independently, uses explicit rotations to verify the vector transformation and applies a direct scalar filter recurrence. Its count and date-weighted comparisons agree with the saved aggregate. Before loading the recordings, review corrected the layout of the causal filter's initial-state array. The registered rules and decision thresholds did not change.

This follows [#2274's stable-heading forecast](https://github.com/DenisSergeevitch/whales2human/pull/2274) and [#1714's screening of continued turns](https://github.com/DenisSergeevitch/whales2human/pull/1714). The 0.08 Hz filter is an explicit proxy. The source's orientation processing, an animal's actual motion, and response to a received sound were outside this comparison. The planted component replaces slow angular variation and preserves the higher-frequency residual of the same sensor-derived angle. There is no independent motion truth for actual behavior. A real listener test still needs synchronized verified arrivals, independent motion evidence and a way to estimate the dwell timing without giving the classifier its true duration.
