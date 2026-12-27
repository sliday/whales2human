# Project CETI 2024 Out-of-Decade Carryover Collapse, Ramp Compartment & 3-D Path Decomposition (`S590Z`)

- **Status:** Pre-registered out-of-decade test on the independent 2024 Project CETI Dominica cohort (`ceti2024_buzz_features.csv`, **`0/336`** overlap with 2014–2018 DSWP `buzz_events.csv`). Frozen plan commit: `a5c8386f51` ([plan.md](../../experiments/ceti2024-buzz-carryover-and-ramp/plan.md)).
- **Branch:** [`research/ceti2024-buzz-carryover-and-ramp`](https://github.com/sliday/whales2human/tree/research/ceti2024-buzz-carryover-and-ramp) (owner `@sliday`, with Gemini).
- **Scope:** Single-whale foraging kinematics only — zero listener or communication claim. No discovery-table or progress-bar edit. Prior work on `ceti2024_buzz_features.csv` includes [`T-1939`](next-buzz.md) (`@aklto`, `median_click_rate_hz → total wait`), [`T-600` follow-up](../failed/ramp-direction.md) (`@SeiOkami`, `ramp → vertical direction flip`), and [`T-1176`](../failed/last-buzz.md) (`@aklto`, last buzz of dive).

## Frozen Verdicts (Evaluated Unchanged)

| Test | Frozen Verdict | Observed Estimate (`unit_eq`, `unit_id`-cluster 95% CI, `LOUO`) |
| --- | --- | --- |
| **C1 (`carryover_collapse`, `ok_all` `n = 312`, `12` units, `23` dives)** | **`CARRYOVER_PERSISTS_OR_MIXED`** | Controlled `z_log_dur_k`: `pooled +0.2479 [+0.0087, +0.4434]` → `unit` FE `+0.1545 [-0.0956, +0.3540]` → **`dive` FE `+0.1409 [-0.1187, +0.3492]`** (`LOUO [+0.0443, +0.1969]`; `43%` attenuation, stays positive). |
| **C2 (`ramp_compartment`, `ok_kin` `n = 212`, `9` units, `18` dives, `dive` FE)** | **`RAMP_NULL`** | `log1p_ramp → log_next_search`: **`-0.0469 [-0.2837, +0.1706]`** (`LOUO [-0.1152, +0.0211]`)<br>`log1p_ramp → log_pause`: **`-0.2322 [-0.6137, +0.0102]`** (`LOUO [-0.3223, -0.1431]`, all `9/9` units negative). |
| **C3 (`depth_gradient`, `ok_kin` `n = 212`, `9` units, `18` dives, `dive` FE)** | **`DEPTH_NULL`** | `depth_mean_m → log_next_search`: **`-0.002242 [-0.0034, +0.0000]`** (`LOUO [-0.0028, -0.0016]`, hairline upper CI at `0.0000`). |

## Key Insights Across Four Independent Collections

| Quantity | Norway [`S243C`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases) (`3,044` pairs, `28` deps) | Dominica 2014–18 [`S590Z`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (`3,442` pairs, `20` ind) | Azores [`sw17_196a`](https://github.com/sliday/whales2human/tree/research/azores-sw17-196a-click-subphases) (`82` pairs, `N = 1`) | CETI 2024 `S590Z` (`212`/`312` pairs, `9`/`12` units) |
| --- | --- | --- | --- | --- |
| Duration carryover (`pooled → dive FE`, controlled) | `+0.1908 → -0.1432` | `+0.0325 → -0.0449` | `+0.2388 → -0.1676` | **`+0.2479 → +0.1409`** *(breaks 3-for-3 negative flip; bivariate vanishes: `+0.1441 → -0.0087`)* |
| `log1p_ramp → log_pause` | **`+0.1192`** `[+0.0543, +0.2191]` | `+0.0365` (CI spans `0`) | `-0.1952` `[-0.6878, +0.5860]` | `-0.2322` `[-0.6137, +0.0102]` *(clears `0` in `S_UNWEIGHTED`/`S_DIVE_EQ`/`S_MOVE_CTRL`; never positive)* |
| `log1p_ramp → log_next_search` | — | **`-0.1335`** `[-0.2401, -0.0495]` | `+0.3028` `[-0.9790, +1.1281]` | `-0.0469` `[-0.2837, +0.1706]` |
| `depth_m → log_next_search` | **`-0.000691`** | **`-0.001162`** | `-0.000813` `[-0.0045, +0.0029]` | **`-0.002242`** `[-0.0034, +0.0000]` *(4-for-4 negative; clears `0` in 4 sensitivities)* |

1. **Controlled vs bivariate carryover explains the broken flip:** Under `CARRYOVER_BIV` (zero click-rate controls), pure lag-1 duration autocorrelation vanishes from **`+0.1441 [+0.0113, +0.2325]`** (`pooled`) to **`+0.0144 [-0.1072, +0.1345]`** (`unit` FE) and **`-0.0087 [-0.1437, +0.1204]`** (`dive` FE, `LOUO [-0.0526, +0.0170]`). Conditioning on `[log_mrate, log_xrate]` (collinear with duration) leaves a residual positive slope (`+0.1409`; `+0.2439` with `depth_mean_m` on `ok_kin`), breaking the 3-for-3 negative flip reported previously.
2. **Depth gradient is negative in all four collections:** `depth_mean_m → log_next_search` clears zero in `UNIT_FE` (`-0.00227 [-0.00312, -0.00056]`), `S_UNWEIGHTED` (`-0.00258 [-0.00346, -0.00005]`), `S_DIVE_EQ` (`-0.00259 [-0.00365, -0.00008]`), and `S_START_TO_START` (`-0.00251 [-0.00380, -0.00017]`). On `log_pause`, depth is null (`+0.0013 [-0.0022, +0.0046]`).
3. **Ramp does not match Norway:** Every Dominica 2024 specification with kinematics shows a negative point estimate for `log1p_ramp → log_pause` (reaching `-0.2074 [-0.5227, -0.0745]` unweighted, `-0.2281 [-0.6252, -0.0305]` `dive_eq`, and `-0.3910 [-0.8114, -0.0322]` with movement controls), directly opposite Norway (`+0.1192`). Note `ceti2024_buzz_features.csv` does not separate `plateau` from `terminal` duration; pooled `log1p_post_ramp` is positive on both `log_next_search` (`+0.3790 [-0.1571, +0.8998]`) and `log_pause` (`+0.2530 [-0.5376, +1.3735]`), consistent with plateau-dominated variance seen in DSWP 2014–18.

## C4 — Descriptive 3-D Path vs Implied Speed Decomposition (`n = 137`, `5` units, `12` dives)

*Caveat: only `5` units (`U009–U013`) carry `path_to_next_buzz_m`, so this decomposition is descriptive/exploratory.*

Because `log_path = log_next_search + log_implied_speed`, regression slopes decompose additively:

| Model (`dive` FE, `unit_eq`) | `R²` | `depth_mean_m` (`95% CI`) | `log1p_post_ramp` (`95% CI`) | `log1p_ramp` (`95% CI`) |
| --- | --- | --- | --- | --- |
| `log_next_search` (time, s) | `0.177` | **`-0.00313 [-0.00414, -0.00207]`** | **`+0.4474 [+0.1307, +1.3879]`** | `-0.1597 [-0.4750, +0.1069]` |
| `log_path` (3-D distance, m) | `0.160` | **`-0.00285 [-0.00381, -0.00175]`** (`91.1%`) | **`+0.3849 [+0.0649, +1.1858]`** (`86.0%`) | `-0.1404 [-0.3785, +0.0820]` |
| `log_implied_speed` (m/s) | `0.111` | `+0.00028 [-0.00016, +0.00108]` (`8.9%`) | `-0.0625 [-0.2875, +0.0624]` (`14.0%`) | `+0.0193 [-0.0424, +0.1541]` |

(`unit` FE mirrors this: `depth_mean_m` `log_path -0.00267 [-0.00365, -0.00219]` vs `log_implied_speed +0.00012 [-0.00028, +0.00108]`.) In this subset, deeper buzzes and shorter `post_ramp` durations correspond to shorter **3-D inter-buzz travel distance** rather than faster swim speed — consistent with denser prey spacing at depth.

## Sample, Source & Sensitivities

- **Source:** [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026), v1.0.0 (`8ae26d8`), CC BY 4.0, Dominica Sperm Whale Project & Project CETI (`ceti2024_buzz_features.csv`, SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27`).
- **Counts:** `336` rows (`24` last-in-dive rows excluded), **`ok_all = 312`** (`12` units, `23` dives; `0` rows `ttnb > 600 s`, `0` negative `post_ramp_s`), **`ok_kin = 212`** (`9` units, `18` dives), **`ok_path = 137`** (`5` units, `12` dives). `S_START_TO_START` retains all `312` / `212` rows with identical qualitative findings.
- **Distributions (`ok_all`):** `ramp_s` med `2.350` (`0.350–12.650 s`), `post_ramp_s` med `2.631` (`1.142–29.895 s`), `dur_s` med `5.195` (`1.692–36.095 s`), `pause_s` med `3.851` (`0.284–12.048 s`), `next_search_s` med `93.020` (`7.880–578.571 s`), `depth_mean_m` med `665.388` (`444.719–949.908 m`), `path_m` med `110.676` (`24.280–650.627 m`).
- **Key sensitivities:**
  - `CARRYOVER_BIV`: `pooled +0.1441 [+0.0113, +0.2325]` → `unit` FE `+0.0144 [-0.1072, +0.1345]` → `dive` FE `-0.0087 [-0.1437, +0.1204]`.
  - `CARRYOVER_KIN` (`+ depth_mean_m`, `n = 212`): `pooled +0.2956 [+0.0811, +0.4541]` → `dive` FE `+0.2439 [-0.0545, +0.4537]`.
  - `UNIT_FE`: `ramp → search -0.0396`, `ramp → pause -0.2018`, `depth → search -0.00227 [-0.00312, -0.00056]`.
  - `S_ALL_NO_DEPTH` (`n = 312`, `12` units, `23` dives): `ramp → search +0.1222 [-0.0554, +0.2909]`, `ramp → pause -0.1466 [-0.4936, +0.1180]`.
  - `S_MOVE_CTRL` (`+ speed_3d, vspd, roll`): `ramp → pause -0.3910 [-0.8114, -0.0322]`, `depth → search -0.00212 [-0.00312, +0.00010]`.
  - `S_START_TO_START` (`n = 212`): `ramp → search -0.0994`, `depth → search -0.00251 [-0.00380, -0.00017]`.

## Reproduction & Next Decisive Test

```sh
python3 -B experiments/ceti2024-buzz-carryover-and-ramp/test_score.py -v
python3 -B experiments/ceti2024-buzz-carryover-and-ramp/score.py --ceti-csv "$CETI2024_CSV" --out results.json
python3 -B experiments/ceti2024-buzz-carryover-and-ramp/check.py --ceti-csv "$CETI2024_CSV" --results results.json
```

Expected: `4/4 OK`, `OK_ALL=312 (12u/23d) OK_KIN=212 (9u/18d) OK_PATH=137 (5u/12d)`, and zero-import verifier `CHECK 10/10 MAX ABS DIFF: 0.000e+00`. Full outputs are in [`results.json`](../../experiments/ceti2024-buzz-carryover-and-ramp/results.json).

**Next decisive test:** Run the pre-registered 3-D path vs implied speed decomposition (`log_path` vs `log_implied_speed`) on the larger `20`-individual DSWP 2014–18 `S590Z` `trajectories/*.npz` release (or Norway dead-reckoned tracks) to confirm whether the `~91%` distance / `~9%` speed split replicates beyond `5` CETI 2024 units — and separates `plateau` from `terminal` distance effects.
