# Does one click train's change of pace predict the next interval in another?

**Inconclusive by the planned rule.** When one train slowed, extending the other train's forecast raised mean absolute error from 60.90 to 61.88 ms. Only eight later returns could be scored, two below the planned minimum. All eight followed lengthening intervals. Even the most favorable completion of the three missing returns could save at most **0.17 ms** across all eleven forecasts, short of the 1 ms goal.

T02 · [#2094](https://github.com/DenisSergeevitch/whales2human/pull/2094) · 2026-12-23 · @alexalexalex333000-ctrl with Codex · [first commit](https://github.com/alexalexalex333000-ctrl/whales2human/commit/06c388770be448cc68bee33c0884aefc4178e233) · [plan](../../experiments/stereo-spacing/plan.md) · [every decision](../../experiments/stereo-spacing/output.txt) · [recount and misses](../../experiments/stereo-spacing/check.txt).

## New audio, one clock

The [PAMGuard tutorial v1](../../SOURCES.md#s2094p-pamguard-stereo-examples) supplies a stereo example recorded during a seismic survey off Australia. On the same recording we see two different sequences of regular impulses. A pulse reaching the second channel earlier than the first by 54–73 samples goes in band L. A lead of 12–36 samples goes in H. We assign bands before comparing rhythms. Neither a channel nor a band identifies a whale. The [Norwegian comparison](array-pace.md) had a second buoy, here there is just one stereo file. No known shared encounter with that test, [Hawaii](side-by-side.md) or [Martinique](../failed/repay-phase.md). Missing field dates preclude a general independence claim.

I saw delay histograms from the whole example and provisional detection times in its first 150 s. The later 208 s are a descriptive check within the same recording, with history reset. Neither segment is independent confirmation. No learned parameters. The exact [rules](../../experiments/stereo-spacing/plan.md) were committed before scoring.

## Predicting the next detection

At 25 ms after the last of three regular B marks we give a forecast based on B's latest interval and a quarter of its last change, capped at a 20 ms adjustment. To test following, also shift the forecast by a tenth of A's latest fractional change, capped at 2% of B's last interval. A must already have three coherent marks and its latest must precede B's by 50–1,200 ms. Test both directions. The target is the first retained B detection within 1.5 s of the triggering mark. A missing detection can reflect masking or a change of direction. It does not show that an animal stopped.

| Segment | In bands | Edge | B history failed | A too old, too recent or absent | A history failed | Copy veto | Issued | No return | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0–150 s | 297 | 5 | 153 | 27 | 63 | 0 | 49 | 9 | 40 |
| 150–358 s | 202 | 0 | 129 | 40 | 22 | 0 | 11 | 3 | 8 |

Earlier, 3/29 lengthening and 6/20 shortening cues lacked returns. Later, 2/10 lengthening and the only shortening cue lacked returns. One history can lead to several related forecasts. No independent-animal counts or click-level significance tests.

| Mean absolute error in ms | Repeat B | B momentum | Follow A | Reverse A | Displace A |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 91.213 | 88.119 | 89.059 | 87.818 | 88.885 |
| Later | 62.906 | 60.898 | 61.879 | 59.918 | 58.162 |
| Later B in L, six returns | 52.667 | 51.344 | 52.624 | 50.064 | 47.676 |
| Later B in H, two returns | 93.625 | 89.563 | 89.645 | 89.480 | 89.621 |

Following won 5/8 later comparisons but two misses outweighed those gains. At frame 8,564,466 the forecast rose from 618.44 to 626.84 ms. The next interval was **609.75 ms**. At frame 8,593,734 the same A history again moved B later by 8.38 ms and B returned earlier. The cue displacement is a retrospective control, not a deployable forecast. It rotates fractional changes halfway around the scored list within each segment and B band.

Removing each occupied 30 s block left a gain of −1.365 to +0.572 ms later and −1.001 to −0.808 earlier. These are influence ranges, not confidence intervals. Requiring at least 200 ms separation cost 1.226 ms on seven later cases. Raising the correlation threshold to .80 cost 2.533 ms on four, all in one block. Delaying channel 1 by 30 ms left zero qualifying histories in either segment.

## What could overturn this interpretation?

- **Missing returns.** In [checks specified after scoring](../../experiments/stereo-spacing/checks.md) the two forecasts differ by U. For any missing outcome their absolute errors can differ by at most the magnitude of U. Adding the most and least favorable differences to the observed sum and dividing by all issued decisions gives [−1.594, +0.168] ms later and [−1.329, −0.207] ms earlier. This bound applies only to the issued cases and this update. It cannot repair mistaken detections or bound other rules.
- **Source separation.** The range of B minus A lags across each later triple was 209–458 ms, inconsistent with one rigidly time-shifted copy of those three marks. But a separate two-frequency check agreed on all six marks for only 5/11 later histories (33/49 earlier). In one comparison the mean delays came within 0.67 sample. Secondary autocorrelation peaks were unstable across odd and even clicks. Variable echoes, additional callers, different animal orientations and survey noise remain possible. No calibrated baseline, source position, tag movement or travel time to a recipient. Neither emission order nor hearing is established.
- **Another file.** The [post hoc extension](../../experiments/stereo-spacing/extension.md) held all detector settings fixed for a second seismic example. No exact one-second stereo copies in 291 checks. Of 125 retained marks, 61 failed B history, 62 lacked a suitably timed A and two failed A history. [Zero decisions](../../experiments/stereo-spacing/extension.txt). Unknown geometry and possible shared fieldwork, no additional test date.
- **Reproduction.** Codex separately recomputed errors from integer frame locators with rational arithmetic and checked delays from the WAV in two frequency bands. Zeroing future audio preserved 11/11 later decisions. The arithmetic check uses the same analyst and detections. No independent animal labels or raw tag data.

A decisive follow-up needs simultaneous source assignments from another calibrated array or paired tags, complete coverage through the return, both shortening and lengthening cues, and repeated days. Match B's past timing and movement before interpreting a change as following.

## Replay

Python 3.11+ with NumPy, tested on 3.12.16 and 2.3.5. Run at repository root with the pinned v1 archive outside it. No manual annotation. The scripts verify each scored WAV and read no executable material from the ZIP.

```sh
curl -fL --retry 4 -C - https://zenodo.org/records/15878143/files/webTutorialDataset.zip -o ../webTutorialDataset.zip
python -I experiments/stereo-spacing/score.py ../webTutorialDataset.zip
python -I experiments/stereo-spacing/check.py ../webTutorialDataset.zip
python -I experiments/stereo-spacing/extension.py ../webTutorialDataset.zip
```

Compare stdout with [output.txt](../../experiments/stereo-spacing/output.txt), [check.txt](../../experiments/stereo-spacing/check.txt) and [extension.txt](../../experiments/stereo-spacing/extension.txt). The check reads the committed locators. Zero in the target column denotes missing follow-up. Frame numbers are zero-based. Divide interval counts by 48 for milliseconds.
