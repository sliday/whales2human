# T-1879 · The background rose after louder clicks, with only five pairs on 23 May

[#1879](https://github.com/DenisSergeevitch/whales2human/pull/1879) · [First plan commit](https://github.com/weals-theater/whales2human/blob/cfa2d7230154d9c84655e4e9b2365a45536dc2ab/experiments/floor-dip/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/floor-dip/plan.md)

**Insufficient evidence.** The median change after a loud rather than a quiet click was +1.17 and +2.12 dB across two bands on 20 May, against a predicted drop of at least 1 dB. Only 5 of the required 20 pairs qualified on 23 May.

[#1647](../../theories/current/missing-codas.md) found quiet codas missing from the May sheets. One possible mechanism is a brief reduction in recorder gain. Such a reduction should also affect background energy in two separate frequency bands. We compared the strongest and weakest marked pulses in each series when isolated by more than 60 ms and separated by at least 6 dB in level.

### Background contrast

Measure the change from 30–10 ms before each mark to 10–30 ms after it and subtract the change at the weaker mark. Use a second contrast entirely before each mark to check drift. Columns give medians in dB over pairs from the same date. The frequency bands are 0.5–2 and 9–14 kHz.

| May 2018 | Rows | Marks passing / all | Pairs (files) | Low | High | Earlier low | Earlier high |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 586 | 2,154 / 3,468 | 55 (12) | +1.17 | +2.12 | −1.09 | +0.73 |
| 23 | 172 | 387 / 953 | 5 (3) | +0.86 | +8.22 | +0.90 | −3.99 |

On the 20th, dropping any one file left both medians positive, +0.81 to +2.37 and +2.07 to +4.16 dB. On the 23rd the low-band median ranged from −1.12 to +2.24 and the high from +7.56 to +9.79. Those ranges measure sensitivity to individual cuts, with both days potentially one encounter.

A fall of at least 1 dB in both bands occurred in 14/55 and 0/5 individual contrasts. In sw140a clip 15, row 11 gave −7.43 and −16.12 dB, while row 14 gave +6.09 and +18.50. Reverberation or a second unmarked pulse can raise the apparent floor and hide a gain change. This test cannot identify missing calls or rule out compression at other times.

## Reproduction

Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), CETI and DSWP, May recordings. Use the 27 S04 worksheet/audio pairs pinned in experiments/inputs.sha256 and experiments/may-audio.sha256. The folder terms are unclear. No source material is redistributed. Use the [S04 archive links](../../SOURCES.md#s04-may-recordings) to place the matching worksheets and FLACs together outside Git. Set S04 to that directory. Both programs verify the two project manifests. The optional `--cases` after the directory in run.py prints the individual contrasts and worksheet locators. Rows count the header and marks start at 1.

From the repository root use Python 3.14 with NumPy 2.5.5, SoundFile 0.13.1 and xlrd 2.0.2.

```sh
python3 -I experiments/floor-dip/run.py "$S04"
python3 -I experiments/floor-dip/check.py "$S04"
```

A second pass used sorted neighbor distances and a full complex FFT, confirming 55 and 5 contrasts and all eight medians. Codex wrote both calculations and checked them on the same inputs. This verifies arithmetic only. All recordings were already examined. No new encounter or change to translation progress.

**Next step.** Check calibrated gain logs against independently measured background levels on another receiver.
