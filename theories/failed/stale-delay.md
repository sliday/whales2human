# T-1881 · Earlier stereo delays changed energy by less than 0.30 dB in 128 recorded pulses

[#1881](https://github.com/DenisSergeevitch/whales2human/pull/1881) · [First plan commit](https://github.com/weals-theater/whales2human/blob/062104e4f4044d479b5fae1b4d90d423345193b0/experiments/stale-delay/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/stale-delay/plan.md)

**Retire this rule.** No measured delay improved or reduced summed energy by 1 dB in 128 distinct target cuts. The reversed delay also scored zero, short of the required ten net gains per 100.

[#1123](../../theories/failed/coda-1123.md) recovered more planted pulses when it supplied an exact prior delay to a stereo sum. We asked how much that could help or hurt on real transients when only a prior peak in the file supplies the delay. The outcome here is energy retained in a cut. It cannot tell us whether a detector would have missed the pulse.

### Previous delay versus direct sum

All 47 available clips come from the [S07](../../SOURCES.md#s07-wham-clips) subset associated with sw061b on 2 March 2015 in [#914](../../theories/current/stereo-caller-label.md). No coda or caller labels entered. The scan yielded 276 candidate peaks in 1,469 complete 50 ms blocks. One file yielded none. Of 230 adjacent peak pairs, 54 fell outside 40–450 ms. All remaining pairs passed the previous correlation and target energy checks. Removing 48 exact target duplicates left 128 in 31 files. Two slightly displaced maxima can still be parts of one event.

At each target, compare the sum of two 2 ms waveform cuts with the unshifted sum. Use the best signed correlation at the prior peak to shift the second channel. The negative of that shift is a control. The three previous delays were −1, 0 and +1 samples in 39, 73 and 16 cases. One sample spans 8.33 μs.

| Rule | Gains ≥1 dB | Losses ≥1 dB | Minimum dB | Maximum dB |
| --- | ---: | ---: | ---: | ---: |
| Direct addition | 0 | 0 | 0 | 0 |
| Previous delay | 0 | 0 | −0.296 | +0.210 |
| Opposite sign | 0 | 0 | −0.459 | 0 |

All one-file omissions kept net utility at zero. In file 1396 the same +1 sample rule gave −0.296 dB at sample 79054 and +0.210 dB at 204535. At the latter peak the reversed sign gave −0.459 dB.

A descriptive check after scoring found that 50 of the 55 nonzero shifts improved energy by some amount, while none of the reversed shifts did. These modest changes missed the recorded margin. No larger delay was selected. This leaves open performance after abrupt changes in direction, where the assumed prior could be most damaging. These are unlabelled transients on one recorder, including possible noise and reflections.

## Reproduction

Paradise et al., WhAM (2025), Dominica Sperm Whale Project. S07 orrp/DSWP a2e5d6dd, CC BY 4.0. Uses 47 numbered recordings pinned in experiments/stereo-caller-label.sha256. No audio is distributed. Set S07 to the external directory of the 47 numbered WAVs in the plan from the [pinned release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). Both programs check [the stereo manifest](../../experiments/stereo-caller-label.sha256).

From the repository root use Python 3.14 with NumPy 2.5.5 and SoundFile 0.13.1.

```sh
python3 -I experiments/stale-delay/run.py "$S07"
python3 -I experiments/stale-delay/check.py "$S07"
```

A separate integer-PCM replay with correlation matrices and summed-signal variances recovered 128 cuts in 31 files, the same delay counts and both energy ranges. Codex wrote both calculations and checked them on the same inputs. This verifies arithmetic only. All recordings were already examined. No new encounter or change to translation progress.

**Next step.** Repeat on independent deployments with larger verified delay changes and an external record of which arrivals are present.
