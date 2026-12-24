# Plan · Stereo pulse shape versus amplitude-matched unlabeled peaks

**[NEW] · exploratory audit · 2026-12-23 · @SeiOkami with Codex**

## Question and distinction

On one already-used S07 stereo deployment, do S19A-marked click candidates have stronger normalized inter-channel waveform agreement than same-file, amplitude-matched unlabeled transient candidates? A positive result supports only a within-archive quality-control association. It cannot show which whale made a sound, what another whale heard, or independent biological evidence.

The strongest rival is that paired channels share tag vibration, propagation and reflections, while the same peak-selection procedure enriches both groups for loud events. Unlabeled candidates may include real clicks omitted by annotation. Therefore decoys are not verified non-clicks, and the comparison cannot estimate false-positive or missed-click rates.

## Prior use and novelty

All results are exploratory and reuse one spent date. #83 documents exact overlapping stereo audio among S07 clips. #914/#737 estimated channel delay to assess whether role-labeled overlapping calls could be from separate sources; #677 tested changes in inter-channel level. Slot #42 tests bandwise stability of ending-profile lags. Existing `stereo-bands` applies a correlation quality cutoff and varies spectral weights; `trio-replies` uses two-channel pulse agreement when matching annotated sequences. This test instead compares pulse-shape agreement between marked and unlabelled, peak-amplitude-matched candidate windows, and makes no role or source assignment. It uses no sum-energy outcome or feature from #1881.

## Inputs, mapping, rights and scope

Use S07 WhAM stereo WAVs from Paradise et al., release `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be` (CC BY 4.0): clips 1204–1422 excluding 1390, all on sw061b, 2015-03-02. Use S19A at the pinned SHA-256 recorded in `experiments/stereo-caller-label.sha256`, lines 2–219 only. The S07 files have been hash-verified against that manifest; the shared S19A CSV has the same manifest hash. This is a reanalysis of one already-used deployment, not a new group or replication. Do not redistribute audio or source rows.

Join the 218 rows to files as in #748: sort rows by first appearance of REC, numeric Whale, then source line; assign ascending S07 file IDs, skipping 1390. Require each WAV length minus 1.000000 s to equal S19A Duration within 2 samples at 120 kHz; abort on any mismatch. Reconstruct each row's annotated click times as 0.5 s plus cumulative ICI values. Annotated clicks within ±3 ms of any other train's mark are ambiguous and excluded.

## Frozen measurement

Read signed 16-bit, two-channel, 120-kHz PCM. Filter each channel with a fourth-order 2–45-kHz Butterworth bandpass, forward then backward. A marked candidate is the earliest maximum of `abs(ch0)+abs(ch1)` within ±2 ms of the reconstructed mark. Exclude a candidate if a raw sample within ±0.5 ms reaches 0.999 full scale or if a 1-ms measurement window touches a file edge.

Unlabeled candidates are local maxima of the same filtered joint-absolute-amplitude trace, at least 2 ms apart, at least 3 ms from every reconstructed annotated click, and with a valid 1-ms window. For each marked candidate, choose without replacement one unlabeled peak in the same file whose joint peak amplitude is within 3 dB; minimize absolute dB difference, then time distance from the marked event, then earlier sample. A marked peak or decoy without a partner is excluded and counted. This conditions both classes on detected peak amplitude; because decoys can be unannotated true clicks, they remain a contaminated comparison set.

For each window use 1-ms Hann tapering and calculate mean-centered, normalized absolute cross-correlation between channels, maximized over ±40 µs with 32× zero-padded interpolation. The paired score is marked minus decoy correlation. Find exact-overlap components among included WAVs using the #83 rule: link files sharing at least 6,000 consecutive identical stereo PCM frames; connected links form one component. A component's score is its median paired score; each component receives one vote regardless of its clip or click count.

## Decision, uncertainty and failure

Report every exclusion count, all component scores, the median score, number of positive/tied/negative components, and the exact one-sided sign-test probability for positive versus nonpositive component scores (ties count as nonpositive). Support a marked-click enrichment only if at least 100 click-decoy pairs across at least 20 overlap components remain, the median score is positive, and the exact p-value is ≤0.05. With adequate coverage, failure of either score condition rejects this narrow enrichment prediction for these clips. Below either coverage floor the result is inconclusive. No result generalizes beyond this one deployment or validates source identity, absence, direct arrivals or reception.

## Replay and independent check

After the plan commit, implement small self-tested scripts with no input edits. From the checkout, with `D` holding `S07/1204.wav` etc. and `S19A/dswp-2014-2016-retagged-maor-2025.csv`, run:

```sh
python -I experiments/s07_pulse_shape.py D --details > D/result.txt
python -I experiments/s07_pulse_shape_check.py D D/result.txt
```

The checker must independently parse and remap the rows, reconstruct every candidate and paired decoy, recompute each per-window correlation and reproduce every component score and the exact sign-test probability. Report any disagreements; do not tune thresholds after inspecting the scores.

## Post-review replay clarification · 2026-12-23

The replay starts at 0.5 s in each WAV and reads up to `nClicks − 1` ICIs in order, stopping at the first nonpositive or missing ICI. Positive sub-sample gaps remain in the sequence. Each reconstructed mark is counted separately, even when another mark from the same train rounds to the same sample. The 218 rows sum to 1,321 in `nClicks`. Stopping at the first nonpositive ICI skips 11 positions across three rows, leaving 1,310 marks at 1,303 distinct `(WAV, sample)` locations.

The ±3 ms ambiguity screen compares marks from different trains mapped to the same WAV. The mapping assigns one train per WAV, so the screen excludes zero marks. For decoy eligibility, the replay rounds every reconstructed mark in that WAV to a sample at 120 kHz, including marks whose candidate windows fail screening or go unmatched. It excludes decoy peaks strictly less than 360 samples from any of those marks. Other trains on the shared recording clock fall outside this same-WAV rule. [Review #2001](https://github.com/DenisSergeevitch/whales2human/pull/2001#pullrequestreview-6479917688).
