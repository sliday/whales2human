# Norway Sonar Asymmetry & Deployment-Time Placebo (`NO_ARCHIVE_SONAR_EFFECT`)

When we moved from `600 s` click-gap segments to the depth- and UTC-verified archive dive boundaries from [T-2960 follow-up · `transit-dive-boundaries`](../current/transit-dive-boundaries.md) (`#3146`), Norway's apparent post-sonar jump in ascent click-gap asymmetry **collapsed from `+10.17 pp` to `−0.07 pp` (`p_tag = 0.9851`, `p_date = 0.9864`)**. Unexposed deployments in both the global `S429C` archive (`74` tags, `422` dives) and never-exposed Norwegian `S2648R` tags (`8` tags, `85` dives) also showed **no positive deployment-time drift** (`−2.06 pp` and `−2.39 pp`, both leaning slightly negative).

@sliday with Gemini · Branch [`research/norway-sonar-time-placebo`](https://github.com/sliday/whales2human/tree/research/norway-sonar-time-placebo) · 2026-12-26 · [Frozen plan](../../experiments/norway-sonar-time-placebo/plan.md) at `5b1a83247` · [Results JSON](../../experiments/norway-sonar-time-placebo/results.json)
**Stage:** Stage 3 (within-whale disturbance vs deployment-time control; zero listener claim; no discovery or progress-bar change)

## Why we ran this test

In our sibling branch [`research/norway-sonar-pause-asymmetry`](https://github.com/sliday/whales2human/tree/research/norway-sonar-pause-asymmetry) (`2dea41055`, `MIXED_OR_INCONCLUSIVE`), paired `600 s` segments across `18` Norwegian tags showed `d_total = pf_asc − pf_desc` (`dt > 2.50 s` in the `<= 0.75 * max_z` transit band) rising from `+19.11 pp` pre-`SON` to `+29.28 pp` post-`SON` (**`+10.17 pp [+2.28, +19.36]`, `p_tag = 0.0284`, date `p = 0.0215`**), with late `> 6 h` dives still `+9.80 pp (p = 0.0361)`. Because post-`SON` dives always occur *later in a tag deployment* than pre-`SON` dives, two rivals had to be separated: (1) **deployment-time / fatigue / diel drift**, and (2) **a persistent post-sonar shift** — while also replacing `600 s` gap-merged segments with `#3146`'s depth-verified `S2648R` archive `dtab` dive boundaries.

## Primary comparison (Arms A, B, and C)

| Arm | Definition & unit | Early / Pre `d_total` | Late / Post `d_total` | Paired delta (95% CI) | Pos / Neg | `p_tag` | `p_date` (`tg[:8]`) | Tag-FE `t_hours` (pp/hr, 95% CI) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **A (global placebo)** | Non-`S2648R` `S429C`, `600 s`, `74` tags / `422` dives / `54` dates | `+8.34 pp` | `+6.28 pp` | `−2.06 pp [−6.08, +1.63]` | `35 / 39` | `0.3185` | `0.4440` | `−0.350 [−0.956, +0.159]` |
| **B (Norway `no-SON` placebo)** | `#3146`-screened `S2648R` archive, `8` tags / `85` dives / `8` dates | `+18.59 pp` (`8/8`) | `+16.20 pp` (`8/8`) | `−2.39 pp [−5.68, +0.55]` | `2 / 6` | `0.2500` | `0.2500` | `−0.341 [−1.100, +0.078]` |
| **C (Norway `SON` paired)** | `#3146`-screened `S2648R` archive, `20` tags / `123` pre / `175` post (`11` strad excl.), `20` dates | `+18.33 pp` (`18/20`) | `+18.26 pp` (`18/20`) | **`−0.07 pp [−7.89, +7.61]`** | `10 / 10` | **`0.9851`** | **`0.9864`** | `−0.992 [−2.692, +0.721]` |

**Verdict by frozen plan: `NO_ARCHIVE_SONAR_EFFECT`** (Arm C `delta_d_total = −0.07 pp < +5 pp` and `p_tag = 0.9851 > 0.05`). On UTC start-day clustering (`delta_d_total_utc_day`), Arm C was identical (`−0.07 pp [−7.91, +7.33]`, `p = 0.9871`).

### Arm C leg and neutral 4-way gap-label decomposition

Following [T-2960 follow-up · `transit-dive-boundaries`](../current/transit-dive-boundaries.md) (`#3146`), unmarked detection gaps are labeled **`unmarked`** (meaning no overlapping archive sound label — **not** verified acoustic silence).

| Component (`post − pre`, `20` tags) | Mean (pp) | 95% tag-bootstrap CI | Pos / Neg | `p_tag` |
| --- | ---: | ---: | ---: | ---: |
| `delta_pf_asc` | `+0.48` | `[−7.43, +7.89]` | `9 / 11` | `0.9036` |
| `delta_pf_desc` | `+0.55` | `[−4.22, +4.69]` | `11 / 9` | `0.8200` |
| `d_buzz` (`BUZZ` / `BUZZ?`) | `−0.44` | `[−1.51, +0.59]` | `10 / 10` | `0.4322` |
| `d_sc_coda` (`SC` / `CODA`) | `+0.04` | `[−3.61, +3.29]` | `7 / 10` | `0.9872` |
| `d_rc_omit` (`RC`, `>= 50%` overlap) | `−0.23` | `[−1.07, +0.45]` | `9 / 8` | `0.6681` |
| `d_unmarked` (no label; not verified silence) | `+0.56` | `[−6.16, +7.42]` | `11 / 9` | `0.8772` |

### Why Iteration 41's `+10.17 pp` jump vanished under archive dive boundaries

In `G3` (`600 s` segments, reproducing Iteration 41 verbatim), `18` paired tags kept `60` pre / `112` post dives (`13` straddling) and showed `pre = +19.11 pp` → `post = +29.28 pp` (`delta = +10.17 pp [+2.18, +19.15]`, `13/18`, `p_tag = 0.0315`, `p_date = 0.0219`). Under `#3146`-screened archive `dtab` dive boundaries (Arm C), `pre` stayed virtually identical (`+18.33 pp` vs `+19.11 pp`), while **archive boundaries recovered `63` additional post-`SON` dives (`175` vs `112`)** that `600 s` gap-merging had fused or shifted, bringing `post` back down to **`+18.26 pp`**. Neither sonar exposure nor deployment-time drift explains Norway's `+18 pp` ascent-minus-descent click-gap asymmetry — it is already present on never-exposed `no-SON` tags (`+18.59 pp` early, `+16.20 pp` late, `8/8` positive in both halves) and pre-`SON` dives (`+18.33 pp`, `18/20`).

Note also the collinearity between `is_post` and `t_hours` inside the tag-FE model: `β_step = +10.62 pp [−5.63, +26.22] (boot p = 0.217)` offsets a negative linear trend `β_time = −0.992 pp/hr [−2.692, +0.721] (boot p = 0.312)`. Adding diel UTC harmonics (`G1`) leaves both virtually unchanged (`β_step = +10.84 pp [−6.38, +27.03]`, `β_time = −0.924 pp/hr`). Because `G2` shows `post-only` dives leaning negative over time (`−1.89 pp/hr [−3.90, +0.05]`, `boot p = 0.060`, `19`t / `174`d) while `pre-only` is flat (`+0.11 pp/hr`, `p = 0.849`, `18`t / `121`d), a *transient* acute post-`SON` bump that decays back toward baseline over subsequent hours cannot be ruled out by the wide tag-FE interval (`[−5.63, +26.22] pp`) — even though the *pooled* archive `post − pre` contrast is zero (`−0.07 pp`).

## Secondary checks (`G1`–`G6`)

| Guard | Result |
| --- | --- |
| **`G1` diel (`cos_h`, `sin_h`)** | Arm C `β_step = +10.84 pp [−6.38, +27.03]`, `cos_h = −1.52 pp (p = 0.658)`, `sin_h = −1.20 pp (p = 0.729)`. Arm B `t_hr = −0.275 pp/hr (p = 0.458)`. |
| **`G2` within-period slopes** | Arm C `pre-only` (`18`t / `121`d): `+0.112 pp/hr [−1.76, +2.16] (p = 0.849)`; `post-only` (`19`t / `174`d): `−1.887 pp/hr [−3.90, +0.05] (p = 0.060)`. `G3` `600 s`: `pre +1.09`, `post −0.37 pp/hr`. |
| **`G3` `600 s` continuity** | `18`t, `60`/`112`d (`13` strad): `delta = +10.17 pp [+2.18, +19.15] (13/18, p_tag = 0.0315, p_date = 0.0219)`; `FE β_step = +11.84 pp [−2.32, +26.95] (p = 0.117)`, `t_hr = −0.012 pp/hr (p = 0.974)`. |
| **`G4` unscreened archive** | Excl. only duplicate `sw19_243a`: `no-SON` (`11`t / `102`d) `delta = −3.76 pp [−8.31, +0.28] (p = 0.1436)`; `SON` (`24`t / `141`pre / `229`post) `delta = −1.52 pp [−8.25, +5.42] (10/24, p = 0.6640)`, `FE β_step = +6.03 pp [−7.50, +19.31]`. |
| **`G5` leave-one-date-out** | Arm C `delta` range `[−1.84, +1.79] pp`; `FE β_step` range `[+4.01, +15.20] pp`. |
| **`G6` Arm A by prefix** | `pm` (`11`t): `−10.78 pp [−19.87, −2.10] (p = 0.0557)`; `sw01-sw03` (`19`t): `−4.21 pp (p = 0.4637)`; `sw14-sw17` (`24`t): `−0.17 pp (p = 0.9367)`; `sw18-sw21` (`20`t): `+2.52 pp (p = 0.5247)`. |

### Arm C per-tag spread (`20` `#3146`-screened tags)

Individual paired differences span **`−35.51 pp` to `+33.56 pp`** (`10` positive, `10` negative), illustrating why small subsets or `600 s` dive merging shift the mean sharply:

- Largest **negative** shifts: `sw19_253c` (`1` pre `+65.9%` → `14` post `+30.4%`, **`−35.51 pp`**), `sw09_141a` (`2`→`8`, `−25.55 pp`), `sw17_191a` (`14`→`6`, `−24.70 pp`), `sw19_248b` (`7`→`19`, `−21.68 pp`), `sw17_188a` (`7`→`17`, `−13.58 pp`).
- Largest **positive** shifts: `sw19_241a` (`5` pre `+1.4%` → `16` post `+34.9%`, **`+33.56 pp`**), `sw19_259b` (`15`→`4`, `+21.38 pp`), `sw17_180a` (`4`→`7`, `+20.84 pp`), `sw19_254a` (`9`→`18`, `+18.05 pp`), `sw09_160a` (`3`→`12`, `+17.85 pp`).

*(All `20` per-tag entries are saved in [`results.json`](../../experiments/norway-sonar-time-placebo/results.json).)*

## Sources and limitations

- **[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales):** Tiago A. Marques and original field/annotation teams (2024 supplement `clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`). No raw rows redistributed; no clear reuse license on the file.
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals):** Alec Burslem, Patrick Miller and Saana Isojunno (OSF `g698z` v1, CC BY 4.0; `experiment_clean.RData`, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`). Primitive XDR vectors only; zero R code executed.
- **Limitations:** Missing archive sound labels cannot verify acoustic silence (`unmarked` ≠ silent). `#3146`'s screen rejected `13` of `45` deployments (exact match to `#3146`). Two-parameter tag-FE OLS cannot rule out a *short-lived* acute sonar jump that decays over subsequent hours (`post-only` slope `−1.89 pp/hr, p = 0.060`), so the next decisive test on Norwegian archive dives would compare **the single first post-`SON` dive** against pre-`SON` baseline paired with matched elapsed-time decay windows on `no-SON` tags — or inspect continuous audio/kinematics on unexposed encounters.

## Replay and verification

```sh
cd experiments/norway-sonar-time-placebo
python3 -B -m unittest -v test_score.py
python3 -IB score.py --clall "$CLICKS" --s2648r "$ARCHIVE" --out results.json
python3 -IB check.py --clall "$CLICKS" --s2648r "$ARCHIVE" --results results.json
```

Verified: `test_score.py` `4/4 OK`; independent `check.py` (zero imports from `score.py`) matched all 8 key quantities (`arm_a_n`, `arm_a_delta`, `arm_b_n`, `arm_b_delta`, `arm_c_n`, `arm_c_delta`, `arm_c_beta_step`, `arm_c_beta_time`) with **`MAX ABS DIFF: 0.000e+00`**.
