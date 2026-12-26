# Independent Ocean-Basin Transfer: Azores Male `sw17_196a` Buzz Phases Match Dominica `S590Z` (`TRANSFERRED_TO_AZORES`)

Testing our Dominica `S590Z` buzz-phase discovery **with zero tuning** on a completely independent ocean basin and opposite sex — mature Azores male **`sw17_196a`** (`S-AZORES-ECHO`, Dryad v1 CC0 1.0, `107` buzzes across `25` dives; `102` in `20` multi-buzz dives) — **replicated both the `ramp_up` vs `post_ramp` vertical-speed reversal AND the `plateau` vs `terminal` post-buzz pause reversal**:

- **Test 1 (`vertical_speed` FE, primary):** `z_log_ramp = +0.0481 m/s`, `z_log_post_ramp = −0.0802 m/s`, **`diff = −0.1283 m/s [−0.2713, −0.0317]` (`p = 0.0020`)** — matching `DSWP 2014–2018` (`−0.1716`) and `CETI 2024` (`−0.3502`).
- **Test 3 (`log1p(post_buzz_pause_s)` 3-phase FE):** **`plateau = +0.1440`** vs **`terminal = −0.3853`**, **`diff (term − plat) = −0.5293 [−0.9003, −0.0167]` (`p = 0.0390`)** — matching `DSWP 2014–2018` (`+0.0646` vs `−0.1421`).
- **Test 2 (`abs_dpitch_deg_s` FE — null):** `diff = −1.0111°/s [−6.6921, +3.2301]` (`p = 0.7390`). Pitch rate does not mirror Dominica's roll-rate reversal.

@sliday with Gemini · Branch [`research/azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer) · 2026-12-26 · [Frozen plan](../../experiments/azores-buzz-phase-transfer/plan.md) at `792a7f5ce7` · [Results JSON](../../experiments/azores-buzz-phase-transfer/results.json)
**Stage:** Stage 3 (independent ocean-basin within-whale transfer; zero listener claim; `N = 1` male; no discovery or progress-bar change)

## Why we ran this test

Our sibling branch [`research/s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics) (`bd5f728003`, `RAMP_UP_APPROACH_TRANSFERRED`) showed in Dominica `S590Z` that `ramp_up` predicts **faster** swimming while `post_ramp` predicts **slower** swimming and more rolling, and `plateau` vs `terminal` have opposite effects on the downstream post-buzz pause. Both `DSWP` and `CETI 2024` are Dominica social units. Here we test whether the exact same patterns hold in an **independent ocean basin (Azores, North Atlantic) and sex (male)** using a fixed, click-rate-only 3-phase split (`5-ICI` centered median, `75%` of `p90` click rate) on `sw17_196a_buzz.mat`.

## Primary results (`dive_no` FE OLS, `102` buzzes / `20` multi-buzz dives, `2,000` dive-cluster bootstraps)

| Test / Outcome | `z_log_ramp` (95% CI) | `z_log_post_ramp` / `plat` | `z_log_term` (3-phase) | Contrast `diff` (95% CI) | Boot `p` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Test 1: `vertical_speed` (m/s)** | `+0.0481` `[−0.0121, +0.1475]` | **`−0.0802`** `[−0.1807, −0.0002]` | — | **`−0.1283`** `[−0.2713, −0.0317]` | **`0.002`** |
| Test 2: `abs_dpitch_deg_s` (°/s) | `+1.1019` `[−1.4719, +4.0009]` | `+0.0908` `[−3.8049, +2.6172]` | — | `−1.0111` `[−6.6921, +3.2301]` | `0.739` |
| **Test 3: `log_pause` (3-phase)** | `+0.0818` `[−0.0979, +0.2216]` | `+0.1440` `[−0.0123, +0.3318]` | `−0.3853` `[−0.6362, +0.0182]` | **`−0.5293`** `[−0.9003, −0.0167]` | **`0.039`** |
| `vertical_speed` (3-phase) | **`+0.0644`** `[+0.0046, +0.1768]` | `−0.0485` `[−0.1093, +0.0298]` | `−0.0780` `[−0.3143, +0.0084]` | — | — |
| `pre_v` causal check (`[−10, −2] s`) | **`+0.0763`** `[+0.0056, +0.2355]` | `−0.0220` `[−0.1036, +0.0503]` | — | **`−0.0983`** `[−0.3063, −0.0043]` | **`0.041`** |

**Verdict by frozen plan: `TRANSFERRED_TO_AZORES`** (`Test 1` `diff < 0`, 95% dive-CI strictly `< 0`, `boot_p = 0.002`). Phase correlations across the `107` complete buzzes: `corr(ramp, post_ramp) = +0.020` (orthogonal), `corr(plat, term) = +0.604` (higher than DSWP's `0.098`).

**Important causal observation (`pre_v`):** Unlike Dominica `S590Z` (where `pre_buzz_vertical_velocity` `diff` was null in both cohorts), in Azores `sw17_196a` **`pre_v` (`[bs−10, bs−2] s`) already tilts in the same direction** (`diff = −0.0983 m/s [−0.3063, −0.0043], p = 0.041`), meaning this whale is already moving faster vertically just before a longer-`ramp_up` buzz begins — consistent with the early-lock / higher-approach-speed interpretation rather than a purely mid-buzz acceleration.

## Cross-ocean comparison (Dominica `S590Z` vs Azores `sw17_196a`)

| Archive (Ocean, Sex) | `vertical_speed` `diff (post − ramp)` | `log_pause` `plateau` / `terminal` | Maneuvering (`roll` vs `pitch`) |
| --- | ---: | ---: | ---: |
| `DSWP 2014–2018` (Dominica, social units, `3,452`b / `20`ind) | `−0.1716` `[−0.2115, −0.1318]` | **`+0.0646`** / **`−0.1421`** | `roll`: **`+3.120°/s`** (`post > ramp`) |
| `CETI 2024` (Dominica, social units, `226`b / `9`u) | `−0.3502` `[−0.4752, −0.2458]` | *(no 3-phase split)* | `roll`: `+0.312°/s` (`post +0.476°/s, p = 0.044`) |
| **`sw17_196a` (Azores, male, `102`b / `20`d)** | **`−0.1283`** `[−0.2713, −0.0317]` | **`+0.1440`** / **`−0.3853`** | `pitch`: `−1.011°/s` (null, `p = 0.739`) |

## Guards (`G1`–`G4`)

| Guard | Result |
| --- | --- |
| **`G1` pooled OLS (`107`b / `25`d)** | Test 1 `diff = −0.1532 [−0.2480, −0.0713] (p < 0.001)`; Test 2 `−1.845°/s (p = 0.444)`; Test 3 `diff = −0.4404 [−0.7641, −0.0242] (p = 0.030)`. |
| **`G2` `speed_proxy` FE (`|sin(pitch)| >= 0.25`)** | `ramp = +0.0484`, `post = −0.3684 [−0.6275, −0.1523] (p = 0.001)`, **`diff = −0.4168 [−0.7443, −0.1264] (p = 0.004)`**. |
| **`G3` `0.65` threshold (`107`b)** | Test 1 `diff = −0.1365 [−0.2782, −0.0380] (p = 0.003)`; Test 3 `diff = −0.5251 [−0.9273, +0.0170] (p = 0.061; plat +0.140, term −0.385)`. |
| **`G3` `0.85` threshold (`107`b)** | Test 1 `diff = −0.1415 [−0.2693, −0.0422] (p = 0.001)`; Test 3 `diff = −0.5757 [−0.9649, −0.1312] (p = 0.004; plat +0.187, term −0.389)`. |
| **`G4` leave-one-dive-out (`20` dives)** | Test 1 **`[−0.1829, −0.0939]`**; Test 2 `[−2.465, +0.742]`; Test 3 **`[−0.5939, −0.3834]`**. |

## Sources and limitations

- **[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure):** Tønnesen, Oliveira, Johnson & Madsen 2020 (Dryad v1 CC0 1.0): `sw17_196a_buzz.mat` (`d62e28bd…`, `108` buzzes; `1` dropped missing next `CLreg` → `107` kept, `102` in `20` multi-buzz dives), `sw17_196a_dive.mat` (`64d3215e…`, `25 Hz` depth + pitch in degrees), `sw17_196a_data.mat` (`8cd541c1…`, `CLreg`).
- **Limitations:** **`N = 1` mature male** (`sw17_196a`) — this confirms cross-basin consistency in one whale, **not** population-level transfer across Azores whales. `pitch_data` lacks roll, so Test 2 cannot separate roll maneuvers from pitch. `corr(plat, term) = 0.604` is higher than in DSWP (`0.098`). No listener, recipient, or communication claim. Next decisive test: additional tagged whales with **per-click buzz timestamps + 3-axis roll/accelerometer** outside Dominica (e.g., Norwegian `S243C` individual buzz clicks if paired with DTAG kinematics!).

## Replay and verification

```sh
cd experiments/azores-buzz-phase-transfer
python3 -B -m unittest -v test_score.py
python3 -IB score.py --buzz "$BUZZ" --dive "$DIVE" --data "$DATA" --out results.json
python3 -IB check.py --buzz "$BUZZ" --dive "$DIVE" --data "$DATA" --results results.json
```

Verified: `test_score.py` `3/3 OK` (`0.32s`); independent `check.py` (zero imports from `score.py`) matched all 3 primary contrasts with **`MAX ABS DIFF: 0.000e+00`**.
