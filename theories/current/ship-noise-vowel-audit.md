# T-345 - Depth transition of S58B coda vowels (a/i) and S82R ship-noise (URN) confounding audit

**Status.** Exploratory measurement, confounding, and data-integrity audit (no discovery in [README.md](../../README.md) changed).

- **Owner:** `@antonakulov`
- **Plan (original `b33f420` preserved verbatim + dated post-outcome log):** [experiments/ship-noise-vowel-depth-plan.md](../../experiments/ship-noise-vowel-depth-plan.md)
- **Replay script:** [experiments/ship_noise_vowel_audit.py](../../experiments/ship_noise_vowel_audit.py)
- **Sources:** [S82R](../../SOURCES.md#s82r-recording-identifiers) (`Results.xlsx`, SHA-256 `eafc86ec...`, and `codasp_w_urn.csv`, SHA-256 `7da160c7...`), [S58B](../../SOURCES.md#s58b-spectral-labels) (`codamd.csv`, SHA-256 `e3fc6b40...`; `1,375/1,375` exact `codanum`, `handv`, `codatype`, and `Duration` parity with `codasp_w_urn.csv`), [S182C](../../SOURCES.md#s182c-click-spectra) (Beguš et al. 2025, *Open Mind*), and [S06](../../SOURCES.md#s06-depth-and-posture) v2 (23 matched DTAG `.mat` files, reading exact per-file `fs` including the `12.5 Hz` tags audited in [#295](https://github.com/DenisSergeevitch/whales2human/pull/295)).
- **Related tracks:** Directly informs [T-58](spectral-entry.md), [T-82](../failed/later-repertoire.md), [#244](https://github.com/DenisSergeevitch/whales2human/pull/244) (shared dive state), [#293](https://github.com/DenisSergeevitch/whales2human/pull/293) (cross-tag vowel disagreement), and [#295](https://github.com/DenisSergeevitch/whales2human/pull/295).

## One-sentence takeaway

Across the `1,375` Dominica focal codas shared by `S58B` and `S82R` (7 development dates `< 2015-04-01` plus 5 already-scored later dates `>= 2015-04-01`), the `a`/`i` coda-vowel distinction shifts strongly with whale depth even strictly within the single `1+1+3` coda type (`35.5%` shallow `< 20 m` to `95.4%` deep `>= 40 m`, `p = 5.49e-53`; development dates `169/446 = 37.9%` to `164/171 = 95.9%`; later dates `0/30` to `24/26 = 92.3%`; excluding `sw061b` `166/352 = 47.2%` to `65/71 = 91.5%`), which heavily confounds unadjusted `S82R` ship-noise (`URN`) contrasts (`URN = 1` occurs 5.2x deeper and 4.3x faster vertically, `p = 1.75e-36`) while leaving any moderate residual within-tag `URN` effect on manual labels unresolved (`bout-boot p = 0.132` vs `date-boot p = 0.012`; automatic labels null throughout, `p = 0.238-0.288`).

## 1. Primary finding: robust depth transition of `S58B` `a`/`i` coda vowels within `1+1+3`

Joining `codasp_w_urn.csv` (`1,375/1,375` exact parity with `S58B` `codamd.csv`) to `S06` DTAG pressure `p` and vertical velocity `dp/dt` (`n = 1,114` rows with manual `handv` in `{a, i}` and `URN` in `{0, 1}` across 12 already-examined dates):

- **All 12 examined dates (`n = 1,114`):** `a`-codas (`n = 725`) have median depth **`82.4 m`** (`abs(dp/dt) = 0.930 m/s`) vs `i`-codas (`n = 389`) at **`6.8 m`** (`abs(dp/dt) = 0.164 m/s`); Mann-Whitney `p = 5.01e-101` (depth) and `p = 2.95e-47` (`abs(dp/dt)`).
- **Development dates (`< 2015-04-01`, 7 dates, `n = 934`) vs already-scored later dates (`>= 2015-04-01`, 5 dates, `n = 180`):** Five of the 12 dates (`2015-04-01` onward) were already scored in earlier repository work and are **not** fresh out-of-sample evidence. Reported separately:
  - *Development dates (`n = 934`, `a = 594`, `i = 340`):* median depth **`71.9 m`** (`a`) vs **`6.9 m`** (`i`); leave-one-date-out (LODO) cross-validation using only `log(1 + depth/10)` reaches **`77.7%` pooled (`78.4%` equal-date mean)** vs `63.6%` majority baseline.
  - *Already-scored later dates (`n = 180`, `a = 131`, `i = 49`):* median depth **`104.4 m`** (`a`) vs **`2.6 m`** (`i`).
  - *Across all 12 already-examined dates:* single-predictor LODO cross-validation accuracy is **`78.4%` pooled (`83.4%` equal-date mean)** on `handv` vs **`65.1%`** majority baseline (`83.7%` in-sample; `77.6%` pooled / `81.2%` equal-date LODO CV on `autovbycoda`). Because all 12 dates are previously inspected recordings, LODO summarizes within-archive cross-date consistency rather than fresh out-of-sample generalization.
- **Holds strictly within the single `1+1+3` coda type across development dates, later dates, and without `sw061b` (`5R1` untestable near surface):** Because `5R1` makes up `~38%` of deep codas and has almost no shallow occurrences (`n = 1` shallow), pooled depth comparisons partly mix coda types. In addition, tag `sw061b` (ATWOOD) supplies `126 / 197` deep `1+1+3` codas. Restricting strictly to `1+1+3` codas preserves the shallow-to-deep transition (`< 20 m` vs `>= 40 m`) across every split:

| Subset (strictly `1+1+3` codas) | Shallow (`< 20 m`) `% a` | Deep (`>= 40 m`) `% a` | Fisher `p` |
| --- | --- | --- | --- |
| All 12 dates (`URN` in `{0, 1}`) | `169 / 476` (`35.5%`) | `188 / 197` (`95.4%`) | `5.49e-53` |
| **Development dates only (`< 2015-04-01`, 7 dates)** | **`169 / 446` (`37.9%`)** | **`164 / 171` (`95.9%`)** | **`5.52e-45`** |
| **Later already-scored dates (`>= 2015-04-01`, 5 dates)** | **`0 / 30` (`0.0%`)** | **`24 / 26` (`92.3%`)** | **`7.46e-14`** |
| **Excluding `sw061b` (all 12 dates)** | **`166 / 352` (`47.2%`)** | **`65 / 71` (`91.5%`)** | **`3.70e-13`** |
| **Development dates excluding `sw061b`** | **`166 / 322` (`51.6%`)** | **`41 / 45` (`91.1%`)** | **`1.05e-07`** |
| Quiet `1+1+3` only (`URN = 0`) | `143 / 405` (`35.3%`) | `115 / 121` (`95.0%`) | `4.59e-35` |
| Excluding dual-focal `BOTH_1` calls | `157 / 459` (`34.2%`) | `176 / 185` (`95.1%`) | `1.81e-51` |

Every qualifying tag with `>= 5` shallow and `>= 5` deep `1+1+3` codas shifts toward `a` at depth (`5 / 5` tags; bout-clustered depth slope 95% CI `[+1.86, +4.92]`). `5R1` and `5R3` lack shallow observations and are untestable on their own.

- **Symmetric across descent, ascent, and level swimming:**

| Vertical phase (`S06` `dp/dt`) | Shallow (`< 20 m`) `% a` | Deep (`>= 40 m`) `% a` |
| --- | --- | --- |
| Descending (`dp/dt > +0.3 m/s`) | `13 / 49` (`26.5%`) | `356 / 376` (`94.7%`) |
| Ascending (`dp/dt < -0.3 m/s`) | `12 / 53` (`22.6%`) | `114 / 118` (`96.6%`) |
| Level (`abs(dp/dt) <= 0.3 m/s`) | `169 / 445` (`38.0%`) | `32 / 34` (`94.1%`) |

*Competing mechanisms:* Descent/ascent/level symmetry rules out dive-initiation context alone, but at least three mechanisms remain consistent with a depth transition: (i) hydrostatic pressure on nasal air sacs, (ii) shallow surface-reflection and multipath acoustics near `< 20 m`, and (iii) behavioral dive state (as flagged in [#244](https://github.com/DenisSergeevitch/whales2human/pull/244)). In addition, [#293](https://github.com/DenisSergeevitch/whales2human/pull/293) documents cross-tag vowel disagreement on identical shared codas (including `4/5` shared `1+1+3` codas on `sw090a/b` labeled `a` on one tag and `i` on the other), underscoring that receiver geometry and propagation path also affect spectral categories.

- **Within-tag transitions (`< 20 m` vs `>= 40 m`, `>= 5` codas each):** **`8 / 8` tags (`6` named whales: ATWOOD, FORK, LAIUS, PINCHY, SOPH, TBB)** shift toward `a` at depth overall (`7 / 7` tags strictly under `URN = 0`; `7 / 7` tags excluding dual-focal `BOTH_1` calls; `6 / 6` excluding `BOTH_1` under `URN = 0`):

| Tag (Whale) | `< 20 m` (`% a`) | `>= 40 m` (`% a`) | Shift |
| --- | --- | --- | --- |
| `sw061b` (ATWOOD) | `5 / 145` (`3.4%`) | `194 / 197` (`98.5%`) | `+95.0 pp` (`URN=0`: `0.9% -> 98.5%`) |
| `sw085a` (FORK) | `94 / 158` (`59.5%`) | `22 / 22` (`100.0%`) | `+40.5 pp` |
| `sw090a` (PINCHY) | `40 / 102` (`39.2%`) | `36 / 36` (`100.0%`) | `+60.8 pp` |
| `sw090b` (FORK) | `4 / 14` (`28.6%`) | `17 / 17` (`100.0%`) | `+71.4 pp` |
| `sw091a` (TBB) | `0 / 8` (`0.0%`) | `28 / 41` (`68.3%`) | `+68.3 pp` |
| `sw100b` (SOPH) | `0 / 14` (`0.0%`) | `14 / 14` (`100.0%`) | `+100.0 pp` |
| `sw119b` (TBB) | `16 / 24` (`66.7%`) | `29 / 29` (`100.0%`) | `+33.3 pp` |
| `sw134a` (LAIUS, `12.5 Hz` S06) | `3 / 9` (`33.3%`) | `5 / 5` (`100.0%`) | `+66.7 pp` |

- **Key counterexample (`sw091a/b` bout 13 two-whale duet):** Out of `528` codas at `>= 40 m`, `26` (`4.9%`) are labeled `i`. Ten of those `26` occur during a deep duet (`138-199 m`, depth gap `1-3 m`, matched descent speed) between TBB (`sw091a`: `10/10` `i`, `URN = 0`, after producing `6/6` `a` at `100-124 m` just `13 s` earlier) and SAM (`sw091b`: `12/12` `a`, `URN = 1`). This duet is both a direct counterexample to a deterministic pressure-only rule and shows that the deep `URN` contrast on `sw091` is completely confounded with whale/tag identity. Remaining deep `i` clusters occur in `sw106a` bout 7 (`4`), `sw091a` bout 6 (`3`), `sw061b` bout 11 (`2`), and `sw100a` bout 4 (`2`).

### What this audit adds to Beguš et al. (2025, *Open Mind*)

Beguš et al. (2025, [S182C](../../SOURCES.md#s182c-click-spectra), DOI `10.1162/OPMI.a.252`; labels in [S58B](../../SOURCES.md#s58b-spectral-labels)) characterized the `a`/`i` spectral formant patterns across Dominica codas from acoustic recordings without conditioning those labels on continuous DTAG pressure/vertical-velocity traces (`S06`) or auditing the linked `S82R` ship-noise (`URN`/`AIS`) metadata. Joining `S58B` directly to `S06` v2 adds four empirical constraints for downstream studies of coda vowels: (1) a steep shallow-to-deep shift strictly within `1+1+3` that persists on development dates alone, on later dates, without `sw061b`, across `5/5` qualifying tags, and symmetrically during descent, ascent, and level swimming; (2) an explicit deep-water counterexample (`sw091a/b` bout 13 duet at `138-199 m`) proving depth is not a deterministic rule; (3) quantitative evidence that unadjusted `S82R` `URN` contrasts on `a`/`i` are heavily confounded by depth and vertical speed; and (4) identification of `51` `BOTH_1` dual-focal duplicates, `1-hour` `TagOnTime` offsets, and `17` `#NUM!` formula overflows in `S82R`.

## 2. Sensitivity audit of `S82R` `URN` labels: depth/speed confounding and unresolved residual effect

Across all `1,398` labeled focal codas joined to `S06`, `URN = 1` codas occur **5.2x deeper** and **4.3x faster vertically** than `URN = 0` codas (raising hydrodynamic flow-noise and deep-dive confounding risks):

- `URN = 0` (`n = 922`): median depth **`15.9 m`**, median `abs(dp/dt)` **`0.253 m/s`**.
- `URN = 1` (`n = 476`): median depth **`82.7 m`**, median `abs(dp/dt)` **`1.077 m/s`**.
- Mann-Whitney `p = 1.57e-20` (depth), **`p = 1.75e-36`** (`abs(dp/dt)`), and `p = 1.075e-13` (unadjusted coda duration).

### Stratified contrasts (`handv`)

| Stratum | `URN = 0` (`% a`) | `URN = 1` (`% a`) | Diff | Fisher `p` |
| --- | --- | --- | --- | --- |
| Unadjusted (all `n = 1,114`) | `442 / 758` (`58.3%`) | `283 / 356` (`79.5%`) | `+21.2 pp` | `1.71e-12` |
| Shallow (`< 25 m`) | `174 / 468` (`37.2%`) | `29 / 93` (`31.2%`) | `-6.0 pp` | `0.290` |
| Mid (`25-100 m`) | `105 / 111` (`94.6%`) | `116 / 119` (`97.5%`) | `+2.9 pp` | `0.320` |
| Deep (`>= 100 m`) | `163 / 179` (`91.1%`) | `138 / 144` (`95.8%`) | `+4.8 pp` | `0.120` |
| Slow (`abs(dp/dt) < 0.4 m/s`) | `206 / 476` (`43.3%`) | `28 / 78` (`35.9%`) | `-7.4 pp` | `0.266` |
| Fast (`abs(dp/dt) >= 0.8 m/s`) | `176 / 198` (`88.9%`) | `230 / 249` (`92.4%`) | `+3.5 pp` | `0.248` |

Deep (`>= 100 m`) excluding `sw091a` is `96.2%` vs `97.0%` (`p = 0.76`). In finer bins, `0-10 m` (`19.3%` vs `23.5%`), `10-20 m` (`58.3%` vs `42.1%`), `20-40 m` (`70.8%` vs `80.0%`), `40-80 m` (`98.6%` vs `98.4%`), and `80-150 m` (`98.3%` vs `93.9%`) show no consistent `URN = 1` increase; `150-400 m` shows a difference (`73/87 = 83.9%` vs `88/90 = 97.8%`, Fisher `p = 0.00129`) that drops to `p = 0.1483` without `sw091a` bout 13. At the pure-bout level (`80` `URN = 0` vs `46` `URN = 1` bouts), the unadjusted difference (`p = 1.79e-04`) is null in both shallow (`< 25 m`, `p = 0.616`) and deep (`>= 25 m`, `p = 0.836`) bouts.

### Multivariable logistic models and cluster bootstraps (`1,000` replicates)

| Model | Target | Point `beta_URN` (naive `p`) | Date-cluster bootstrap 95% CI (`p_boot`) | Bout-cluster bootstrap 95% CI (`p_boot`) |
| --- | --- | --- | --- | --- |
| M1: `URN` only | `handv` (`n = 1,114`) | `+1.019` (`1.27e-11`) | — | — |
| M2: `URN + log_depth + abs(dp/dt)` | `handv` | `-0.040` (`0.844`) | `[-0.730, +1.369]` (`0.888`) | `[-0.990, +0.961]` (`0.998`) |
| M3: M2 + `depth` + `dp/dt` + Tag FE | `handv` | `+0.828` (`0.0013`) | **`[+0.222, +1.713]` (`0.012`)** | **`[-0.226, +2.058]` (`0.132`)** |
| M3 (excl. `BOTH_1`) | `handv` | — | `[+0.180, +1.598]` (`0.010`) | — |
| M3 (1 tag per date) | `handv` | — | `[+0.164, +1.582]` (`0.012`) | — |
| M1: `URN` only | `autovbycoda` (`n = 1,054`) | `+0.872` (`2.77e-08`) | — | — |
| M2: `URN + log_depth + abs(dp/dt)` | `autovbycoda` | `+0.168` (`0.380`) | — | — |
| M3: M2 + `depth` + `dp/dt` + Tag FE | `autovbycoda` | `+0.455` (`0.090`) | `[-0.282, +1.558]` (`0.238`) | `[-0.379, +1.850]` (`0.288`) |

**Honest reading:** Unadjusted `S82R` contrasts are heavily confounded by depth and vertical speed, and neither pooled depth adjustment (`M2`), pure-bout depth strata, nor automatic vowels (`autovbycoda`) across all models show a reliable `URN` effect. However, a moderate independent `URN` effect on manual `handv` labels is **not ruled out**: in `M3` (Tag FE), `beta_URN` remains positive across leave-one-tag-out checks and under date-cluster resampling (`p = 0.012`, upper odds-ratio bound `~6.6` in `M3` and `~2.6` in `M2`), even without `sw091a` bout 13 (`beta = +0.53`, naive `p = 0.05`), while crossing zero under bout-cluster resampling (`p = 0.132`) and reversing within mixed-`URN` bouts (`OR = 0.38`). The residual `URN` question therefore remains **unresolved** on these 12 dates.

### Coda duration and next recorded non-focal coda

- **Duration by exact `codatype` and depth:** Unadjusted duration across `1,398` focal codas differs strongly (`p = 1.075e-13`), largely from shallow `1+1+3` vs deep `5R1` mix. Within `1+1+3` overall (`n = 813`), `1.1412 s` vs `1.1399 s` (`p = 0.199`; shallow `< 25 m`: `1.1417 s` vs `1.1509 s`, `p = 0.980`), while deep `1+1+3` (`>= 25 m`) shows `1.1360 s` vs `1.0908 s` (`p = 0.0275`). Deep `5R1` shows `0.3284 s` vs `0.3245 s` (`-3.9 ms`, `p = 0.00323`; all `5R1` `p = 0.0045`), and `5R3` shows `p = 0.340` (`deep p = 0.519`).
- **Next recorded non-focal coda within `5 s`:** Across `1,398` focal calls, `807` have a subsequent non-focal coda within `5 s` (`335` begin before the focal coda ends, including overlaps). Neither onset-based nor strictly post-offset incidence differs by `URN` within depth strata (post-offset shallow `p = 0.852`, deep `p = 0.493`).

*Later (24 December 2026):* [T-2495](ship-noise-classifier.md) checked the published classifier of these marks. It does a little better than with marks moved along the recording, and no longer once they are moved only between bouts of like depth and vertical speed.

## 3. Simultaneous two-tag `URN` audit across 3 dates: `BOTH_1` vs distinct calls

Aligning simultaneous Dominica paired tags (`sw119a/b`, `sw078a/c`, `sw090a/b`, `sw091a/b`, co-present at closely matched `S06` depths, e.g. `1-3 m` vertical gap during `sw091a/b` bout 13) via acoustic shared-coda offsets (`#295`) yields `101` nearest-neighbor focal pairs across `3` dates (`sw119`, `sw090`, `sw091`) within `<= 15 s` (mapping to `85` unique Tag-B rows). Exact `<= 2 ms` ICI matching separates two distinct groups:

| Subset (window `<= 15 s`, `3` dates) | `n` pairs | `(0,0)` | `(0,1)` | `(1,0)` | `(1,1)` | Disagreement | Cohen's `kappa` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All focal pairs within `15 s` | `101` | `19` | `29` | `11` | `42` | `40 / 101` (`39.6%`) | `+0.192` |
| Identical shared coda (`BOTH_1`, `<= 2 ms` ICI) | `51` | `19` | `3` | `3` | `26` | **`6 / 51` (`11.8%`)** | **`+0.764`** |
| Distinct focal calls within `15 s` | `50` | `0` | `26` | `8` | `16` | **`34 / 50` (`68.0%`)** | **`-0.206`** |

On the `51` identical codas credited as focal to both tags (`BOTH_1`: `37` on `sw119`, `8` on `sw090`, `6` on `sw091`), both tags usually agree on `URN` (`45/51`, `kappa = +0.764`). On the `50` distinct near-simultaneous focal calls emitted by the two neighboring whales within `15 s`, disagreement rises to `34/50` (`68.0%`), driven strongly by `sw091a/sw091b`, where `sw091b` carries constant `URN = 1` on all `36` matched rows (`17/36` disagree, `kappa = 0.000`).

## 4. `TagOnTime` 1-hour discrepancies, `#NUM!` Excel overflow, and `AIS_Data` sheet design

Comparing wall-clock `TagOnTime` differences in `Results.xlsx` against acoustic shared-coda offsets (`#295`):

| Date | Pair | Acoustic offset | `TagOnTime` diff | Discrepancy |
| --- | --- | --- | --- | --- |
| `2014-04-29` | `sw119a/sw119b` | `-1,870.2 s` | `-1,870.0 s` | `+0.2 s` |
| `2015-03-19` | `sw078a/sw078c` | `-2,466.8 s` | `-6,066.0 s` | **`-3,599.2 s` (`-1.000 h`)** |
| `2015-03-31` | `sw090a/sw090b` | `-1,449.7 s` | `+2,150.0 s` | **`+3,599.7 s` (`+1.000 h`)** |
| `2015-04-01` | `sw091a/sw091b` | `-2,000.2 s` | `-2,010.0 s` | `-9.8 s` |
| `2016-05-12` | `sw133a/sw133b` | `-109.2 s` | `sw133a` missing | `NA` (`31` `URN = '-'`) |

- **Confirmed shared-coda 1-hour discrepancy:** `Tag on + TsTo` is a spreadsheet formula computed directly from `TagOnTime + TsTo` (not an independent clock), so on `sw090a/sw090b` confirmed identical shared coda `codaNUM2018 = 6998` (`sw090a`, `1.2044 s`) and `7284` (`sw090b`, `1.2043 s`, `max abs(dICI) = 0.025 ms`) evaluate to **`10:25:09`** and **`09:25:09`**. Because `S06` `.mat` files lack absolute UTC origins and all three tables (`Results.xlsx`, DSWP annotations, `S58B`) share the same `TagOnTime` lineage, these files alone cannot identify which tag in `sw078a/c` or `sw090a/b` carries the 1-hour error (and Dominica does not observe daylight saving time). This shift does not affect acoustic `URN` scoring, only external AIS time lookups on whichever tag is shifted.
- **`#NUM!` Excel 16-bit overflow:** `sw090a` contains `17` `#NUM!` formula errors in `Tag on + TsTo`, occurring on the exact rows where `TsTo > 32,767 s` (Excel `TIME(0, 0, seconds)` 16-bit signed integer limit); those same `17` rows lack `AIS_Data`.
- **`AIS_Data` design in `Results.xlsx` and `codasp_w_urn.csv`:** On sheet `allcodas`, `AIS_Data` is `-` for all focal rows; `AIS_Data` (`0`: `388`, `1`: `306`, `1*`: `11`) is populated only on sheet `codaswithouturn` (`922` `URN = 0` + `31` unchecked rows), reflecting a protocol that queried AIS specifically on codas without audible ship noise. Thus `-1` on the `471` `URN = 1` rows in `codasp_w_urn.csv` denotes "not queried on that sheet" rather than missing raw AIS data. Within the queried `AIS_Data` subset, `AIS = 1` shows a non-significant `+4.7 pp` difference overall (`59.3%` vs `54.5%`, `p = 0.262`), and the shallow (`< 25 m`) reversal (`47.6%` vs `22.1%`, `-25.5 pp`, `p = 1.33e-07`) reverses to a non-significant `+6.1 pp` (`51.1%` vs `57.1%`, `p = 0.464`) when `sw061b` is excluded.

## Exact replay command

```sh
python3 -I experiments/ship_noise_vowel_audit.py \
  --results-xlsx "$D/S82R/Results.xlsx" \
  --codasp-urn "$D/S82R/codasp_w_urn.csv" \
  --s06 "$D/S06" \
  --s58b "$D/S58B/codamd.csv" \
  --boot-reps 1000
```

## Next test

1. **For spectral/vowel tracks (`T-58`, `#244`, `#293`):** Control tightly for continuous depth (`log(1 + depth/10)`), separate coda types (`1+1+3` vs `5R1`), and exclude `BOTH_1` dual-focal duplicates whenever testing `a`/`i` spectral labels as communicative cues.
2. **For ship-noise studies (`S82R`):** Resolve which tag carries the `1-hour` `TagOnTime` offset on `sw078` and `sw090` and fix the `TsTo > 32,767 s` formula overflow before AIS matching, query AIS uniformly across both `URN = 0` and `URN = 1` rows, and measure ambient noise on stationary or depth/speed-matched multi-tag sensors to separate passing ships from hydrodynamic flow noise.
