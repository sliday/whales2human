# Failed Out-of-Ocean Transfer: Opposing Buzz-Duration vs. Post-Buzz-Pause Speed Effects in Norway (`S2648R` × `S429C`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-buzz-dur-vs-pause`
**Stage:** Stage 3 (within-whale foraging kinematics; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/norway-buzz-dur-vs-pause/plan.md) (commit `81ae74bfe`, before any scoring)
**Verdict:** **`NOT_CONFIRMED`**

> **Plain-language summary.** On Dominica `2014–2018` (`5c73f5760`) and out-of-time `Project CETI 2024` (`a48f439f3`), longer feeding buzzes (`> 5.0 s`) were faster (`+0.0924` / `+0.2630 m/s`) while longer post-buzz pauses (`> 3.0 s`) followed slower buzzes (`−0.0644` / `−0.2213 m/s`). Testing those frozen predictions on **`7,906` Norwegian feeding buzzes (`S2648R` × `S429C`, `38` tags, `30` dates)** using strictly pre-buzz vertical speed `v_pre` (`[a − 15.0, a]`, immune to chord attenuation) **does NOT confirm the opposing pattern (`NOT_CONFIRMED`)**:
> - `buzz_dur > 5.0 s` vs `<= 5.0 s` (`25` paired tags, `596` vs `6,084`) leans **negative** (`v_pre = −0.1142 m/s, p = 0.1086`; depth-matched `−0.1843 m/s, p = 0.0148`; pre-`SON` `−0.2375 m/s, p = 0.0128`).
> - `post_pause > 3.0 s` vs `<= 3.0 s` (`38` tags, `5,401` vs `2,505`) is flat (`+0.0194 m/s, p = 0.4526`).
> - Continuous tag-FE OLS (`7,906` buzzes) is null (`FE b_dur = −0.0011`, `b_pause = +0.0062`; per-tag `b_dur = +0.0409, p = 0.0981`, `b_pause = +0.0010, p = 0.9202`).
>
> **Why:** Norwegian buzzes are much longer (**median `8.15 s`**, so `91%` exceed Dominica's `5.0 s` cutoff!) with virtually zero post-buzz pause (**median `0.15 s`**). At the *within-tag median* (`G1 MED`), both Dominica signs briefly reappear (`+0.0440 m/s, p = 0.0325` and `−0.0313 m/s, p = 0.0648`), but the buzz-duration gain vanishes under `100 m` depth matching (`+0.0086 m/s, p = 0.7105`, driven by `−153.0 m` shallower depth), while `S2648R` lacks horizontal 3D speed (`speed3d`). **Stage 3 within-whale finding only — zero listener claim, no discovery or progress-bar change.**

## Primary and guard results (`v_pre` strictly before buzz onset `[a − 15.0, a]`)

Primitive XDR vector read only from `S2648R` v1 (no R code executed); excluded `sw19_243a` (duplicate) and `sw05_199a` (`+19,436.768 s` clock shift):

| Test | Tags / Dates (`lo / hi`) | `d_v_pre` (m/s) | `p_tag` / `date p` (`pos/n`) | Depth-matched `dm_v_pre` | `d_v_post` (`p`) | `d_braking` (`p`) | `d_z_pre` (m) | Diagnostic `d_v_span` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **PRIMARY `buzz_dur > 5.0 s`** | `25 / 20` (`596 / 6,084`) | `−0.1142` | `0.1086` / `0.1301` (`11/25`) | **`−0.1843`** (`p = 0.0148`) | `−0.0655` (`0.3960`) | `+0.0507` (`0.3687`) | `−89.7` | `−0.1133` |
| **PRIMARY `post_pause > 3.0 s`** | `38 / 30` (`5,401 / 2,505`) | `+0.0194` | `0.4526` / `0.6446` (`15/38`) | `+0.0177` (`p = 0.4508`) | `+0.0280` (`0.2768`) | `+0.0075` (`0.8387`) | `−9.2` | `−0.0160` |
| **`G1` Median `buzz_dur`** | `38 / 30` (`3,981 / 3,925`) | **`+0.0440`** | `0.0325` / `0.0348` (`25/38`) | `+0.0086` (`p = 0.7105`) | `−0.0066` (`0.7526`) | `−0.0518` (`0.0463`) | **`−153.0`** | `+0.0194` |
| **`G1` Median `post_pause`** | `38 / 30` (`3,965 / 3,941`) | `−0.0313` | `0.0648` / `0.0463` (`13/38`) | **`−0.0290`** (`p = 0.0432`) | `+0.0039` (`0.8494`) | `+0.0351` (`0.0864`) | `−4.5` | `−0.0478` |
| **`G2` Pre-`SON` `buzz_dur > 5.0 s`** | `21 / 17` (`321 / 2,447`) | **`−0.2375`** | `0.0128` / `0.0107` (`9/21`) | **`−0.1918`** (`p = 0.0303`) | `−0.1771` (`0.1250`) | `+0.0688` (`0.3376`) | `−70.4` | `−0.2328` |
| **`G2` Pre-`SON` `post_pause > 3.0 s`** | `38 / 30` (`2,553 / 1,410`) | `−0.0012` | `0.9671` / `0.8238` (`17/38`) | `+0.0309` (`p = 0.2786`) | `+0.0136` (`0.6583`) | `+0.0189` (`0.6528`) | `−17.0` | `−0.0351` |
| **`G5` Strict `BUZZ` `> 5.0 s`** | `25 / 20` (`596 / 6,083`) | `−0.1142` | `0.1090` / `0.1305` (`11/25`) | **`−0.1843`** (`p = 0.0148`) | `−0.0654` (`0.3964`) | `+0.0507` (`0.3684`) | `−89.6` | `−0.1133` |
| **`G5` Strict `BUZZ` `post_pause > 3`** | `38 / 30` (`5,400 / 2,505`) | `+0.0194` | `0.4543` / `0.6474` (`15/38`) | `+0.0176` (`p = 0.4513`) | `+0.0279` (`0.2782`) | `+0.0075` (`0.8391`) | `−9.3` | `−0.0161` |

### Continuous tag-FE OLS (`G1`, `v_pre = alpha_tag + beta_b * ln(buzz_dur) + beta_p * ln(1 + post_pause)`)

| Subset | Events (`tags`) | Median `buzz_dur` / `post_pause` | Pooled FE `b_dur` / `b_pause` | Per-tag `b_dur` (`p`, `pos/n`) | Per-tag `b_pause` (`p`, `pos/n`) |
| --- | --- | --- | --- | --- | --- |
| **All aligned** | `7,906` (`38`) | **`8.15 s` / `0.15 s`** | `−0.0011` / `+0.0062` | `+0.0409` (`0.0981`, `22/38`) | `+0.0010` (`0.9202`, `18/38`) |
| **Pre-`SON`** | `3,963` (`38`) | `8.46 s` / `0.19 s` | `+0.0266` / `+0.0013` | `−0.0038` (`0.9804`, `24/37`) | `+0.0013` (`0.9196`, `17/37`) |
| **Strict `BUZZ`** | `7,905` (`38`) | `8.15 s` / `0.15 s` | `−0.0011` / `+0.0062` | `+0.0408` (`0.0982`, `22/38`) | `+0.0010` (`0.9227`, `18/38`) |

- Only `1` of `7,906` qualifying annotations was `"BUZZ?"`, so `G5` is identical to `PRIMARY`.
- **Cross-ocean lesson:** The strong Dominica `2014–18` → `CETI 2024` opposing speed split (`+0.263 / −0.221 m/s` on `speed3d`) does **not** generalize to Norwegian vertical click-table speed `v_pre`, reflecting both (a) a large foraging-regime shift (`median buzz_dur = 8.15 s`, `median post_pause = 0.15 s`), (b) depth confounding of the median `buzz_dur` split (`−153.0 m`), and (c) the absence of horizontal 3D speed in `S429C`.

## Strongest limitations and next decisive test

1. **Vertical speed only:** `S429C` measures depth (`|dz/dt|`), not horizontal 3D swimming speed (`speed3d`) or roll rate — where Dominica/CETI effects were cleanest.
2. **Next decisive test:** Re-test `buzz_duration_s` and `post_buzz_pause_s` on a **non-Dominica multi-tag archive with direct 3D IMU speed/acceleration** (rather than depth-only tables) and use population-normalized duration percentiles alongside fixed cutoffs.
3. **Zero listener claim:** Stage 3 within-whale foraging kinematics only.

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/norway-buzz-dur-vs-pause/test_score.py
python3 -IB experiments/norway-buzz-dur-vs-pause/score.py \
  --clall /path/to/clall.txt --s2648r /path/to/experiment_clean.RData \
  --out experiments/norway-buzz-dur-vs-pause/results.json
python3 -IB experiments/norway-buzz-dur-vs-pause/check.py \
  --clall /path/to/clall.txt --s2648r /path/to/experiment_clean.RData \
  --results experiments/norway-buzz-dur-vs-pause/results.json
```

- `test_score.py`: **`4 / 4 OK`**.
- `check.py` (zero imports from `score.py`): exact counts (`596`/`6,084`, `5,401`/`2,505`), **`MAX ABS DIFF: 0.000e+00`**.
- Results file: [`results.json`](../../experiments/norway-buzz-dur-vs-pause/results.json).

## Sources

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) — Marques et al. and original tag/annotation teams (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- [S2648R](../../SOURCES.md#s2648r-norway-tag-annotations) — OSF `g698z` v1, CC BY 4.0 (`experiment_clean.RData`, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`; primitive XDR vectors only, no R code executed).
