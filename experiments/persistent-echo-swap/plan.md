# Can range motion distinguish two persistent prey-echo tracks from a swap?

2026-12-24 · @SeiOkami with OpenAI Codex · exploratory annotation audit

In one tagged sperm whale's sonar record, compare the native association of two potential-prey returns across two emissions with exchanging their second endpoints. If range motion constrains association, the native assignment should pass a conservative displacement envelope more often than the exchange. The rival is that both assignments are compatible with the same four returns. This is a retrospective check at the latest of the four reconstructed arrivals. Range lacks bearing, and the authors' trace construction may already favor smoothness. The diagnostic addresses identifiability under an assumed envelope. Perception, prey identity, a second animal and behavioral response are unobserved.

[#2398](https://github.com/DenisSergeevitch/whales2human/pull/2398) considers a label ending and another beginning alongside a persisting trace. Here both labels persist and the alternative exchanges their simultaneous later endpoints. [#2349](https://github.com/DenisSergeevitch/whales2human/pull/2349) reassigns emissions to test for surface aliases. Emissions stay fixed here. [#2451](https://github.com/DenisSergeevitch/whales2human/pull/2451) forecasts buzzes from closing speed. [#2309](https://github.com/DenisSergeevitch/whales2human/pull/2309) leaves unmarked clicks unresolved.

## Inputs and units

[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), Tønnesen, Oliveira, Johnson and Madsen (2020), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0 1.0. Verify SHA-256 before reading.

| File | Struct | SHA-256 |
| --- | --- | --- |
| `sw17_196a_data.mat` | `whale` | `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004` |
| `sw17_196a_dive.mat` | `diving` | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` |
| `sw17_196a_echo.mat` | `echo` | `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf` |

One tag deployment, Azores July 2017. All 27 dives share one encounter, including any midnight crossing. #444, #503, #624, #1906 and the studies above used these views. Pre-plan inspection checked schemas, clocks, and structural support (85 disjoint candidate pairs in 19 dives before return rules). The entire encounter is exploratory. No training, holdout or fitted parameters.

## Eligibility

Require 27 records per struct, sequential matching `dive_no` for `whale` and `echo`, matching `diving.name`, and identical strictly increasing finite `CLclean` series in both structs after dropping nonfinite entries, preserving order. Use source seconds without offsets. Retain dives with finite ordered metadata starts and ends, `depth_fs=25` and `abs(len(depth_data)-25*(dive_end-dive_start))<=1.00001`. Dive 27 is truncated. Depth is only a coverage check.

Use rows from native `echo.prey` cells, in row order, with columns 1–2 as emission tag time `u` and two-way delay `d`. Ignore empty or scalar-NaN placeholders. Count and skip malformed cells. Join each finite `u` to exactly one cleaned mark `t` within 1 ms inclusive. Count all mapped rows at an endpoint before screening delays. Take pairs of marks with `0.15<=t_right-t_left<=3` seconds. Require exact `CLreg` membership, exactly one row per each of the same two distinct cell IDs at both marks and adjacency of their rows within each cell. Require `u_right>u_left` in both cells. Both marks, their immediate cleaned successors and all arrivals must be inside the closed dive interval. Each arrival `u+d` requires finite positive `d` and must be strictly between `t+0.001` and `next_clean-0.001`. With nominal ranges below, require separation strictly greater than 2 m at both endpoints. Greedily keep disjoint closed emission windows ordered by right then left time. Pairs sharing an endpoint overlap. Report exclusions by stage and all retained cases privately.

## Comparisons and decision

Range `r=c*d/2`. At `c=1500 m/s`, an assignment passes if both links satisfy `abs(r_right-r_left)<=12*(t_right-t_left)+2 m`, with times in seconds. Match delays by cell ID for native and exchange right endpoints for swap. Apply the test without preferring either ID. The 12 m/s envelope allows substantial relative radial motion. The 2 m allowance covers a conservative two-ended 1 ms discrepancy in delay units and small clock effects. This is a stated plausibility model, not a measured speed limit. Repeat on fixed retained cases for every combination of `c` in {1480,1500,1520} and rate in {8,12,16} m/s. Report native-only, swap-only, both and neither, plus maximum link speed for each assignment and the subset where native reverses the range order (the swap preserves rank). Plant a right arrival at `t_right-0.002` on a copy and require rejection at the arrival gate. Separately replace both right ranges by `max(left ranges)+16*gap+3 m` and require both assignments to fail every envelope, bypassing the gates to test the inequality itself.

Report per-dive and pooled class rates. The primary contrast is native pass minus swap pass, averaged within dive then equally across dives. Report deletion range and 2.5th/97.5th percentiles of 10,000 same-size bootstrap samples of dive contrasts, drawing with replacement (NumPy `default_rng(624)`, dives in ascending order, linear quantiles). Require 40 retained scenes across eight dives. Support requires native admissibility at least 80% and gain at least 0.20 on equal-dive rates, a positive bootstrap lower limit and every deletion positive. Otherwise the test is unresolved, with the four classes preserved. Each both-pass case witnesses ambiguity under the stated bound, even if the aggregate favors native. No population inference.

Run `python -I -X utf8 experiments/persistent-echo-swap/run.py INPUT_DIR` and independently `python -I -X utf8 experiments/persistent-echo-swap/check.py INPUT_DIR` with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. Reconstruct joins and the four decision classes separately. Publish code and aggregate summaries only.
