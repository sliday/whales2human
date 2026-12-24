# T-1793 · Does nose pitch explain changes in bottom echo range?

2026-12-23 · @SeiOkami with OpenAI Codex · exploratory plan

[T-1793](../../theories/current/click-stroke.md) found that click gaps vary with nose pitch in this whale. The derived floor-distance series barely changed. Test a prerequisite of the proposed aiming mechanism using two native returns in each bottom track. When the nose points farther down, the beam axis intersects a flat floor at a shorter range. A near-vertical reflection from the same local floor should follow pressure depth alone. [#2279](https://github.com/DenisSergeevitch/whales2human/pull/2279) used the same bottom marks to compare adjacent click gaps and return chronology. Here the outcome is the second marked range. [#2349](https://github.com/DenisSergeevitch/whales2human/pull/2349) tested surface-path aliasing of prey tracks. [T-503](../../theories/failed/echo-clock.md) documents the pressure-clock uncertainty.

## Inputs and coverage

S744A and S-AZORES-ECHO in [SOURCES.md](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure). Credit Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen, [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.1098/rsbl.2020.0134), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg), [archive copy](https://zenodo.org/records/3981161), CC0 1.0. Verify SHA-256 before loading.

| File | SHA-256 |
| --- | --- |
| sw17_196a_data.mat | 8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004 |
| sw17_196a_dive.mat | 64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6 |
| sw17_196a_echo.mat | e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf |

One nose-tagged whale, sw17_196a, Azores, July 2017. The three views and all 27 dives are one previously studied encounter. No train/test split, holdout or parameter fitting. Before freezing, hash, shape, clock-list and sensor eligibility checks found 2,411 bottom cells in 25 dives and 131 angle-eligible cells at all clock offsets before click joins and overlap removal. No range comparison run. Keep inputs and complete case rows private.

1. Require 27 records in each of `whale`, `diving` and `echo` in file order, sequential one-based acoustic `dive_no`, matching deployment name and identical flattened `CLclean` arrays per dive, treating corresponding NaNs as equal. Abort on manifest or identity mismatch. For movement require equal depth and pitch lengths, `depth_fs=25`, and depth length within 1.00001 samples of `25*(dive_end−dive_start)`; count and exclude incompatible dives.
2. Count empty and NaN bottom fields as missing. For each other `echo.bottom` cell require at least two rows and three columns. Use its first and last original rows' first two columns, outgoing tag click time `t` and round-trip delay `τ` in seconds. Require finite endpoints and positive delays, exactly one finite cleaned emission within inclusive 1 ms of each `t`, and distinct matched emissions in order. Require `0.5 ≤ t2−t1 ≤ 8` s and `t1+τ1 < t2+τ2`. Retain original times. No interpolation of returns.
3. At each emission interpolate positive-down pressure depth `z` and signed pitch in degrees `p` linearly at `t+s` on the grid `dive_start+n/25`, zero-based `n`. Require finite supporting samples, `−85 ≤ p ≤ −12` and `|p2−p1| ≥ 4°` on every clock `s∈{−2,−0.04,0,0.04,2}` s. Unshifted is primary. Require positive later clearance under both floor anchors below at every offset and sound speed. On these common rows, sort per dive by `(t2+τ2, t1, source-cell ordinal)`; greedily retain the first interval, then each whose `t1` exceeds the previous retained end by more than 2 ms. Drop dives with fewer than two retained tracks. Require at least 60 tracks and six dives after exclusions.

## Paired comparison

Use `r=cτ/2` in metres, primary `c=1500 m/s`, sensitivities 1480 and 1530 crossed with all offsets. For `a_i=sin(−p_i·π/180)` and `d=z1−z2`, compare these predictions for `r2`:

- Beam axis `A=(r1·a1+d)/a2`.
- Vertical floor `N=r1+d`.
- Fixed range `C=r1`.
- Reversed pitch ratio `M=(r1·a1+d)·a2/a1²`, which retains the depth term and reverses the angular multiplier relative to holding pitch at `p1`.

The clearance checks are `r1·a1+d>0` and `r1+d>0`. Each outcome is observed at `t2+τ2`. The issue is retrospective at the second emission, conditional on both marks being present and their track credit. No prospective detection or gap timing is tested. Treat the tag as co-located with the emitter and use emission depth to approximate both legs. Unmeasured horizontal movement, terrain slope, broad-beam or multipath returns, tag angle and annotation selection may break either ideal geometry.

Report absolute error per model, initially averaged within dive then equally across dives. Define gains as each rival's error minus the beam error. Report case errors, exclusion counts, per-dive gains, pooled and pitch-up/down (sign of `p2−p1` at zero clock) summaries, and recompute gains dropping each dive. For each primary gain and their joint minimum, report 2.5th/97.5th percentiles (linear) from 1,999 resamples of dive means, drawing the original number of dives with replacement via NumPy PCG64 seed 1793 using common draws. These describe within-deployment variation.

Support the beam-axis model if all three primary gains are at least 3 m, the joint lower bound exceeds zero, and all three gains stay positive at every clock/speed and every primary dive deletion. With adequate coverage, favor vertical over beam if the upper bound of its gain is below zero and its gain stays negative under all the same sensitivity checks. Otherwise report unresolved. Either result concerns these marked paths. It cannot determine why the whale adjusted click timing or what it heard.

## Replay

Python 3.11.9, NumPy 1.26.4, SciPy 1.16.2. Set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to 1. The independent checker reconstructs the common panel and decisions directly from the pinned inputs with a scalar join, interpolation and geometry calculation.

```sh
python -I -X utf8 experiments/bottom-beam-path/run.py INPUT_DIR --cases PRIVATE_TSV
python -I -X utf8 experiments/bottom-beam-path/check.py INPUT_DIR
```
