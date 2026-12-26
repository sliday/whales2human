# Stroke-Phase Gating and Short vs. Long Transit Click-Pause Regimes

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/pause-phase-and-duration`
**Stage:** Stage 3 (within-whale acoustic-motor timing; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/pause-phase-and-duration/plan.md) (commit `3891cc540`, before any scoring)
**Verdicts:** **`PHASE_INDEPENDENT_STOP`** (frozen pooled test) · **`LONG_LESS_GLIDE`** (frozen duration test)

> **Plain-language summary.** Following our sibling finding [`PAUSE_LEADS_STROKE`](https://github.com/sliday/whales2human/tree/research/glide-pause-onset-order) (`9202aa1ee`), we tested two open questions on `23` aligned Dominica `S06` tags (`13` dates), an unexposed 24th tag (`sw16_134ad`, per [T-1793](click-stroke.md)), and out-of-archive Azores `sw17_196a`:
> 1. **Stroke-phase gating (pooled primary verdict: `PHASE_INDEPENDENT_STOP`):** Across pooled ascent + descent legs, strictly causal stroke phase at the last click before a pause shows **no** common cross-whale phase (`R_loto = +0.0095, p = 0.7807`). **Crucial exploratory hint in `G1`:** ascent (`193.7°`, nose-down trough) and descent (`22.7°`, nose-up peak) point **`171°` apart** — canceling when pooled, with Azores `sw17_196a` (`63%` descent) pointing at `16.9°`.
> 2. **Short `(5.0, 8.0] s` vs. long `> 8.0 s` pauses (`LONG_LESS_GLIDE`):** **Replicated across all three cohorts.** Short pauses plunge `−54%` in `ODBA` (`−0.7765`), while long pauses drop only `−18%` (`−0.2013`; paired `long − short = +0.5752`, `21/23` tags, `12/13` dates, `p = 0.0001`). Long pauses also occur shallower (`−31.1 m`), steeper (`+3.75°`), and faster vertically (`+0.103 m/s`).
> **Stage 3 within-whale timing only — zero listener claim, no discovery or progress-bar change.**

## 1. Causal Stroke-Phase Gating (`[t_k − 15.0, t_k]`, zero future samples)

Using each tag's active-clicking peak stroke frequency in `[0.08, 0.30] Hz` (exact [T-1793](click-stroke.md) band; `0°` = nose-up peak, `90°` = nose falling fastest, `180°` = nose-down trough, `270°` = nose rising fastest) vs. matched active-click controls (`dt <= 2.50 s`, `>= 2.0 s` spacing, same legs):

| Split | `n` tags | `R_loto` (95% CI) | `p_tag` | `|dz|` | Mean angle (`deg`) | Raw `dR_tag` |
| --- | --- | --- | --- | --- | --- | --- |
| **PRIMARY (pooled)** | `23` | **`+0.0095`** (`[−0.0585, +0.0750]`) | `0.7807` | `0.0328` | `10.5°` | `+0.1790`* |
| **`G1` Ascent** | `20` | `+0.1123` | `0.1764` | `0.1318` | **`193.7°`** | — |
| **`G1` Descent** | `23` | `+0.1054` | `0.0359` | `0.1190` | **`22.7°`** | — |
| **`G3` `sw16_134ad`** | `1` (`17` ev) | — | — | `R_on = 0.199` (`R_ct = 0.038`) | `264.6°` | — |
| **`G4` Azores `sw17_196a`** | `1` (`63%` desc) | — | — | `0.0819` (`R_on = 0.084`, `R_ct = 0.004`) | **`16.9°`** | — |

- ***Rayleigh finite-sample bias note on `dR_tag`:** `dR_tag = +0.1790` (`mean R_on = 0.1935`, `mean R_ct = 0.0146`) is dominated by unequal sample sizes (`mean n_on = 31.7` vs `mean n_ct = 1,163.4`). Under pure uniform random phases, `E[R_on] − E[R_ct] = 0.1498`, leaving only `+0.0292` excess. **`R_loto` is the unbiased test.**
- **Why pooled canceled (exploratory leg-reversal hypothesis):** `G1` ascent (`193.7°`) and descent (`22.7°`) are **`171.0°` opposite** — each pointing near the stroke phase where body tilt aligns with the dive leg's glide direction (just past nose-down trough on ascent, just past nose-up peak on descent). Because the frozen primary rule pooled legs, the verdict strictly remains **`PHASE_INDEPENDENT_STOP`**. Testing the sign-flipped `asc − desc` phase vector (`180°` shift) on independent tags is the sharpest follow-up.
- **Non-causal Hilbert sensitivity (`G2`):** returned `NaN` for `R_loto` because `sw16_115b` contains non-finite pitch samples outside the dive windows that `sosfiltfilt` propagated across the whole series (`dR_tag = +0.1828`, same finite-sample Rayleigh bias).

## 2. Short `(5.0, 8.0] s` vs. Long `> 8.0 s` Transit Pause Regimes (`LONG_LESS_GLIDE`)

Zero-filter-leakage windows (`ma2` half-width `1.0 s`, clearance `1.2 s` across `t_k`; `B = [−15, −6] s`, `I = [+1.2, +5.0] s`):

| Cohort | Short / Long (`tags/dates`) | Metric | Short `(5.0, 8.0] s` | Long `> 8.0 s` | `long − short` (95% CI) | `p_tag` | `pos` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`S06` PRIMARY** | `370` / `375` (`23/13`) | `in_odba` | **`−0.7765`** (`−54.0%`) | `−0.2013` (`−18.2%`) | **`+0.5752`** (`[+0.4157, +0.7260]`) | `0.0001` | `21/23` |
| **`S06` PRIMARY** | `370` / `375` (`23/13`) | `in_dpitch` | **`−0.8281`** (`−56.3%`) | `−0.2130` (`−19.2%`) | **`+0.6151`** (`[+0.4556, +0.7685]`) | `0.0001` | `21/23` |
| **`S06` PRIMARY** | `370` / `375` (`23/13`) | `in_raw` | **`−0.4930`** (`−38.9%`) | `−0.0662` (`−6.4%`) | **`+0.4269`** (`[+0.2937, +0.5525]`) | `0.0001` | `21/23` |
| **`S06` Date-clustered** | `13` dates | `odba / dpitch / raw` | — | — | `+0.5719` / `+0.6170` / `+0.4158` | `0.0005` / `0.0005` / `0.0007` | `12/13` |
| **`G1` Ascent** | `137` / `135` (`20t`) | `odba / dpitch / raw` | — | — | `+0.5187` / `+0.5039` / `+0.4824` | `0.0013` / `0.0023` / `0.0013` | — |
| **`G1` Descent** | `233` / `240` (`23t`) | `odba / dpitch / raw` | — | — | `+0.6058` / `+0.6241` / `+0.3999` | `0.0001` / `0.0001` / `0.0003` | — |
| **`G3` `sw16_134ad`** | `8` / `9` (`1t`, `12.5 Hz`) | `odba / dpitch / raw` | `−0.3518` / `−0.4056` / `−0.1172` | `+0.0976` / `+0.0567` / `+0.0931` | **`+0.4494` / `+0.4622` / `+0.2102`** | — | — |
| **`G4` Azores `sw17_196a`** | `50` / `49` (non-buzz) | `dpitch / raw` | `−0.7827` / — | `−0.4475` / — | **`+0.3352`** (dive `+0.3129`) / **`+0.2216`** | — | — |

### Pre-pause kinematics (`B = [−15, −6] s`, `S06` `long − short`)

| Diagnostic | Short | Long | `long − short` (95% CI) | `p_tag` | Date-clustered (`13` dates) |
| --- | --- | --- | --- | --- | --- |
| Depth `p_base` (m) | `529.1` | `498.0` | **`−31.1`** (`[−59.1, −4.1]`) | `0.0401` | `−46.2 m` (`p = 0.0254`) |
| `|pitch|` (`deg`) | `32.3°` | `36.0°` | **`+3.75°`** (`[+0.67, +7.06]`) | `0.0377` | `+5.48°` (`p = 0.0266`) |
| Vertical speed `v_abs` (m/s) | `0.691` | `0.793` | **`+0.103`** (`[+0.039, +0.175]`) | `0.0075` | `+0.128 m/s` (`p = 0.0110`) |
| Baseline `odba` (`log`) | — | — | `+0.0667` | `0.1206` | — |
| Ascent fraction | — | — | `−0.0091` | `0.8360` | — |

Both out-of-cohort checks show the **same kinematic shift**: `sw16_134ad` long pauses are shallower (`416.3` vs `456.5 m`, `−40.2 m`), steeper (`37.9°` vs `26.1°`, `+11.8°`), and faster (`0.583` vs `0.445 m/s`, `+0.139 m/s`); Azores `sw17_196a` long pauses are shallower (`259.1` vs `321.1 m`, `−62.0 m`) and steeper (`48.3°` vs `42.4°`, `+5.9°`, noting `sw17_196a_dive.mat` `pitch_data` is already stored in degrees, so the raw `results.json` field `*_abs_pitch_deg` carries an extra `× 57.2958` factor; log ratios are strictly scale-invariant).

## 3. Fine `0.2 s` Unsmoothed Onset Profile (`S06`, zero filter leakage)

Equal-tag mean log ratio of `dpitch_raw = |diff(pitch)| × fs` and `jerk = |diff(Aw)|_L1 × fs` on `[−2.0, +2.0) s` relative to `B = [−15, −6] s`:

| Bin (s) | `raw` Short | `raw` Long | `jerk` Short | `jerk` Long |
| --- | --- | --- | --- | --- |
| `[−2.0, −1.8)` | `−0.055` | `−0.195` | `−0.032` | `−0.049` |
| `[−1.4, −1.2)` | `−0.112` | `−0.152` | `−0.001` | `−0.038` |
| `[−1.2, −1.0)` | `−0.139` | `−0.194` | `−0.049` | `−0.090` |
| **`[−1.0, −0.8)`** | `−0.283` | `−0.270` | `−0.073` | `−0.132` |
| **`[−0.8, −0.6)`** | `−0.265` | `−0.269` | `−0.127` | `−0.149` |
| **`[−0.6, −0.4)`** | **`−0.483`** | `−0.232` | **`−0.220`** | `−0.145` |
| `[−0.2, 0.0)` | `−0.423` | `−0.243` | `−0.225` | `−0.164` |
| `[0.0, +0.2)` | `−0.406` | `−0.277` | `−0.242` | `−0.168` |
| `[+0.4, +0.6)` | `−0.503` | `−0.260` | **`−0.348`** | `−0.186` |
| `[+1.2, +1.4)` | `−0.489` | `−0.311` | `−0.348` | `−0.207` |
| `[+1.8, +2.0)` | **`−0.626`** | `−0.242` | **`−0.354`** | **`−0.182`** |

Both regimes begin dropping at the exact same moment (**`~0.6–1.0 s` before the last click `t_k`** — strictly zero smoothing!), then **separate sharply after `t_k`**: short `(5, 8] s` pauses drop to **half the jerk (`−0.35`) and pitch speed (`−0.63`)**, while long `> 8 s` pauses plateau around half that drop (`jerk ≈ −0.18`, `raw ≈ −0.26`).

## Strongest limitations and next decisive test

1. **Exploratory leg-reversal phase hint:** Because `G1` ascent (`193.7°`) and descent (`22.7°`) were inspected after the frozen pooled rule returned `PHASE_INDEPENDENT_STOP`, the `171°` reversal requires a fresh **pre-registered test on independent tags** (e.g., Norwegian `S2648R` / `S160W` or new DTags) before promotion.
2. **Two distinct pause mechanisms?** The `−31 m` / `+3.8°` / `+0.103 m/s` difference suggests long `> 8 s` transit pauses may include faster, steeper **powered/silent** transits (or shallow buoyancy-aided glides) rather than just longer versions of `5–8 s` rest-glides. Checking `> 8 s` pause **pitch-rate and vertical-acceleration buoyancy curves** on `S06` (`Aw` + `p`) separates passive steep gliding from active silent swimming.
3. **Minor unit/NaN notes:** `sw17_196a_dive.mat` `pitch_data` is stored in degrees (`abs_pitch_deg` in `results.json` has an extra `× 57.2958` factor); `sw16_115b` non-finite pitch outside dive windows caused `G2` Hilbert `sosfiltfilt` to return `NaN`.
4. **Zero listener claim:** Stage 3 within-whale biomechanics/timing only.

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/pause-phase-and-duration/test_score.py
python3 -IB experiments/pause-phase-and-duration/score.py \
  --clall /path/to/clall.txt --s06-dir /path/to/S06 \
  --sw17-dir /path/to/sw17_196a \
  --out experiments/pause-phase-and-duration/results.json
python3 -IB experiments/pause-phase-and-duration/check.py \
  --clall /path/to/clall.txt --s06-dir /path/to/S06 \
  --sw17-dir /path/to/sw17_196a \
  --results experiments/pause-phase-and-duration/results.json
```

- `test_score.py`: **`4 / 4 OK`** (causal phase convention, bit-identical zero-future-leakage phase test, planted LOTO, bit-identical zero-smoothing `0.2 s` raw & jerk bins).
- `check.py` (zero imports from `score.py`): exact counts (`370` short, `375` long), **`MAX ABS DIFF: 1.110e-15`** (`R_loto` & `d_R_per_tag`: `0.000e+00`).
- Results file: [`results.json`](../../experiments/pause-phase-and-duration/results.json).

## Sources

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) — Marques et al. and original tag/annotation teams (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, incl. `sw16_134ad`).
- [S06](../../SOURCES.md#s06-depth-and-posture) — Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), v2, CC BY 4.0 (`prh*.mat`, compass-free `Aw`/`pitch`/`p` only).
- [S744A](../../SOURCES.md#s744a-azores-click-trains) & [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) — Tønnesen, Oliveira, Johnson and Madsen (2020), Dryad v1 / Zenodo 3981161, CC0 1.0.
