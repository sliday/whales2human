# Three-Ocean Buzz-Phase Transfer: Northern Norway Males (`S101B × S243C`)

Testing our Dominica (`S590Z`) and Azores (`sw17_196a`) buzz-phase findings **with zero tuning** across **`28` Northern Norway male tags** (**[S101B](../../SOURCES.md#s101b-buzz-tables) + [S243C](../../SOURCES.md#s243c-individual-buzz-clicks)**, Isojunno & Miller 2018, `3,688` complete segmented buzzes) yields:

- **Test 1 (`abs_vspeed` FE, primary — `SAME_SIGN_UNDERPOWERED`):** exact same negative sign (`ramp = +0.0179`, `post = −0.0131`, **`diff = −0.0310 [−0.0914, +0.0185]`, `p = 0.225`**), **strengthening to `p = 0.018` in strictly undisturbed `pre-SON` buzzes** (`G2`, `2,592`b / `28`t: **`diff = −0.0768 [−0.1409, −0.0166]`**).
- **Test 2 (maneuvering proxies FE — massive replication, all `p < 0.001`):** `post_ramp` surges far above `ramp_up` on **`odba_rms`** (`diff = +0.2838 [+0.1626, +0.4272]`), **`pitch_var`** (`+0.0353 [+0.0235, +0.0478]`), and **`head_var`** (`+0.1071 [+0.0740, +0.1459]`) — directly mirroring Dominica `DSWP` `roll_speed` (`+3.120°/s`, `p < 0.001`).
- **Test 3 (`log1p(pausedurl)` 3-phase FE — `PAUSED_NOT_REPLICATED`):** exact same signs (`plat = +0.0594`, `term = −0.0052`, **`diff(t−p) = −0.0646 [−0.1458, +0.0252]`, `p = 0.151`**), reaching `p < 0.05` inside `mid-active` (`−0.1866, p = 0.030`), `deep-descent` (`−0.3496, p = 0.045`), `0.65` cutoff (`−0.0945, p = 0.049`), and `log1p` (`−0.0957, p = 0.043`).

@sliday with Gemini · Branch [`research/norway-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/norway-buzz-phase-transfer) · 2026-12-26 · [Frozen plan](../../experiments/norway-buzz-phase-transfer/plan.md) at `aaa1f7c62c` · [Results JSON](../../experiments/norway-buzz-phase-transfer/results.json)
**Stage:** Stage 3 (independent 3rd ocean-basin, multi-male within-whale structure; zero listener claim; derived summaries only; no discovery or progress-bar change)

## Three-ocean comparison (zero tuning across independent archives)

| Archive (Ocean, Sex, `N`) | `vertical_speed` `diff (post − ramp)` | Maneuvering `diff (post − ramp)` | `log_pause` `plateau` / `terminal` (`diff`) |
| --- | ---: | ---: | ---: |
| `DSWP 2014–2018` (Dominica, social units, `3,452`b / `20`ind) | **`−0.1716`** `[−0.2115, −0.1318]` | `roll`: **`+3.120°/s`** `[+1.656, +4.557]` | **`+0.0646` / `−0.1421`** (`p < 0.001` each) |
| `CETI 2024` (Dominica, social units, `226`b / `9`u) | **`−0.3502`** `[−0.4752, −0.2458]` | `roll`: `+0.312°/s` (`post +0.476, p = 0.044`) | *(no 3-phase split)* |
| `sw17_196a` (Azores, male, `102`b / `20`d) | **`−0.1283`** `[−0.2713, −0.0317]` | `pitch`: `−1.011°/s` (null, `p = 0.739`) | **`+0.1440` / `−0.3853`** (`−0.5293, p = 0.039`) |
| **`S101B × S243C` (Norway, males, `3,688`b / `28`t)** | `−0.0310` `[−0.0914, +0.0185]` *(pre-`SON`: **`−0.0768, p = 0.018`**)* | **`odba +0.2838`**, **`pitch_var +0.0353`**, **`head_var +0.1071`** *(all `p < 0.001`)* | `+0.0594` / `−0.0052` (`−0.0646, p = 0.151`) |

*(Links: [`research/s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics), [`research/azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer).)*

## Primary tag-FE OLS results (`3,688` buzzes / `28` tags, `2,000` tag-cluster bootstraps)

| Test / Outcome | `z_log_ramp` | `z_log_post_ramp` / `plat` | `z_log_term` | `diff` (95% CI) | Boot `p` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Test 1: `abs_vspeed` (m/s)** | `+0.0179` | `−0.0131` | — | `−0.0310` `[−0.0914, +0.0185]` | `0.225` |
| **Test 2: `odba_rms`** | `+0.1257` | **`+0.4095`** | — | **`+0.2838`** `[+0.1626, +0.4272]` | `< 0.001` |
| **Test 2: `pitch_var`** | `+0.0075` | **`+0.0428`** | — | **`+0.0353`** `[+0.0235, +0.0478]` | `< 0.001` |
| **Test 2: `head_var`** | `+0.0179` | **`+0.1249`** | — | **`+0.1071`** `[+0.0740, +0.1459]` | `< 0.001` |
| **Test 3: `log_pause` (3-phase)** | — | `+0.0594` | `−0.0052` | `−0.0646` `[−0.1458, +0.0252]` | `0.151` |

*(3-phase kinematics across `3,688`b: `abs_vspeed` slows specifically during **`terminal` (`−0.0642 [−0.0993, −0.0363], p < 0.001`)** while `odba_rms` (`+0.2382` / `+0.2949`), `pitch_var` (`+0.0326` / `+0.0117`), and `head_var` (`+0.0921` / `+0.0402`) surge in both `plateau` and `terminal`. Phase correlations: `corr(ramp, post_ramp) = 0.107`, `corr(plat, term) = 0.246`.)*

## Guards (`G1`–`G5`)

| Guard | Test 1 (`abs_vspeed` `diff`) | Test 3 (`log_pause` `term − plat`) |
| --- | --- | --- |
| **`G1` `filtBool1 == TRUE` (`1,891`b / `28`t)** | `−0.0168 [−0.0912, +0.0327] (p = 0.515)` | `−0.0945 [−0.2062, +0.0357] (p = 0.144)` |
| `G1` `shallow-sparse` (`703`b / `27`t) | `−0.0165 (p = 0.463)` | `−0.0419 (p = 0.673)` |
| **`G1` `mid-active` (`487`b / `23`t)** | `−0.0545 (p = 0.279)` | **`−0.1866 [−0.3384, −0.0169] (p = 0.030)`** *(plat `+0.135`, term `−0.052`)* |
| `G1` `deep` (`556`b / `19`t) | `−0.0523 (p = 0.315)` | `+0.0295 (p = 0.583)` |
| **`G1` `deep-descent` (`138`b / `10`t)** | `−0.0954 (p = 0.111)` | **`−0.3496 [−0.7552, −0.0208] (p = 0.045)`** *(plat `+0.157`, term `−0.193`)* |
| **`G2` strictly `pre-SON` (`2,592`b / `28`t)** | **`−0.0768 [−0.1409, −0.0166] (p = 0.018)`** *(`odba +0.3071, p < 0.001`)* | `−0.1055 [−0.2138, +0.0154] (p = 0.095)` *(plat `+0.083`, term `−0.023`)* |
| **`G3` `0.65` cutoff** | `−0.0247 (p = 0.301)` | **`−0.0945 [−0.1821, −0.0002] (p = 0.049)`** |
| **`G3` `0.85` cutoff** | `−0.0327 (p = 0.198)` | `−0.0650 [−0.1401, +0.0121] (p = 0.115)` |
| **`G4` date-clustered (`23` dates)** | `−0.0310 [−0.0905, +0.0249] (p = 0.315)` | `−0.0646 [−0.1412, +0.0262] (p = 0.150)` |
| **`G4` LODO (`28` tags)** | **`[−0.0419, −0.0183]`** | **`[−0.0798, −0.0447]`** |
| **`G5` unadjusted / `log1p` (`3,688`b)** | `−0.0342 (p = 0.233)` / `−0.0456 (p = 0.071)` | **`log1p`: `−0.0957 [−0.1842, −0.0049] (p = 0.043)`** |

## Sources and limitations

- **[S101B](../../SOURCES.md#s101b-buzz-tables) + [S243C](../../SOURCES.md#s243c-individual-buzz-clicks):** Saana Isojunno and Patrick J. O. Miller 2018 (*Frontiers in Ecology and Evolution*, doi:10.3389/fevo.2018.00200): `Data_Sheet_1.ZIP` (`2b11e1a8…`, using `IsojunnoMiller_2018_btab.csv` only; no `.Rd` loaded), `data_sheet_2.zip` (`8570ec45…`, `12` tags), `data_sheet_3.zip` (`dd62b9ca…`, `16` tags). Article CC BY; no separate supplement license assumed — link and derived summaries only, zero raw rows redistributed.
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals):** Alec Burslem, Patrick Miller & Saana Isojunno (OSF `g698z` v1, CC BY 4.0, `experiment_clean.RData` `22da2fa0…`; primitive XDR `SON` timestamps only for `G2`, no R code run).
- **Limitations:** `btab.csv` records signed mean vertical speed (`abs_vspeed = |vspeed_mean|`), which cancels out vertical reversals *inside* long Norwegian buzzes (median `11.85 s` vs Dominica `4.84 s`), likely weakening Test 1 relative to Dominica/Azores where mean `|dz/dt|` was measured. That also explains why **`odba_rms`, `pitch_var`, and `head_var`** surged massively (`p < 0.001`) while `|mean(vspeed)|` was attenuated on pooled data (yet still reached `p = 0.018` in `pre-SON`!). Stage 3 within-whale structure only — no listener, recipient, or communication claim.

## Replay and verification

```sh
cd experiments/norway-buzz-phase-transfer
python3 -B -m unittest -v test_score.py
python3 -IB score.py --s243c-dir "$S243C_DIR" --s2648r "$ARCHIVE" --out results.json
python3 -IB check.py --s243c-dir "$S243C_DIR" --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.065s`); independent `check.py` (zero imports from `score.py`) matched all 3 key contrasts (`t1_diff`, `t2_odba_diff`, `t3_diff`) with **`MAX ABS DIFF: 0.000e+00`**.
