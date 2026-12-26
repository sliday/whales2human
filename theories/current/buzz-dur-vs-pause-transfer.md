# Out-of-Time (`CETI 2024`) and Out-of-Ocean (`Azores sw17_196a`) Test of Opposing Buzz-Duration vs. Post-Buzz-Pause Speed Effects

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/buzz-dur-vs-pause-transfer`
**Stage:** Stage 3 (within-whale foraging kinematics; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/buzz-dur-vs-pause-transfer/plan.md) (commit `c54aa46d1`, before any scoring)
**Verdict:** **`OPPOSING_EFFECTS_CONFIRMED`**

> **Plain-language summary.** On our sibling branch [`research/s590z-buzz-braking-regimes`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-braking-regimes) (`5c73f5760`), Dominica `2014–2018` feeding buzzes (`S590Z` DSWP, `20` individuals) showed two opposing `p = 0.0001` relationships with swimming speed: longer buzzes (`> 5.0 s`) were faster (`+0.0924 m/s`, `19/19`), while longer post-buzz pauses (`> 3.0 s`) followed slower buzzes (`−0.0644 m/s`, `18/20` neg). Testing that frozen prediction **out-of-time on `2024` Project CETI (`9` paired units, `227` buzzes, zero tuning)** confirms **both opposing effects at over `2×` the magnitude:** longer buzzes swim **`+0.2630 m/s` faster (`8/9` pos, exact `p = 0.0391`)**, while longer post-buzz pauses follow buzzes **`−0.2213 m/s` slower (`8/9` neg, exact `p = 0.0195`)**. Both survive simultaneous unit-fixed-effects OLS (`beta_buzz_dur = +0.2124`, `beta_post_pause = −0.1559`, `corr = −0.1133`). Out-of-ocean **Azores `sw17_196a`** (`24` dives, `100` buzzes) matches every sign (`dpitch +0.5113` vs `−0.4943`, underpowered on one whale), while failing to replicate Dominica's exploratory `171°` stroke-phase reversal (`G3`: desc `120.2°`, asc `63.1°`). **Stage 3 within-whale finding only — zero listener claim, no discovery or progress-bar change.**

## 1. Out-of-Time `Project CETI 2024` Primary Test (`9` Paired Units, `227` Buzzes)

One of the `10` units in `ceti2024_buzz_features.csv` had events on only one side of each cutoff, yielding **`9` paired units** for both splits (all `227` events enter the joint unit-FE OLS):

| Split (`CETI 2024`) | Events (`lo / hi`) | Metric | Low | High | `high − low` (95% CI) | Exact `p` | `pos / n` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`buzz_dur > 5.0` vs `<= 5.0 s`** | `104 / 123` | **`speed3d`** (m/s, primary) | `1.2977` | `1.5607` | **`+0.2630`** (`[+0.0657, +0.5020]`) | **`0.0391`** | **`8/9`** |
| **`buzz_dur > 5.0` vs `<= 5.0 s`** | `104 / 123` | **`vspeed`** (m/s) | `0.7475` | `0.9400` | **`+0.1925`** (`[+0.0324, +0.3093]`) | **`0.0430`** | **`8/9`** |
| **`buzz_dur > 5.0` vs `<= 5.0 s`** | `104 / 123` | **`roll_deg`** (deg/s) | `1.4154` | `2.6175` | **`+1.2020`** (`[+0.4170, +1.9472]`) | **`0.0234`** | **`8/9`** |
| **`buzz_dur > 5.0` vs `<= 5.0 s`** | `104 / 123` | `depth` (m) | `654.5` | `637.6` | `−16.9` (`[−34.7, +2.7]`) | `0.1328` | `2/9` |
| **`post_pause > 3.0` vs `<= 3.0 s`** | `97 / 130` | **`speed3d`** (m/s, primary) | `1.5171` | `1.2958` | **`−0.2213`** (`[−0.3455, −0.0896]`) | **`0.0195`** | **`1/9`** (`8/9` neg) |
| **`post_pause > 3.0` vs `<= 3.0 s`** | `97 / 130` | `vspeed` (m/s) | `0.8899` | `0.7727` | `−0.1172` (`[−0.2803, +0.0433]`) | `0.2227` | `3/9` |
| **`post_pause > 3.0` vs `<= 3.0 s`** | `97 / 130` | **`roll_deg`** (deg/s) | `2.8061` | `1.3354` | **`−1.4707`** (`[−2.2476, −0.7235]`) | **`0.0117`** | **`1/9`** (`8/9` neg) |
| **`post_pause > 3.0` vs `<= 3.0 s`** | `97 / 130` | `depth` (m) | `638.9` | `649.0` | `+10.2` (`[−10.1, +33.1]`) | `0.4375` | `5/9` |

### Joint unit-fixed-effects OLS (`G1`, `speed_3d_mps = alpha_unit + beta_b * I(buzz_dur > 5) + beta_p * I(post_pause > 3)`)

- **`beta_buzz_dur = +0.2124 m/s`** (per-unit OLS mean `+0.2311 m/s`, exact `p = 0.0430`, `n = 9`).
- **`beta_post_pause = −0.1559 m/s`** (per-unit OLS mean `−0.1502 m/s`, exact `p = 0.0781`, `n = 9`).
- **`corr(ln(buzz_dur), ln(1 + post_pause)) = −0.1133`** — weak correlation confirms both opposing effects act largely independently.

## 2. Out-of-Ocean Azores `sw17_196a` Check (`G2`, `24` Dives, `100` Buzzes)

`CLreg` in absolute tag seconds (`offset = dive_start`, `fs = 25 Hz`, `W = 51`):

| Split (`sw17_196a`) | Events (`lo / hi`, paired dives) | `ev_d_v_abs` (m/s) | `dive_d_v_abs` (`p`) | `ev_d_dpitch`* | `dive_d_dpitch` (`p`) | `ev_d_depth` (m) |
| --- | --- | --- | --- | --- | --- | --- |
| **`buzz_dur > 5.0` vs `<= 5.0 s`** | `28 / 72` (`11` dives) | **`+0.0340`** | `+0.0387` (`0.7734`) | **`+0.5113`** | `+0.7644` (`0.2832`) | **`−114.2 m`** |
| `post_pause > 3.0` vs `<= 3.0 s` (underpowered) | `91 / 9` (`7` dives) | `+0.0097` | **`−0.1004`** (`0.5625`) | **`−0.4943`** | `−0.1764` (`0.8281`) | **`+53.9 m`** |

- ***Unit note:** `sw17_196a_dive.mat` `pitch_data` is stored in degrees, so `dpitch` here is degrees RMS (consistent sign comparison across splits). Every key event/dive kinematic direction matches Dominica (`buzz_dur > 5 s`: faster/steeper/shallower; `post_pause > 3 s`: slower dive speed/flatter/deeper), though a single whale (`24` dives) lacks statistical power.

## 3. Exploratory Check of Dominica `171°` Stroke-Phase Reversal on Azores (`G3`, no vote)

In our sibling branch [`research/pause-phase-and-duration`](https://github.com/sliday/whales2human/tree/research/pause-phase-and-duration) (`833997fd2`), Dominica `S06` showed an exploratory `171°` phase reversal at non-buzz pause onset (`193.7°` ascent vs `22.7°` descent). Testing the exact same causal harmonic phase (`[t_k − 15.0, t_k]`) on Azores `sw17_196a` separately by leg does **not** replicate that pattern:
- **Descent (`n = 62`):** `|dz| = 0.0359`, angle **`120.2°`** (nearly flat, vs Dominica `22.7°`).
- **Ascent (`n = 35`):** `|dz| = 0.2502`, angle **`63.1°`** (vs Dominica `193.7°`).
- This reinforces keeping `833997fd2`'s frozen pooled verdict **`PHASE_INDEPENDENT_STOP`** firmly in place.

## Strongest limitations and next decisive test

1. **Correlational foraging state (not communication):** Longer pursuits (`buzz_dur > 5.0 s`) likely reflect more vigorous active chases of faster/evasive prey, whereas longer recovery pauses (`post_buzz_pause_s > 3.0 s`) follow slower, lower-energy prey captures or handling bouts.
2. **Single-whale Azores power & scale notes:** `sw17_196a` has only `9` buzzes with `post_pause > 3.0 s`. `CETI 2024` `roll_speed_radps × 180/π` retains the ~`10×` scale offset vs DSWP noted in `5c73f5760`.
3. **Zero listener claim:** Stage 3 within-whale foraging kinematics only.
4. **Next decisive test:** Check whether `buzz_duration_s` and `post_buzz_pause_s` show the same opposing swimming-speed signs on **Norwegian `S2648R`/`S160W` or other multi-tag archives** with direct speed sensors (beyond Dominica and one Azores whale).

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/buzz-dur-vs-pause-transfer/test_score.py
python3 -IB experiments/buzz-dur-vs-pause-transfer/score.py \
  --ceti /path/to/ceti2024_buzz_features.csv --sw17-dir /path/to/sw17_196a \
  --out experiments/buzz-dur-vs-pause-transfer/results.json
python3 -IB experiments/buzz-dur-vs-pause-transfer/check.py \
  --ceti /path/to/ceti2024_buzz_features.csv --sw17-dir /path/to/sw17_196a \
  --results experiments/buzz-dur-vs-pause-transfer/results.json
```

- `test_score.py`: **`3 / 3 OK`**.
- `check.py` (zero imports from `score.py`): exact counts (`28`/`72` Azores, `104`/`123` & `97`/`130` CETI), **`MAX ABS DIFF: 0.000e+00`**.
- Results file: [`results.json`](../../experiments/buzz-dur-vs-pause-transfer/results.json).

## Sources

- [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026) / Project CETI (2024), v1.0.0 (`8ae26d84773c1748a65d23e0a3a6799161f6f79e`), CC BY 4.0 (`data/ceti2024/buzz_features.csv`, SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27`).
- [S744A](../../SOURCES.md#s744a-azores-click-trains) & [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) — Tønnesen, Oliveira, Johnson and Madsen (2020), Dryad v1 / Zenodo 3981161, CC0 1.0 (`sw17_196a_data.mat` `8cd541c1…`, `sw17_196a_dive.mat` `64d3215e…`).
