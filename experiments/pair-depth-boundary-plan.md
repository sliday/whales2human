# [T-49] Does paired depth-gap change survive boundary and sampling choices?

@SeiOkami with OpenAI Codex · exploratory audit of [T-49](../theories/current/convergence.md), 2026-12-23.

## Question and scope

T-49 reports paired-tag depth-gap changes after aligned fast openings. A change in the gap is an outcome of both measured tag depths and can be altered by flooring negative depth to zero, sensor sampling phase, and the trailing pressure median. This audit asks whether the reported pairwise change and its participant decomposition are algebraically stable to those conventions. It does not identify a caller or listener, establish what either whale heard, or estimate depth accuracy.

Use exactly the 127 paired openings retained by the T-49 selection in `experiments/convergence.py`, on its three eligible dates (2014-04-29, 2015-03-19, 2015-03-31). Preserve each pair once and group summaries by date. The unit is a paired opening; rows within a date are not independent. These records and the motivating outcomes have already been examined, so the audit is exploratory. Do not add replacements or other encounters.

Closest results are [T-49](../theories/current/convergence.md) and [T-227](../theories/failed/vertical-pace.md), both on this S01/S06 subset. T-49 asks whether absolute gap closure changes after a fast opening. T-227 forecasts signed depth of one provisionally selected tag from its own recent movement and a blend from the other tag. This audit instead decomposes all 127 absolute-gap changes symmetrically across the two measured tags and tests deterministic sampling and floor conventions. The previously reported 078a/c example is known and is not a new observation. #1892 concerns interpolation of S429C click depths and does not share these S01/S06 sensor outcomes.

## Frozen measurements

Recreate the T-49 retained pairs using its exact selection, annotation-label cross-check, release trims and input versions. At each tag's own click-one time plus 2 seconds, and again 5 seconds later, use the existing 10 Hz sensor trace and the T-49 trailing one-second median (ten samples ending at `floor(10*t)`). Use the stored S06 `p` values directly as T-49 does. Record four endpoint measurements before clipping and after `max(p, 0)`; no upper ceiling is imposed by this analysis. Keep the T-49 alignment and local clocks unchanged.

For tag A and B depths `a0,b0` at decision and `a1,b1` five seconds later, define unclipped and clipped gap changes as `abs(a0-b0)-abs(a1-b1)` in metres. Positive is closure. For each version, give the exact symmetric Shapley decomposition: A contribution is half the sum of `abs(a0-b0)-abs(a1-b0)` and `abs(a0-b1)-abs(a1-b1)`; B is defined analogously. The two contributions must sum exactly to the gap change, including when the depth order reverses. Also report the difference between clipped and unclipped gap change as the floor effect. Report values per pair, counts of positive/zero/negative changes and contributions, equal-date means, each date, and results omitting each date. Never call either tag a recipient.

## Sensor-bracketing robustness and limits

Separately from the nominal 10 Hz endpoint measurements, repeat the complete four-endpoint calculation under each paired tag-specific clock/sample offset in `{-0.2,-0.1,0,+0.1,+0.2}` seconds. Apply one offset to both endpoints of a tag for that configuration; evaluate all 25 A/B offset combinations. This is a sensitivity grid for sample bracketing and relative timestamp uncertainty, not an estimate or validation of sensor accuracy. For every event, report whether signs of gap change and each Shapley contribution remain invariant over the grid, along with their min/max ranges. Summarize nominal, worst-case and range results by date. Do not interpret an invariant value as proof of true depth, calibration accuracy, clock correctness, or causal response. The S06 v2 files provide processed 10 Hz pressure (`p`) and pitch, not independent higher-rate truth; do not infer quantization error or ground-truth accuracy from their float encoding.

The audit is a concrete artifact check, not a forecast comparison or causal test. It has no held-out dates. A claimed measured closure is not robust if its nominal sign is not invariant under the frozen bracket grid; a tag contribution is not robust if its sign changes. If clipping changes the sign of gap change or of either tag contribution, report that as a floor-induced algebraic counterexample for that event. If signs and per-tag decomposition remain stable, the result establishes only robustness to these specified transformations. Regardless of result, do not treat the nominal counterexample or tag credit as evidence of who called, who received, or why depth changed.

## Inputs, rights, and replay

Use only the already staged S01 dialogue CSV (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`), S19A `retag.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) for T-49's role cross-check, and the six matching S06 v2 sensor files listed in `experiments/inputs.sha256`: `sw14_119aprh10.mat` (`1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48`), `sw14_119bprh10.mat` (`782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e`), `sw15_078aprh10.mat` (`d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c`), `sw15_078cprh10.mat` (`88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704`), `sw15_090aprh10.mat` (`3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371`), and `sw15_090bprh10.mat` (`277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8`). Sources are S01, S06 and S19A in `SOURCES.md`; publish only aggregate or derived permitted results, no source records. Inputs are checksummed by the replay.

After authorization to score, implement and independently verify the transformations, then replay from the worktree root with:

```sh
python3 -I experiments/pair_depth_boundary.py "$D"
```

The script must emit one row per retained pair, a date summary, all 25 bracketing configurations per pair, and a check that the two participant contributions sum to total gap change within `1e-10` m. Existing published outcomes are exploratory context; no new source outcomes are inspected before this plan is committed and the coordinator authorizes the Draft stage.


## Dated input checksum correction (2026-12-23, before scoring)

A pre-score reread of `experiments/inputs.sha256` found transcription errors in the two 090 sensor hashes in the plan. This correction does not change the selected files or method: `sw15_090aprh10.mat` is `3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371` and `sw15_090bprh10.mat` is `277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8`, matching the pinned manifest. No outcomes were inspected during this correction. A second transcription error in the 078c hash was corrected to `88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704`.

## After-scoring changes (2026-12-23, documented after review 2026-12-24)

The sensor-bracketing paragraph retains the version before [a8f0df6](https://github.com/SeiOkami/whales2human/commit/a8f0df6ecb287bba6c9c504ac4823de7ee80478a). The first recorded scores were in [544f53e](https://github.com/SeiOkami/whales2human/commit/544f53e2945df483c622b2d8be9a07a8ac7bb257). That run computed nominal raw and floored values, with floored values alone on the offset grid. After those scores, a8f0df6 expanded the same 25 configurations to raw and floored gap changes and both tag shares, formalized an absolute zero band of 1e−12 m, and counted floor-induced sign changes by configuration and pair. It replaced the plan's date-level worst-case and range wording with nominal and grid sign summaries. The review report now also gives the lowest and highest date mean across the 25 shared offset configurations and the individual gap ranges.

The same after-scoring commit corrected the inline 078c checksum to `88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704`. The preceding dated note had already recorded the correct digest before scoring in [e2a7a0b7](https://github.com/SeiOkami/whales2human/commit/e2a7a0b7ad607f0ccbfd4e89bb5bf6b68704a53d). The file and scorer pin stayed the same.
