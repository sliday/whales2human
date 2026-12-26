# Do Short- vs. Long-Gap Dominica Feeding Buzzes Explain `LONG_LESS_GLIDE` (`S590Z`)?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/s590z-buzz-braking-regimes`
**Stage:** Stage 3 (within-whale foraging kinematics; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/s590z-buzz-braking-regimes/plan.md) (commit `eda75cec3`, before any scoring)
**Verdicts:** **`BUZZ_REGIME_FLAT_OR_MIXED`** (DSWP primary braking test) · **`TRANSFERRED`** (CETI `2024` out-of-time kinematics transfer)

> **Plain-language summary.** On our sibling branches, short `(5.0, 8.0] s` transit pauses in Dominica `S06` plunged `−54%` in `ODBA` vs `−18%` for long `> 8.0 s` pauses ([`research/pause-phase-and-duration`](https://github.com/sliday/whales2human/tree/research/pause-phase-and-duration), `833997fd2`), and in Norway `S2648R`, short pauses held nearly double the feeding-buzz fraction ([`research/global-pause-duration-regimes`](https://github.com/sliday/whales2human/tree/research/global-pause-duration-regimes), `3199d0505`: `36.6%` vs `20.2%`). Testing [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes) Dominica feeding buzzes directly (`2014–2018` DSWP, `20` individuals, `3,077` buzzes partitioned by detector-visible `total_gap = buzz_duration_s + post_buzz_pause_s`), **short-gap buzzes do *not* brake more than long-gap buzzes** (`braking = |v_post| − |v_pre|`: `+0.0684` short vs `+0.0575` long, `long − short = −0.0109 m/s, p = 0.6912`, depth-matched `−0.0079 m/s, p = 0.7903`). Instead, **long-gap buzzes are faster vertically and roll faster — transferring cleanly out-of-time to `2024` Project CETI (`vspeed +0.2517 m/s`, `9 / 9` units positive, exact `p = 0.0039`).** Moreover, `total_gap` combines two opposing speed effects (`p = 0.0001` both ways): longer **buzzes** (`> 5.0 s`) are faster (`+0.0924 m/s`, **`19/19`** individuals), while longer **post-buzz pauses** (`> 3.0 s`) follow slower buzzes (`−0.0644 m/s`, **`18/20`**). **Stage 3 within-whale finding only — zero listener claim, no discovery or progress-bar change.**

## Primary results (`total_gap = buzz_duration_s + post_buzz_pause_s`: `(5.0, 8.0] s` vs. `> 8.0 s`)

| Dataset | Metric | Short `(5.0, 8.0] s` | Long `> 8.0 s` | `long − short` (95% CI) | `p` | `pos / n` | Depth-matched `G2` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **DSWP `2014–18`** (`20` ind, `1,086 / 1,991`) | **`braking`** (`\|v_post\| − \|v_pre\|`, m/s) | `+0.0684` | `+0.0575` | `−0.0109` (`[−0.0591, +0.0387]`) | `0.6912` | `10/20` | `−0.0079` (`p = 0.7903`) |
| **DSWP `2014–18`** | **`speed3d`** (m/s) | `1.1245` | `1.1498` | **`+0.0253`** (`[+0.0033, +0.0485]`) | `0.0430` | `13/20` | **`+0.0295`** (`p = 0.0259`) |
| **DSWP `2014–18`** | **`vspeed`** (m/s) | `0.7194` | `0.7805` | **`+0.0611`** (`[+0.0267, +0.1004]`) | **`0.0041`** | `15/20` | — |
| **DSWP `2014–18`** | **`roll_deg`** (deg/s) | `15.7347` | `18.2449` | **`+2.5103`** (`[+1.4110, +3.6919]`) | **`0.0006`** | `16/20` | — |
| **DSWP `2014–18`** | `dir_flip` (prob.) | `0.3346` | `0.3421` | `+0.0075` (`[−0.0392, +0.0621]`) | `0.8055` | `9/20` | `−0.0241` (`p = 0.2567`) |
| **DSWP `2014–18`** | `depth` (m) | `683.5` | `672.4` | `−11.1` (`[−26.4, +6.8]`) | `0.2354` | `5/20` | — |
| **CETI `2024`** (`9` units, `63 / 136`) | **`speed3d`** (m/s) | `1.3550` | `1.5010` | `+0.1460` (`[+0.0040, +0.3254]`) | `0.1172` | `7/9` | — |
| **CETI `2024`** | **`vspeed`** (m/s) | `0.6908` | `0.9425` | **`+0.2517`** (`[+0.1581, +0.3479]`) | **`0.0039`** | **`9/9`** | — |
| **CETI `2024`** | `roll_deg`* (deg/s) | `1.5847` | `2.3730` | `+0.7883` (`[−0.1122, +1.5505]`) | `0.1289` | `7/9` | — |
| **CETI `2024`** | `dir_flip` (prob.) | `0.3812` | `0.3542` | `−0.0270` (`[−0.1894, +0.1351]`) | `0.7773` | `4/9` | — |
| **CETI `2024`** | `depth` (m) | `649.2` | `643.1` | `−6.1` (`[−20.9, +9.4]`) | `0.4766` | `3/9` | — |

- ***CETI `roll_speed_radps` scale note:** converting `rad/s × 180/π` gives `1.58–2.37°/s` on CETI vs `15.7–18.2°/s` on DSWP (~`10×` difference in the source releases' roll-speed definitions/smoothing). Within-dataset contrasts preserve sign (`+0.79` vs `+2.51`, both positive), but absolute magnitudes are not directly comparable.
- **Cross-year transfer rule:** all 3 significant DSWP shared metrics (`speed3d`, `vspeed`, `roll_deg`) match sign on CETI, `vspeed` passes `p = 0.0039` (`9/9`), and `3/4` non-depth metrics match sign → **`TRANSFERRED`**.

## Guards and opposing component decomposition (`G1`, `G3`, `G4`)

| Guard | Groups (`lo / hi`) | `d_braking` (`p`) | `d_speed3d` (`p`) | `d_vspeed` (`p`) | `d_roll_deg` (`p`) | `d_depth` (`p`) |
| --- | --- | --- | --- | --- | --- | --- |
| **`G1` DSWP Transit** | `18` ind (`144 / 325`) | `+0.0356` (`0.5907`) | `+0.0438` (`0.2286`) | `+0.0847` (`0.1449`) | **`+4.329`** (`0.0006`) | **`−20.4 m`** (`0.0365`) |
| **`G1` DSWP Bottom** | `19` ind (`942 / 1,666`) | `−0.0218` (`0.4622`) | `+0.0202` (`0.1680`) | **`+0.0492`** (`0.0224`) | **`+2.383`** (`0.0038`) | `−11.2 m` (`0.0793`) |
| **`G4` DSWP Deployments** | `32` dep (`1,086 / 1,991`) | `+0.0048` (`0.8499`) | `+0.0178` (`0.0868`) | **`+0.0455`** (`0.0081`) | **`+2.825`** (`0.0001`) | `−9.0 m` (`0.1602`) |
| **`G3` `buzz_dur > 5.0` vs `<= 5.0 s`** | `19` ind (`1,817 / 1,636`) | `−0.0309` (`0.0685`) | **`+0.0924`** (`0.0001`, **`19/19`**) | — | — | — |
| **`G3` `post_pause > 3.0` vs `<= 3.0 s`** | `20` ind (`1,740 / 1,713`) | `−0.0121` (`0.6380`) | **`−0.0644`** (`0.0001`, **`18/20` neg**) | — | — | — |

- **`G1` CETI Transit** has only `3` paired units (`12` vs `21` total events; `d_vspeed +0.335`, `d_roll_deg +2.383`, `3/3` pos).
- **Why `BUZZ_REGIME_FLAT_OR_MIXED` sharpens Iterations 36–37:** Neither short- nor long-gap Dominica buzzes exhibit net vertical braking across the buzz (`+0.068` and `+0.058 m/s`), so **buzz-braking asymmetry cannot explain `S06`'s `−54%` short-pause `ODBA` plunge** (matching Azores `sw17_196a`, which still showed `dpitch +0.3352` after removing buzzes!). Meanwhile, the **opposite-sign `G3` split** (`buzz_duration > 5 s`: `+0.0924 m/s`, `19/19`; `post_buzz_pause > 3 s`: `−0.0644 m/s`, `18/20` neg) explains why long pursuits are faster while longer recovery pauses follow slower buzzes.

## Strongest limitations and next decisive test

1. **Crosswalk intentionally unused:** `S590Z` excludes identity crosswalks from its CC BY 4.0 release, so we did **not** match `D001..` back to `S06` `prh*.mat` files.
2. **CETI `2024` lacks `post_buzz_vertical_velocity_m_s`** (so `braking` is DSWP-only) and shows a `~10×` smaller absolute `roll_deg` scale than DSWP.
3. **Zero listener claim:** Stage 3 within-whale foraging kinematics only.
4. **Next decisive test:** Compute **high-rate (`25 Hz`) `dpitch`/stroke-rate drop during vs. immediately after** pure-silent pauses on an open archive with **both** human buzz annotations and `>= 10 Hz` IMU (e.g., Norwegian `S2648R`/`S160W` or newly released DTags).

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/s590z-buzz-braking-regimes/test_score.py
python3 -IB experiments/s590z-buzz-braking-regimes/score.py \
  --s590z-dir /path/to/S590Z \
  --out experiments/s590z-buzz-braking-regimes/results.json
python3 -IB experiments/s590z-buzz-braking-regimes/check.py \
  --s590z-dir /path/to/S590Z \
  --results experiments/s590z-buzz-braking-regimes/results.json
```

- `test_score.py`: **`4 / 4 OK`**.
- `check.py` (zero imports from `score.py`): exact counts (`1,086`/`1,991` DSWP, `63`/`136` CETI), **`MAX ABS DIFF: 1.110e-16`**.
- Results file: [`results.json`](../../experiments/s590z-buzz-braking-regimes/results.json).

## Sources

- [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina, Monti, Poetto, Lucas, Borges, Deshpande, Tønnesen, Gruber, Gero, Santoro and Petri (2026), Dominica Sperm Whale Project (2014–2018), Project CETI (2024), v1.0.0 (`8ae26d84773c1748a65d23e0a3a6799161f6f79e`), CC BY 4.0 (`buzz_events.csv`, `trajectory_index.csv`, `ceti2024/buzz_features.csv`). No source rows redistributed; derived aggregates only.
