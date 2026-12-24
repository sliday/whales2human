# Can early spatial signatures separate two fully overlapping final pulses?

@eugeneasib with OpenAI Codex · 24 December 2026 · Exploratory, reused observations.

[#1140](https://github.com/DenisSergeevitch/whales2human/pull/1140) tested peak order under a second path. Here require waveform recovery for simultaneous arrivals, with a swapped-label control. Reuse all 20 S07 cuts from #2584, whose picked edges and selection times have been examined. Dates may overlap, clips are the units and mixtures share clips. Exact input and manifest below. No biological label is available.

Use all stereo 48000 Hz clips with two or more distinct Raven peaks (End Time (s) minus 0.010 seconds). Extract first and last 384-sample windows centered at nearest sample (192 each side, end exclusive). Skip truncated, overlapping or zero-energy windows. Apply symmetric Hann per channel and normalize each two-channel patch jointly to unit L2. Pair every two eligible clips. Add last patches sample-aligned at equal energy with positive polarity. This constructed collision has known component waveforms. Also invert the second component as sensitivity.

For each real FFT bin of a first patch let P = x x* / (x* x) with two complex channel values in x, zero matrix for zero energy. Define A and B as the two P matrices each plus 0.05 I for stability. For mixture bin y estimate first component A inverse(A+B) y and second by subtraction, then inverse transform. Compare the sum of squared errors for both estimates divided by two against allocating half the mixture to each (no spatial information) and swapping the estimates. A win is strictly less error. Calculate mean error and fraction of wins over unordered pairs, omit each clip. Require mean error below both controls, over 60% wins against half allocation and an advantage in mean error against half under every omission and inverted polarity. Fewer than five clips: inconclusive. This tests transfer of a recording path, not independent whales in one deployment.

Teagan Smith's [Raven picks and WAVs](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs) from Paradise et al. and DSWP. SHA-256 of C-locale sha256sum *.wav *_selections.txt is 8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04.

This is a measurement audit at the Hear stage. No recipient, action, causal ordering or forecast horizon is assigned. No new encounter is reserved. A positive result alone cannot advance the progress bar.
