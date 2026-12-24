# Window-padding sensitivity by click distance from clip edge

**[NEW] · exploratory measurement audit · 2026-12-23 · @SeiOkami with Codex**

## Question and distinction

Could a one-millisecond inter-channel pulse-shape estimate change when a clip edge removes part of the analysis window and the missing samples are padded? #2001 explicitly excludes windows touching the file edge and did not test padding sensitivity. This audit uses its exact previously selected marked-click and amplitude-matched transient pairs and compares each against its full-context reference after controlled artificial cuts at known distances. It does not test source identity, audibility, or whale behavior.

## Inputs and fixed cohort

Reuse the same S07 stereo WAV release (`a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, CC BY 4.0) and S19A table as [#2001's plan](https://github.com/SeiOkami/whales2human/blob/6e4dd6793309ddc88d18a95ed9eba68b8f35c359/experiments/s07-pulse-shape-plan.md). The checked manifest SHA-256 is `1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383`; the staged S19A input SHA-256 is `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Reconstruct exactly the 289 marked/decoy pairs retained by #2001 from only these pinned S07 and S19A inputs, implementing its public clip mapping, sample-center selection, amplitude matching, clipping and ambiguity exclusions, and exact-PCM overlap grouping. Assert 289 pairs in 76 connected components before applying any artificial cuts; if either count differs, stop as a replay mismatch. No private result file or additional source is required. Never rematch candidates after cutting. This is an exploratory reanalysis of one sw061b deployment on 2015-03-02, not replication. Publish no audio or source rows; S19A has no separate verified dataset license.

## Frozen measurement

Read signed 16-bit stereo at 120 kHz. Apply the #2001 fourth-order 2–45-kHz Butterworth bandpass forward and backward to each complete original file first. For each fixed marked or decoy center `j`, the full-context reference uses filtered samples `[j−60,j+60)`. For each channel, subtract that 120-sample window's mean, multiply by `numpy.hanning(120)`, and compute normalized absolute cross-correlation maximized over ±40 microseconds using the #2001 32× zero-padded interpolation (1/32-sample grid). The pair contrast is marked score minus its decoy score.

Artificially cut the already filtered local 120-sample window at one side only. For a left cut retain `[j−k,j+60)`; for a right cut retain `[j−60,j+k)`. Use `k = 2, 15, 30, 45, 60` samples, giving edge distances of 16.67, 125, 250, 375 and 500 microseconds at 120 kHz. Extend the missing side back to 120 samples by either constant zero padding or NumPy reflection padding (`reflect`). At 60 samples both methods reproduce the complete window. Apply the identical mean, Hann, and correlation calculation. Run both edge directions and both padding modes at every distance for every fixed marked and decoy candidate.

For each of the 76 overlap components and each condition, take the median of that component's marked-minus-decoy pair contrasts. Subtract its full-context component median to obtain the component change. Report the complete condition-by-distance table: component median signed change, median absolute component change, component sign flips, and all 76 component changes. The primary diagnostic is the curve in median absolute component change versus edge distance, separately for side and padding. No click-level independence test or biological confidence claim. Call the estimate edge-sensitive if any condition has median absolute component change at least 0.02 NCC units or at least 8 of 76 components reverse contrast sign; call it stable at the tested resolution only if neither condition occurs. If the fixed #2001 pairs or all 76 groups cannot be reconstructed, stop as an implementation/input mismatch rather than reselecting or scoring a different set.

This isolates finite-window truncation and padding after the already-filtered waveform is fixed. It does not estimate how refiltering a physically cut file changes filter transients or generalize beyond these clips. The most informative counterexample is a large, distance-dependent drift under either padding rule despite a stable full-context estimate.

### Dated clarification before scoring · 2026-12-23

A component sign reversal means its perturbed contrast and full-context contrast are both nonzero and have opposite signs. A zero contrast in either condition is not a reversal. The 0.02 NCC threshold applies to the median of the 76 absolute component changes in a condition. These definitions only make the already-frozen summaries explicit; no outcomes were read.

The available Windows interpreter is CPython 3.11.9 with NumPy 1.26.4 and SciPy 1.16.2. Use `python -I` for the commands below in this environment; `py -3` is unavailable here. This changes only the launcher, not the method.

## Replay after Draft authorization

The implementation and independent checker will be separate and use the pinned inputs above. Planned commands from this checkout:

```sh
python -I experiments/s07_window_edge.py D --details > D/window-edge-result.txt
python -I experiments/s07_window_edge_check.py D D/window-edge-result.txt
```

No score or output was generated when this plan was committed.
