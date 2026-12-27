# Azores `sw17_196a` Third-Ocean Click-Level Buzz Sub-Phases (`S-AZORES-ECHO`)

- **Status:** **Inconclusive / Underpowered** (`N = 1` whale, `20` dives with pairs, `82` consecutive intra-dive buzz pairs). Pre-registered plan frozen at commit `9176bdc602` ([plan.md](../../experiments/azores-sw17-196a-click-subphases/plan.md)) before writing or running scoring code.
- **Branch:** [`research/azores-sw17-196a-click-subphases`](https://github.com/sliday/whales2human/tree/research/azores-sw17-196a-click-subphases) (owner `@sliday`, with Gemini).
- **Single-animal caveat:** All observations come from **one tagged sperm whale (`sw17_196a`)**. The `2,000`-draw `dive_no`-cluster bootstrap across `20` dives cannot estimate between-whale variance; no population-level replication is claimed. Single-whale foraging kinematics only — zero listener or communication claim. No discovery-table or progress-bar edit.

## Frozen Verdicts (Evaluated Unchanged)

| Test | Frozen Rule Outcome | Observed `MAIN` Estimate (`dive_no`-cluster 95% CI, `20`-fold `LOIO`) |
| --- | --- | --- |
| **A1 (`term_compartment`)** | **`AZORES_UNDERPOWERED_OR_NULL`** | `log1p_term → log_pause`: **`-0.6638`** `[-1.2500, +0.0563]`, `LOIO [-0.7607, -0.4072]`<br>`log1p_term → log_next_search`: **`-0.4732`** `[-1.2518, +0.3927]`, `LOIO [-0.7529, -0.1397]` |
| **A2 (`ramp_sign`)** | **`RAMP_NULL`** | `log1p_ramp → log_pause`: **`-0.1952`** `[-0.6878, +0.5860]`, `LOIO [-0.2736, -0.0755]`<br>`log1p_ramp → log_next_search`: **`+0.3028`** `[-0.9790, +1.1281]`, `LOIO [+0.0458, +0.5929]` |
| **A4 (`depth_gradient`)** | **`DEPTH_NULL`** | `depth_m → log_next_search`: **`-0.000813`** `[-0.0045, +0.0029]`, `LOIO [-0.0021, +0.0007]`<br>`depth_m → log_pause`: **`-0.0006`** `[-0.0037, +0.0023]`, `LOIO [-0.0012, -0.0000]` |

Every `MAIN` 95% cluster-bootstrap CI spans zero because `n = 82` across `20` dives is underpowered for a 6-predictor OLS model.

## Three-Ocean Comparison (Contextual, Not a Discovery Claim)

| Quantity | Norway [`S243C`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases) (`3,044` pairs, `28` deps) | Dominica [`S590Z`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (`3,442` pairs, `20` ind, `dive` FE) | Azores `sw17_196a` (`82` pairs, `N = 1` whale, `20` dives) |
| --- | --- | --- | --- |
| `log1p_term → log_pause` | `-0.0045` `[-0.0992, +0.0922]` | **`-0.7521`** `[-1.0382, -0.3549]` | `-0.6638` `[-1.2500, +0.0563]` (`dive` FE `-0.5895`) |
| `log1p_term → log_next_search` | **`-0.7063`** `[-0.9203, -0.4962]` (`dive` `-0.4571`) | `-0.1185` `[-0.3453, +0.0848]` | `-0.4732` `[-1.2518, +0.3927]` (`dive` FE `-0.2421`) |
| `log1p_ramp → log_pause` | **`+0.1192`** `[+0.0543, +0.2191]` | `+0.0365` (CI spans `0`) | `-0.1952` `[-0.6878, +0.5860]` |
| `log1p_ramp → log_next_search` | — | **`-0.1335`** `[-0.2401, -0.0495]` | `+0.3028` `[-0.9790, +1.1281]` |
| `depth_m → log_next_search` | **`-0.000691`** | **`-0.001162`** | `-0.000813` `[-0.0045, +0.0029]` |
| Duration carryover (`pooled → dive FE`) | `+0.1908 → -0.1432` | `+0.0325 → -0.0449` | **`+0.2388 [+0.0121, +0.4605] → -0.1676 [-0.4114, +0.0277]`** |

Although formal CIs span zero in Azores `sw17_196a`, point estimates and all `20/20` `LOIO` folds sit negative for both `log1p_term → log_pause` (`-0.6638`, closer to Dominica `-0.7521` and tightening to `-0.7843 [-1.4104, -0.0671]` at `T80`) and `log1p_term → log_next_search` (`-0.4732`, intermediate between Norway and Dominica; shrinks to `-0.2421` under `dive` FE while `log_pause` holds `-0.5895`). The `log1p_term → log_ttnb` total interval estimate is `-0.6223 [-1.3092, +0.1663]` (`LOIO [-0.8028, -0.3318]`). On the secondary descriptive check, within-dive FE flips total-duration carryover from **`+0.2388`** to **`-0.1676`** (`LOIO [-0.2430, -0.1284]`), echoing the same sign reversal observed in both Norway and Dominica.

See also [`research/cross-ocean-term-depth-interaction`](https://github.com/sliday/whales2human/tree/research/cross-ocean-term-depth-interaction), which falsified a simple raw-depth law between Dominica and Norway.

## Sample & Timing Distribution

- **Source:** [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) — Tønnesen, Oliveira, Johnson & Madsen (2020), *Biology Letters* (`10.1098/rsbl.2020.0134`), Dryad v1 (`10.5061/dryad.tqjq2bvwg`), CC0 1.0, Zenodo `3981161`. Zero shared encounters with Norway `S101B`/`S243C` or Dominica `S590Z`. Prior `S-AZORES-ECHO` work (`T-503`/`T-624`) examined echo-clock and echo-pace questions, not buzz sub-phases.
- **Counts:** `108` buzzes (`108/108` pass `>= 10` valid click intervals), `26` dives with buzzes (`dive_no` 1–27 excluding dive 16), **`82` consecutive intra-dive pairs across `20` dives** (`0` skipped for segmentation, missing `CLreg`, or non-positive gaps; `78` with `ttnb_s <= 600 s`, `4` with `ttnb_s > 600 s`). Pairs split `51` day / `31` night; `64/82` have finite `bottom_dist` (`43` `< 0.133 s` benthic, `21` `>= 0.133 s` off-bottom).
- **Distributions (`82` pairs):** `ramp_s` med `1.755` (`0.521–13.071 s`), `plat_s` med `3.642` (`1.399–80.834 s`), `term_s` med `0.767` (`0.000–19.438 s`), `next_search_s` med `122.295` (`3.233–853.052 s`), `ttnb_s` med `122.498` (`3.823–858.347 s`), `depth_m` med `593.372` (`43.670–676.401 m`), `n_intervals` med `277.0` (`77–2,730`), `n_prey_10s` med `2.0` (`0–40`).
- **Right-skewed pause:** `pause_s` is heavily right-skewed (`min 0.154 s`, `p10 0.158 s`, **`med 0.181 s`**, `p90 3.888 s`, `max 41.916 s`), meaning most post-buzz pauses are brief (`< 0.2 s`) while a small tail drives much of the variance in `log_pause` (`MAIN R² = 0.1117`; `log_next_search R² = 0.1754`; `log_ttnb R² = 0.1890`).

## Sensitivities & Descriptive Strata (`log1p_term`)

| Variant | `n` (`dives`) | `log_next_search` (`95% CI`) | `log_pause` (`95% CI`) | Notes |
| --- | --- | --- | --- | --- |
| `MAIN` | `82` (`20`) | `-0.4732 [-1.2518, +0.3927]` | `-0.6638 [-1.2500, +0.0563]` | `ramp`: `+0.3028` / `-0.1952`; `plat`: `+0.0511` / `-0.0220` |
| `S_CAP_600` | `78` (`20`) | `-0.5130 [-1.2851, +0.3129]` | `-0.6520 [-1.2885, +0.1345]` | `ttnb <= 600 s` |
| `S_DIVE_FE` | `82` (`20`) | `-0.2421 [-1.2940, +0.6269]` | `-0.5895 [-1.3536, +0.1264]` | Within-dive FE (`df = 56`); `pause` stays stronger |
| `S_DIVE_EQ` | `82` (`20`) | `-0.6637 [-1.4412, +0.3350]` | `-0.5110 [-1.1408, +0.2050]` | Equal weight per dive |
| `S_DIURNAL_CTRL` | `82` (`20`) | `-0.4595 [-1.2813, +0.4038]` | `-0.6730 [-1.2657, +0.0608]` | `is_night`: `-0.1479` / `+0.0981` |
| `S_PREY_CTRL` | `82` (`20`) | `-0.5978 [-1.4123, +0.2360]` | `-0.5447 [-1.1261, +0.1789]` | `log1p_prey10`: `-0.3447` / `+0.3298` |
| `S_BOTTOM_CTRL` | `64` (`20`) | `-0.3478 [-1.7205, +0.9302]` | `-0.1009 [-0.5276, +0.7749]` | `log1p_bottom_dist`: `-5.1894` / `-1.5482`; `pause` attenuates sharply on `n = 64` |
| `T60` (`frac = 0.60`) | `82` (`20`) | `-0.5402 [-1.3033, +0.3136]` | `-0.6614 [-1.2544, +0.0181]` | Threshold sensitivity |
| `T80` (`frac = 0.80`) | `82` (`20`) | `-0.4816 [-1.2292, +0.3640]` | **`-0.7843 [-1.4104, -0.0671]`** | Single sensitivity whose CI clears zero (not promoted above `MAIN`) |
| `S_UNSMOOTH` | `82` (`20`) | `-0.4885 [-1.2294, +0.3454]` | `-0.6656 [-1.2661, +0.0666]` | Raw instantaneous click rate |

**Descriptive strata (underpowered; context only):**
- `STRATA_BENTHIC` (`bottom_dist < 0.133 s`, `n = 43`, `16` dives): `search -1.7320 [-2.1800, +0.5487]`, `pause -0.0996 [-1.5372, +1.2148]`.
- `STRATA_OFFBOTTOM` (`bottom_dist >= 0.133 s`, `n = 21`, `11` dives): `search +0.6262 [-2.6299, +4.2185]`, `pause -0.6531 [-2.2031, +4.1971]`.
- `STRATA_DAY` (`n = 51`, `12` dives): `search +0.0435 [-1.1182, +0.9331]`, `pause -0.2730 [-0.9591, +1.4258]`.
- `STRATA_NIGHT` (`n = 31`, `8` dives): `search -0.7388 [-2.2540, +0.7259]`, `pause -0.8023 [-1.6253, +1.3022]`.

Note that `S_BOTTOM_CTRL` on the `64` pairs with finite seafloor echo attenuates `log1p_term → log_pause` from `-0.6638` to `-0.1009` (`LOIO [-0.2205, +0.2301]`), and the descriptive `STRATA_BENTHIC` vs `STRATA_OFFBOTTOM` split shows wide, overlapping intervals. Because seafloor distance is missing for `18/82` pairs and `N = 1`, this cannot distinguish benthic vs pelagic habitat effects.

## Reproduction & Independent Check

Pinned SHA-256 inputs (`sw17_196a_buzz.mat`, `sw17_196a_data.mat`, `sw17_196a_echo.mat`; downloaded MATLAB scripts never executed):

```sh
python3 -B experiments/azores-sw17-196a-click-subphases/test_score.py -v
python3 -B experiments/azores-sw17-196a-click-subphases/score.py --data-dir "$SW17_DIR" --out results.json
python3 -B experiments/azores-sw17-196a-click-subphases/check.py --data-dir "$SW17_DIR" --results results.json
```

Expected: `4/4 OK`, `PAIRS=82 DIVES=20 LE600=78`, and zero-import verifier `CHECK 10/10 MAX ABS DIFF: 0.000e+00` (`< 1e-12`). Full outputs are in [`results.json`](../../experiments/azores-sw17-196a-click-subphases/results.json).

## Strongest Limitation & Next Decisive Test

- **Strongest limitation:** `N = 1` whale (`82` pairs / `20` dives) leaves every frozen primary CI spanning zero and gives zero cross-individual variance; `pause_s` is strongly right-skewed (`med 0.181 s`, `max 41.916 s`) and `18/82` pairs lack `bottom_dist`.
- **Next decisive test:** Run the identical click-ICI sub-phase compartment model on an independent **multi-whale** archive with raw buzz click times, regular-click resumption times, and seafloor/prey context (e.g., `>= 10` individuals and `>= 500` intra-dive pairs) to test whether the Norway vs Dominica compartment split tracks individual/population foraging mode or prey ecology.
