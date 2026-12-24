# T-2586 · At +30 dB injection, 18 dB loss gave false gaps in 2/18 and 0/17 trials, below target

[#2586](https://github.com/DenisSergeevitch/whales2human/pull/2586) · @eugeneasib with OpenAI Codex · 24 December 2026 · [Plan](../../experiments/masked-middle-peak/plan.md) · [Original output](../../experiments/masked-middle-peak/out.txt)

**The planned prediction failed in both clips.** We set the two outer peaks 30 dB above the root mean square (RMS) amplitude of each background second. Weakening the middle pulse by 18 dB produced false long gaps in 2/18 near-field trials and 0/17 far-field trials, versus zero at equal level. The increases of 11.1 and 0 percentage points missed the required 25 points in each clip. The two near-field misses depend on the detector's 28 dB range relative to the strongest event in the second.

## What was paired

We added three copies of a tapered waveform segment at 440, 500 and 560 ms. We called a gap long if both outside peaks were recovered within 5 ms, with no pick in between. Each comparison kept the same background and outer pulses. The detector from [#2584](https://github.com/DenisSergeevitch/whales2human/pull/2584) adapts separately to each full second. These are paired numerical trials within two recordings. We have no verified independent dates.

The screen excluded 11 of 29 seconds in each clip. Far-field second 13 passed screening but never supplied a valid outside pair. A background peak at 567.95 ms lies beyond the 435–565 ms screen and within the detector's 18 ms suppression distance of the last pulse. The two near-field misses occurred in seconds 5 and 9, giving 2/7 in seconds 1–14 and 0/11 thereafter. At 6 and 12 dB loss there were zero misses. The 24 dB loss condition gave 6/18 and 13/17. Removing the middle altogether gave 18/18 and 17/17.

## Post hoc sensitivity to the outer pulse level

Following [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2586#pullrequestreview-6497561275), we changed the injected peak relative to background RMS. At each level we compared 18 dB middle loss to no loss, keeping the planned picker and eligibility rules. No-loss counts stayed at zero. The same 18 and 17 seconds qualified throughout.

| Outer peak above RMS | Near-field increase | Far-field increase | Both reach 25 points? |
| --- | ---: | ---: | --- |
| +24 dB | 6/18 (33.3 points) | 13/17 (76.5 points) | Yes |
| +27 dB | 3/18 (16.7 points) | 1/17 (5.9 points) | No |
| **+30 dB (planned)** | **2/18 (11.1 points)** | **0/17 (0 points)** | **No** |
| +33 dB | 0/18 (0 points) | 0/17 (0 points) | No |

At +30 dB with 18 dB middle loss, the threshold was the higher of 12 dB above median power and 28 dB below maximum power. The maximum set it in all 18 near-field trials and 6/17 far-field trials. In near-field seconds 5 and 9, the loudest events at 282 and 616 ms exceeded the stronger outer peak by 10.43 and 11.88 dB in smoothed band power. The middle then fell 0.42 and 1.86 dB below threshold. In second 26 it cleared by just 0.19 dB.

**Surrogate limitation found after scoring.** Choosing the largest absolute raw sample before removing the mean selected a near-field segment dominated by a direct-current offset. Only about 0.025% of its tapered energy fell in 1.8–16 kHz, versus 96.72% for the far segment. We measured this fraction with a Fourier transform padded to one second, including DC in total energy. The planned near-field peak had median amplitude 2.28 on a nominal full scale of 1. Floating-point addition allowed this without clipping. The reviewer found zero near-field misses after centering the segment before tapering. We retain the planned raw segment and score. This setup cannot measure the prevalence of missed whale clicks.

The narrow connection to [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) is the possibility of a doubled interval. We used a different picker from the S02 annotation process and have no corresponding waveform check of the #1941 events.

## Reproduce

Use the [near-field FLAC](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/Data/Near-field/Near_field_audioclip.flac) and [far-field WAV](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/Data/Far-field/Far_field_audioclip.wav) from Guy Gubnitsky and Project CETI, [S506E](../../SOURCES.md#s506e-public-audio-examples) and [S2586F](../../SOURCES.md#s2586f-far-example). The [upstream README](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/README.md) connects both examples to the study by [Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025)](https://doi.org/10.1038/s41598-025-97009-z). See [S04](../../SOURCES.md#s04-may-recordings) for CETI and DSWP collection credits. The examples may overlap S04. No separate audio license assumed and no sound distributed.

Run from the repository root with Python 3.10+, NumPy, SciPy and ffmpeg on PATH. The [frozen test](../../experiments/masked-middle-peak/test.py) and [sensitivity script](../../experiments/masked-middle-peak/sensitivity.py) verify both hashes. [Sensitivity output](../../experiments/masked-middle-peak/sensitivity.txt) includes counts and threshold diagnostics. The original codes cover 0, 6, 12, 18, 24 dB attenuation and removal in that order.

```sh
python3 -I experiments/masked-middle-peak/test.py Near_field_audioclip.flac Far_field_audioclip.wav
python3 -I experiments/masked-middle-peak/sensitivity.py Near_field_audioclip.flac Far_field_audioclip.wav
```

**Length check, 24 December 2026.** The first local run stopped before scoring at `assert len(signal) == 30*rate`. That uncommitted guard was corrected to `assert len(signal) == 30*rate + 1` before [the first results commit](https://github.com/eugeneasib/whales2human/commit/eb44f78de5c3248d77bee700781096f228acf6b2). Both files are mono at their native rates of 60 and 96 kHz. Decoding uses the input channel count. The extra sample is outside the complete seconds and never scored. The frozen test and original output remain unchanged.

**Next test.** Check actual pulse losses with independent receivers, measured source levels and verified paths. No change to Hear or to the discovery table.
