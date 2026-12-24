# T-2587 · First-pulse stereo filters beat an equal split in only 9 of 91 constructed collisions

[#2587](https://github.com/DenisSergeevitch/whales2human/pull/2587) · @eugeneasib with OpenAI Codex · 2026-12-24 · [Plan](../../experiments/coincident-stereo/plan.md) · [Output](../../experiments/coincident-stereo/out.txt)

**At equal strength the spatial filter scored 0.836 mean error, half allocation 0.506 and swapped assignments 1.220. Only 9 of 91 pairs beat half allocation.**

This is a controlled separation problem using recordings with known contributions to each constructed mixture. We used 14 of the 20 cuts after rate, stereo and window checks. Five failed the format screen. Clip 912 lacked room before the first pick. We used the original automatic marks for every clip, including clips where [#2584](https://github.com/DenisSergeevitch/whales2human/pull/2584) missed an edge. The first patch sets the spatial filter. Only the last patches are mixed and scored, so the exact mixed waveforms are unavailable to the filter.

Lower squared error is better. The assignments beat exchanging the outputs, but gave more error than half the mixture on average under every single-clip omission (0.798–0.902 vs 0.502–0.508). Pair 1150 and 553 gave 1.412 vs 0.511. Reversing the second signal's polarity gave 0.830 vs 0.494 overall with nine wins. Two channels may share similar transfer functions. Changes of path, selection of an unrelated automatic peak and within-click multipath can all defeat a single reference.

The 91 mixtures share 14 recordings and unknown dates. Their labels distinguish input files only. There is no independent evidence for two whales in any one recording. No acoustic signal is played or redistributed. This extends the second-path question in [#1140](https://github.com/DenisSergeevitch/whales2human/pull/1140) to recovery of both waveforms.

The recovery criterion failed.

## Reproduce

Paradise et al., DSWP [S07](../../SOURCES.md#s07-wham-clips), CC BY 4.0 audio. [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) from Teagan Smith. No separate terms assumed for the automatic labels.

WAV_DIR is the [pinned Raven folder](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs). Python with NumPy and SciPy. The manifest is checked before scoring.

```sh
python3 -I experiments/coincident-stereo/test.py WAV_DIR
```

[Analysis](../../experiments/coincident-stereo/test.py) · A second calculation replaced matrix inversion by a transposed linear solve and used the norm of the first residual alone (the other is its negative). All printed values agreed.

**Next test.** Test measured, simultaneous paths with calibration pulses close to the collision in time. No change to Hear or to the discovery table.
