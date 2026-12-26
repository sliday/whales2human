# Global Replication and Acoustic Content of Short vs. Long Transit Click Pauses (`S429C` + `S2648R`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/global-pause-duration-regimes`
**Stage:** Stage 3 (within-whale diving kinematics & acoustic content; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/global-pause-duration-regimes/plan.md) (commit `1d6f41a6f`, before any scoring)
**Verdicts:** **`PARTIAL_REPLICATION`** (non-`S06` global kinematics) · **`MIXED_ACOUSTIC`** (`S2648R` acoustic content)

> **Plain-language summary.** On our sibling branch [`research/pause-phase-and-duration`](https://github.com/sliday/whales2human/tree/research/pause-phase-and-duration) (`833997fd2`), long `> 8.0 s` transit click pauses in Dominica `S06` happened shallower (`−31.1 m`) and faster vertically (`+0.103 m/s`) than short `(5.0, 8.0] s` pauses, with much less `ODBA` drop (`−18%` vs `−54%`). Testing those frozen predictions on **`111` completely unexposed non-`S06` `S429C` tags** (`90` dates, `11,512` pauses) **replicates the shallower depth globally (`−35.13 m`, `p_tag = 0.0009`, `date p = 0.0015`)** — driven by descent (`−58.21 m`, `date p = 0.0002`) — while the speed increase does not survive `100 m` depth matching (`dm_v_pre = +0.0416, p = 0.1862`). Crucially, **`S2648R` human annotations across `37` Norwegian tags (`30` dates) invert the "long pauses are buzzes" hypothesis:** short `(5.0, 8.0] s` pauses hold **`36.6%` feeding buzzes** vs only **`20.2%`** in long `> 8.0 s` pauses (`−16.32 pp, p = 0.0005`), while long pauses are **`75.6%` pure silence** (`+14.67 pp, p = 0.0018`) and **`5.2×` richer in `SC`/`CODA` (`2.78%` vs `0.53%, p = 0.0001`)**. Removing all buzzes/codas/omissions leaves pure-silent long pauses **no shallower (`+11.7 m, p = 0.6567`) and *slower* vertically after depth matching (`dm_v_in = −0.1331 m/s, p = 0.0055`)**. **Stage 3 within-whale finding only — zero listener claim, no discovery or progress-bar change.**

## 1. Out-of-Sample Global Kinematics (`111` Non-`S06` `S429C` Tags, `90` Dates)

Excludes all `28` `S06` IDs (incl. `sw16_134a`, `sw16_134ad`, `sw15_078b`) plus `sw19_243a` (duplicate) and `sw05_199a` (`+19,436.768 s` clock shift). Paired tag contrasts **`long (> 8.0 s) − short (5.0, 8.0] s`**:

| Cohort | Tags / Dates (`short / long`) | `d_depth` (m) | `p_tag` / `date p` | `d_v_pre` (m/s) | `p_tag` / `date p` | Depth-matched `dm_v_pre` | `d_v_in` (m/s) | Depth-matched `dm_v_in` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **PRIMARY (all non-`S06`)** | `111 / 90` (`3,705 / 7,807`) | **`−35.13`** (`[−55.04, −17.19]`, `73/111` neg) | **`0.0009` / `0.0015`** | `+0.0512` (`[−0.0017, +0.1042]`) | `0.0622` / `0.3210` | `+0.0416` (`p = 0.1862`) | `+0.0664` (`p = 0.0274`) | `+0.0247` (`p = 0.4414`) |
| **`G1` Ascent** | `85 / 71` (`1,191 / 2,842`) | `−5.86` | `0.6275` / `0.7645` | `+0.0396` | `0.3473` / `0.9299` | `+0.0733` (`p = 0.0658`) | `+0.0774` (`p = 0.0816`) | `+0.0534` (`p = 0.2619`) |
| **`G1` Descent** | `111 / 90` (`2,510 / 4,893`) | **`−58.21`** (`[−81.90, −36.59]`, `76/111` neg) | **`0.0001` / `0.0002`** | `+0.0802` | `0.0130` / `0.1064` | `+0.0149` (`p = 0.6766`) | `+0.0753` (`p = 0.0219`) | `−0.0121` (`p = 0.7470`) |
| **`G3` Non-Norway** | `74 / 61` (`1,656 / 1,401`) | **`−29.91`** (`[−52.03, −8.51]`) | **`0.0082` / `0.0137`** | `+0.0680` | `0.0432` / `0.0956` | `+0.0455` (`p = 0.3271`) | `+0.0963` (`p = 0.0082`) | `+0.0469` (`p = 0.2925`) |
| **Norway `PURE_SILENT` only** | `37 / 30` (`1,359 / 5,168`) | `+11.70` | `0.6567` / `0.3310` | `+0.0025` | `0.9678` / `0.3229` | **`−0.0979`** (`p = 0.0310`) | `−0.0043` (`p = 0.9481`) | **`−0.1331`** (`p = 0.0055`) |

- **Date-clustered primary depth shift:** `−31.33 m` (`57/90` dates negative, `p = 0.0015`); descent `−52.87 m` (`59/90`, `p = 0.0002`).
- **Key confounding resolved:** The apparent raw speed increase on descent (`d_v_pre = +0.0802`, `d_v_in = +0.0753`) disappears completely after `100 m` depth matching (`dm_v_pre = +0.0149, p = 0.6766`; `dm_v_in = −0.0121, p = 0.7470`). And once Norwegian buzzes/codas/omissions are stripped out, depth-matched vertical speed actually **flips negative** (`dm_v_in = −0.1331 m/s, p = 0.0055`) — longer pure-silent pauses descend/ascend **more slowly**.

## 2. Human-Annotated Acoustic Content (`S2648R`, `37` Norwegian Tags, `30` Dates)

Primitive XDR vector read only (zero R code executed), exact `tol = 1.0 s` priority (`buzz > sc_coda > rc_omit >= 50% > pure_silent`):

| Subset | Category | Short `(5.0, 8.0] s` | Long `> 8.0 s` | `long − short` (95% CI) | `p_tag` | `date p` |
| --- | --- | --- | --- | --- | --- | --- |
| **All dives** (`2,082 / 6,505`) | **`buzz`** | **`36.56%`** | `20.24%` | **`−16.32 pp`** (`[−24.65, −8.44]`) | **`0.0005`** | `0.0027` |
| **All dives** | **`sc_coda`** | `0.53%` | **`2.78%`** | **`+2.25 pp`** (`[+1.43, +3.28]`) | **`0.0001`** | `0.0001` |
| **All dives** | `rc_omit` | `1.97%` | `1.36%` | `−0.61 pp` (`[−1.50, +0.11]`) | `0.1567` | `0.0948` |
| **All dives** | **`pure_silent`** | `60.94%` | **`75.61%`** | **`+14.67 pp`** (`[+6.13, +23.26]`) | **`0.0018`** | `0.0127` |
| **Pre-`SON` only** (`1,259 / 4,142`) | **`buzz`** | **`33.67%`** | `19.97%` | **`−13.70 pp`** (`[−22.52, −5.53]`) | **`0.0029`** | `0.0165` |
| **Pre-`SON` only** | **`sc_coda`** | `0.89%` | **`3.36%`** | **`+2.48 pp`** (`[+1.40, +3.74]`) | **`0.0001`** | `0.0001` |
| **Pre-`SON` only** | `rc_omit` | `1.79%` | `1.11%` | `−0.69 pp` (`[−1.57, +0.07]`) | `0.1201` | `0.0698` |
| **Pre-`SON` only** | **`pure_silent`** | `63.65%` | **`75.56%`** | **`+11.91 pp`** (`[+3.36, +20.48]`) | **`0.0118`** | `0.0485` |

- **Why this sharpens our Iteration 36 `S06` finding:** Because `S06` lacked `BUZZ` annotations, short `(5.0, 8.0] s` pauses there likely mix pure-silent rest-glides **and** foraging buzzes (note a whale often slows/coasts right at terminal buzz capture — matching the `−54%` `ODBA` plunge in `S06`!). However, **Azores `sw17_196a` (`G4` in `833997fd2`) *did* exclude buzzes** and still showed `long` dropping less in `dpitch` (`−0.4475` vs `−0.7827`, `diff = +0.3352`), so buzzes alone do not explain the entire regime gap across oceans.
- **Note on `37` vs `38` Norwegian tags:** One of the `38` aligned `S2648R` tags lacked paired events holding both short and long pauses under the `15.0 s` active-context rule (all `37` remaining tags represent all `30` dates).

## Strongest limitations and next decisive test

1. **No `S06` buzz exclusion yet:** `S429C` `clall.txt` does not label feeding buzzes, so the `111` global tags and Dominica `S06` mix buzzes and pure-silent pauses (`36.6%` vs `20.2%` buzzes in Norway!). Filtering `S06` against published Dominica buzz annotations (e.g., `S590Z` Zaffina et al. 2026) directly resolves whether `S06`'s `LONG_LESS_GLIDE` (`+0.5752`) survives pure-silence filtering.
2. **Global speed increase is depth-confounded:** `dm_v_pre` and `dm_v_in` are null globally (`p = 0.19 / 0.44`) and **reverse negatively** on Norwegian pure-silent pauses (`−0.1331 m/s, p = 0.0055`).
3. **Zero listener claim:** Stage 3 within-whale kinematics and acoustic-state composition only.

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/global-pause-duration-regimes/test_score.py
python3 -IB experiments/global-pause-duration-regimes/score.py \
  --clall /path/to/clall.txt --s2648r /path/to/experiment_clean.RData \
  --out experiments/global-pause-duration-regimes/results.json
python3 -IB experiments/global-pause-duration-regimes/check.py \
  --clall /path/to/clall.txt --s2648r /path/to/experiment_clean.RData \
  --results experiments/global-pause-duration-regimes/results.json
```

- `test_score.py`: **`4 / 4 OK`**.
- `check.py` (zero imports from `score.py`): exact counts (`3,705` short, `7,807` long), **`MAX ABS DIFF: 0.000e+00`** across all `5` verified statistics (`d_depth`, `d_v_pre`, `d_v_in`, `d_buzz`, `d_pure_silent`).
- Results file: [`results.json`](../../experiments/global-pause-duration-regimes/results.json).

## Sources

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) — Marques et al. and original tag/annotation teams (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- [S2648R](../../SOURCES.md#s2648r-norway-tag-annotations) — OSF `g698z` v1, CC BY 4.0 (`experiment_clean.RData`, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`; primitive XDR vectors only, no R code run).
