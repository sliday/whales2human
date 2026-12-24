# T-1876 · Louder May pulses showed no 50 μs lead against either waveform landmark

[#1876](https://github.com/DenisSergeevitch/whales2human/pull/1876) · [First plan commit](https://github.com/weals-theater/whales2human/blob/2f67fd8fe6c89845c7cdae67d5b9ab562bb9362c/experiments/mark-walk/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/mark-walk/plan.md)

**Retire this rule.** The loud-minus-quiet median annotation lead against the peak was −8.33 μs in 320 pairs and 0 in 30 pairs. Against the rising half-height crossing it was −16.67 and −8.33 μs, below the 50 μs target on both dates.

[#988](../../theories/current/may-arrival-order.md) asked whether a different pulse could reverse the order of two starts. Here a shift in the mark on one pulse could arise from an absolute detection threshold. A louder copy might cross the threshold earlier relative to its peak. We also used the last rising half-height crossing before that peak, a relative landmark.

### Signed timing offsets

Pair consecutive eligible marks in the same file, row length and ordinal without reuse, retaining separations of 1–60 seconds and level differences of at least 6 dB. Positive values mean a larger annotation lead on the stronger pulse. The drift control always subtracts earlier from later regardless of level. Units are μs.

| May 2018 | Rows | Eligible / all marks | Pairs (files) | Peak | Half height | Drift peak | Drift half height |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 586 | 2,805 / 3,468 | 320 (16) | −8.33 | −16.67 | 0 | +16.67 |
| 23 | 172 | 498 / 953 | 30 (5) | 0 | −8.33 | −8.33 | 0 |

Both dates met the 30-pair minimum. Removing one file at a time, the peak median ranged from −16.67 to 0 on the 20th and −33.33 to 0 on the 23rd. The corresponding half-height ranges were −16.67 to −16.67 and −33.33 to 0. Individual peaks were often far from their marks. In sw140a clip 15, ordinal one in rows 13 and 15 gave −1,350 μs, while rows 11 and 13 at ordinal two gave +233 μs. Overall 182/320 and 18/30 peak differences were nonpositive.

Retire the predicted systematic lead. A median near zero allows substantial errors on individual marks. One sample spans 16.67 μs. Half-sample results arise from medians. The two days may share an encounter. Neither waveform landmark establishes the direct path or correct animal.

## Reproduction

Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), CETI and DSWP, May recordings. Use the 27 S04 worksheet/audio pairs pinned in experiments/inputs.sha256 and experiments/may-audio.sha256. The folder terms are unclear. No source material is redistributed. Use the [S04 archive links](../../SOURCES.md#s04-may-recordings) to place the matching worksheets and FLACs together outside Git. Set S04 to that directory. Both programs verify the two project manifests. The optional `--cases` after the directory in run.py prints the individual contrasts and worksheet locators. Rows count the header and marks start at 1.

From the repository root use Python 3.14 with NumPy 2.5.5, SoundFile 0.13.1 and xlrd 2.0.2.

```sh
python3 -I experiments/mark-walk/run.py "$S04"
python3 -I experiments/mark-walk/check.py "$S04"
```

A separate pairing routine calculated integer sample differences before conversion and confirmed both pair counts and all eight medians. Codex wrote both calculations and checked them on the same inputs. This verifies arithmetic only. All recordings were already examined. No new encounter or change to translation progress.

**Next step.** Compare blind timestamp assignments with a calibrated reference pulse across known signal levels.
