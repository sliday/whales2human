# Which Buzz Phase Drives Swimming Speed? Approach (`ramp_up`) vs Capture (`plateau + terminal`) (`RAMP_UP_APPROACH_TRANSFERRED`)

Decomposing every feeding buzz in **`S590Z`** into its initial **approach (`ramp_up`)** versus **sustained capture (`post_ramp = plateau + terminal`)** reveals that the two phases have **opposite relationships with swimming speed and turning** — and the exact same reversal transfers out-of-sample with zero tuning from **`DSWP 2014–2018`** (`3,452` buzzes, `20` individuals) to **`CETI 2024`** (`226` buzzes, `9` held-out units). Longer **`ramp_up`** predicts **faster** swimming (`+0.0826 m/s` per SD DSWP; `+0.1996 m/s` CETI), whereas longer **`post_ramp`** predicts **slower** swimming (`−0.0269 m/s` DSWP; `−0.0611 m/s` CETI) and **much higher rolling** (`+3.793°/s` DSWP; `+0.476°/s` CETI).

@sliday with Gemini · Branch [`research/s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics) · 2026-12-26 · [Frozen plan](../../experiments/s590z-buzz-phase-kinematics/plan.md) at `aba27d2073` · [Results JSON](../../experiments/s590z-buzz-phase-kinematics/results.json)
**Stage:** Stage 3 (within-whale acoustic-biomechanical structure; zero listener claim; `D001..` deployment IDs never deanonymized; no discovery or progress-bar change)

## Why we ran this test

Our sibling branches [`research/s590z-buzz-braking-regimes`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-braking-regimes) (`5c73f5760`) and [`research/buzz-dur-vs-pause-transfer`](https://github.com/sliday/whales2human/tree/research/buzz-dur-vs-pause-transfer) (`a48f439f3`) showed across both `DSWP 2014–2018` and `CETI 2024` that longer **`buzz_duration_s`** goes with **faster** swimming, whereas longer **`post_buzz_pause_s`** goes with **slower** swimming. This test separates two biomechanical explanations for the buzz-duration link:

1. **Active chase (`POST_RAMP_CHASE`):** prolonged `post_ramp` (`plateau + terminal`) reflects evasive prey pursuit at higher speed.
2. **Early-lock approach (`RAMP_UP_APPROACH`):** prolonged `ramp_up` reflects faster approach/closing while `plateau + terminal` is slower maneuvering/handling.

## Primary cross-cohort 2-phase results (individual / unit FE OLS, controlling for depth and `log1p(post_buzz_pause_s)`)

Coefficients are per 1-SD shift in `log(duration_s)`. Intervals are `2,000` whole-individual (`DSWP`) / whole-unit (`CETI 2024`) cluster bootstraps. Zero tuning on `CETI 2024`.

| Outcome | Cohort | `z_log_ramp` (95% CI) | `z_log_post_ramp` (95% CI) | `diff = post − ramp` (95% CI) | Boot `p` |
| --- | --- | ---: | ---: | ---: | ---: |
| **`speed_3d` (m/s, primary)** | DSWP (`3,452` / `20` ind) | **`+0.0826`** `[+0.0675, +0.0989]` | **`−0.0269`** `[−0.0414, −0.0135]` | **`−0.1095`** `[−0.1403, −0.0845]` | `< 0.001` |
| **`speed_3d` (m/s, primary)** | CETI 2024 (`226` / `9` units) | **`+0.1996`** `[+0.1235, +0.3098]` | **`−0.0611`** `[−0.1500, +0.0218]` | **`−0.2607`** `[−0.4355, −0.1117]` | `0.002` |
| **`vertical_speed` (m/s)** | DSWP (`3,452` / `20` ind) | **`+0.1369`** `[+0.1137, +0.1595]` | **`−0.0346`** `[−0.0539, −0.0147]` | **`−0.1716`** `[−0.2115, −0.1318]` | `< 0.001` |
| **`vertical_speed` (m/s)** | CETI 2024 (`226` / `9` units) | **`+0.2210`** `[+0.1740, +0.2579]` | **`−0.1292`** `[−0.2241, −0.0652]` | **`−0.3502`** `[−0.4752, −0.2458]` | `< 0.001` |
| `roll_speed_deg_s` (°/s)* | DSWP (`3,452` / `20` ind) | `+0.6735` `[−0.0012, +1.3425]` | **`+3.7933`** `[+2.5779, +4.7215]` | **`+3.1198`** `[+1.6557, +4.5569]` | `< 0.001` |
| `roll_speed_deg_s` (°/s)* | CETI 2024 (`226` / `9` units) | `+0.1639` `[−0.2223, +0.4967]` | **`+0.4759`** `[+0.0132, +0.9813]` | `+0.3120` `[−0.4057, +1.1347]` | `0.439` |
| `log_pause` (no pause ctrl) | DSWP (`3,452` / `20` ind) | `+0.0442` `[+0.0163, +0.0686]` | `−0.0519` `[−0.0834, −0.0201]` | `−0.0960` `[−0.1475, −0.0413]` | `0.001` |
| `log_pause` (no pause ctrl) | CETI 2024 (`226` / `9` units) | `+0.0119` `[−0.0535, +0.0514]` | `−0.0851` `[−0.2295, +0.0528]` | `−0.0970` `[−0.2587, +0.0937]` | `0.362` |

**Verdict by frozen plan: `RAMP_UP_APPROACH_TRANSFERRED`** (`diff < 0` with 95% cluster-CI strictly `< 0` on `speed_3d` in both `DSWP` and `CETI 2024`). *Roll speed in `CETI 2024` has ~`10×` smaller absolute scale than `DSWP`, though the sign and `post_ramp` dominance match (`+0.4759°/s`, `p = 0.044`). Note one single-buzz `CETI 2024` unit (`227` complete rows → `226` in `9` multi-buzz units) was excluded automatically by within-unit demeaning.

## `G1` · DSWP 3-phase decomposition (`ramp_up` vs `plateau` vs `terminal`)

Splitting `post_ramp` into its nearly orthogonal components (`corr(plateau, terminal) = 0.098`) localizes the slowdown strictly to **`plateau`**, the rolling to **both `plateau` and `terminal`**, and a striking reversal on the **downstream post-buzz pause** (`log1p(post_buzz_pause_s)`):

| Outcome (`3,452` / `20` ind) | `z_log_ramp` (95% CI) | `z_log_plateau` (95% CI) | `z_log_terminal` (95% CI) |
| --- | ---: | ---: | ---: |
| **`speed_3d` (m/s)** | **`+0.0857`** `[+0.0691, +0.1033]` | **`−0.0330`** `[−0.0499, −0.0191]` | `−0.0016` `[−0.0144, +0.0104]` |
| **`vertical_speed` (m/s)** | **`+0.1423`** `[+0.1182, +0.1701]` | **`−0.0467`** `[−0.0717, −0.0251]` | `+0.0006` `[−0.0156, +0.0178]` |
| **`roll_speed_deg_s` (°/s)** | `+0.5783` `[−0.0274, +1.0743]` | **`+3.1913`** `[+2.1370, +4.0718]` | **`+1.5910`** `[+0.6037, +2.8544]` |
| **`log_pause` (no pause ctrl)** | `+0.0218` `[−0.0030, +0.0456]` | **`+0.0646`** `[+0.0378, +0.0848]` | **`−0.1421`** `[−0.1671, −0.1242]` |

The `log_pause` split explains why `post_ramp` looked mildly negative overall (`−0.0519`): **`plateau` lengthens the subsequent pause (`+0.0646`, `p < 0.001`), whereas `terminal` sharply shortens it (`−0.1421`, `p < 0.001`)**.

## Robustness & behavioral guards (`G2`–`G5`)

| Guard | Result |
| --- | --- |
| **`G2` raw seconds (`speed_3d`)** | DSWP: `ramp = +0.0395`, `post = −0.0095`, `diff = −0.0489 [−0.0675, −0.0341]`. CETI: `ramp = +0.0704`, `post = −0.0006`, `diff = −0.0709 [−0.2103, −0.0219]`. |
| **`G3` unadjusted (`speed_3d`)** | DSWP `diff = −0.0978 [−0.1255, −0.0736]`; CETI `diff = −0.2588 [−0.4296, −0.1057]`. |
| **`G3` `dive_id` FE (`speed_3d`)** | DSWP (`226` dives) `diff = −0.1090 [−0.1369, −0.0845]`; CETI (`18` dives) `diff = −0.2539 [−0.4363, −0.1223]`. |
| **`G4` `comeback_buzz` (`12` ind)** | Null across all metrics (`ramp −0.085 s, p = 0.800`; `plat +0.680 s, p = 0.398`; `term −0.031 s, p = 0.600`; `speed_3d +0.007 m/s, p = 0.882`). |
| **`G4` `vertical_reversal` (`20` ind)** | Reversing vertical direction coincides with **`−0.163 m/s` slower `speed_3d` (`0/20` pos, `p = 0.0001`)** and **`+0.151 s` longer `plateau` (`18/20` pos, `p = 0.0007`)**; `ramp` (`−0.109 s, p = 0.179`) and `term` (`+0.037 s, p = 0.457`) flat. |
| **`G5` `pitch_adaptive_speed_3d`** | DSWP: `ramp = +0.1290 [+0.1049, +0.1545]`, `post = −0.0404 [−0.0651, −0.0185]`, **`diff = −0.1694 [−0.2170, −0.1296]`**. |
| **`G5` `pre_v` / `post_v` (timing)** | Pre-buzz vertical velocity `diff` is null in both DSWP (`−0.0180, p = 0.610`) and CETI (`+0.1353, p = 0.219`). DSWP `post_v`: `post_ramp = −0.0387 [−0.0681, −0.0122]` (`diff = −0.0371, p = 0.090`). |
| **`G5` leave-one-cluster-out** | `diff` (`speed_3d`): DSWP **`[−0.1168, −0.1033]`** (`20` ind); CETI **`[−0.3206, −0.2030]`** (`9` units). |

## Sources and limitations

- **[S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes):** Zaffina et al. 2026 (release `8ae26d84773c1748a65d23e0a3a6799161f6f79e`, CC BY 4.0): `buzz_events.csv` (`69c6d1d6…`, `3,452`/`3,686` kept, `234` dropped missing, `0` non-positive), `ceti2024_buzz_features.csv` (`1092f1b5…`, `227`/`336` kept, `105` no kinematics, `4` missing; `226` in `9` multi-buzz units), `trajectory_index.csv` (`441ccdbb…`). `D001..` deployment IDs were never deanonymized.
- **Limitations:** Both cohorts are Dominica sperm whales (not a separate ocean basin), and this is a **Stage 3 within-whale biomechanical structure** result — it establishes no listener, recipient response, or communication claim. Testing whether the **`terminal` → shorter `post_buzz_pause`** split (`−0.1421` vs `plateau +0.0646`) reflects prey-capture success or differs in an independent ocean basin (e.g., Azores `sw17_196a_buzz.mat` or Norwegian `S2648R`) is the strongest next step.

## Replay and verification

```sh
cd experiments/s590z-buzz-phase-kinematics
python3 -B -m unittest -v test_score.py
python3 -IB score.py --dswp "$DSWP" --ceti "$CETI" --traj "$TRAJ" --out results.json
python3 -IB check.py --dswp "$DSWP" --ceti "$CETI" --results results.json
```

Verified: `test_score.py` `4/4 OK`; independent `check.py` (zero imports from `score.py`) matched all 9 key quantities with **`MAX ABS DIFF: 0.000e+00`**.
