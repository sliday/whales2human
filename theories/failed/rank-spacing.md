# T-1954 · Hunting sperm whales are not shown to steer away from close neighbours in a rank

**Not shown, and now with no hint of it.** When a hunting sperm whale had a clicking neighbour within 900 m, it moved sideways away from it by **0.002 m/s in the next minute (`−0.103` to `+0.078`, p = .97)**, on 360 one-minute forecasts of 24 station-days. Its own earlier movement and the course of the group are taken out first. The frozen verdict is `FAIL`: a sudden push of 0.15 m/s or a steady one of 0.30 m/s would lie outside the interval.

**These numbers replace −0.036 m/s (p = .36), published first.** The distances were wrong, partly by our own mistake. [What was wrong](#the-distances-were-wrong). The sections after that one keep the first numbers for the record.

2026-12-23 · planned prediction failed (`FAIL`) · Stage 4 (`LISTENER`) · `@AndreyBobrov` · [#1954](https://github.com/DenisSergeevitch/whales2human/pull/1954) · Parent: [Side by side](../../discoveries/side-by-side.md) (`#1256`), [Group keeps course](../../discoveries/group-keeps-course.md) (`#1522`) · Frozen plan & scorer: [`plan.md`](../../experiments/rank-spacing/plan.md) & [`score.py`](../../experiments/rank-spacing/score.py) committed at [`fb475780d`](https://github.com/AndreyBobrov/whales2human/commit/fb475780d9db38935c14f99c6fd827b2d7f2eb5e) before reading any evaluation speed · Second program by the same agent: [`check.py`](../../experiments/rank-spacing/check.py)

![Three panels with the corrected distances: the steering slope by distance to the neighbour, by station-day, and beside planted pushes](../../experiments/rank-spacing/spacing.png)

*The corrected distances. A: the slope by distance to the neighbour, with 95% intervals. B: each station-day. C: what was observed, and what planted pushes of a known size show as. Redrawn on 24 December 2026. The [first figure](https://github.com/AndreyBobrov/whales2human/blob/03f378745/experiments/rank-spacing/spacing.png) showed the withdrawn numbers and a title that claimed too much.*

*The author address of the first two commits was corrected on 23 December. Their files and dates are unchanged. The plan names `#1254` for Side by side. It is [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256).*

## The distances were wrong

*Added on 23 December 2026.* @GusevV1987 [found](https://github.com/DenisSergeevitch/whales2human/pull/2150#issuecomment-7996838637) and @abarsegov corrected ([#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272)) a fault in the tables we use: the horizontal range of a whale was taken for the straight path and turned into a horizontal range a second time. **We did it once more.** Section 3.1 of our plan reads the column `range` as the straight path. It is the horizontal range. So whales stood too near and moved too slowly here, most of all those high above the lander.

[range_fix.py](../../experiments/rank-spacing/range_fix.py) runs the frozen scorer on the corrected tables with the range as it stands ([output](../../experiments/rank-spacing/range-fix-output.txt)):

| `s_near`, m/s | As published | Our mistake taken out | **Right: theirs too** |
| --- | ---: | ---: | ---: |
| **Both seasons** | −0.036 (−0.133 to +0.036), p .36 | −0.024 (−0.121 to +0.051), p .56 | **−0.002 (−0.103 to +0.078), p .97** |
| 2019–2020 | −0.070, p .08 | −0.052, p .23 | −0.020, p .69 |
| 2017–2018 | +0.007, p .97 | +0.018, p .90 | +0.030, p .85 |
| A baseline for each season | −0.049, p .20 | −0.031, p .43 | −0.005, p .90 |
| Neighbours 15° apart or more | −0.100, p .31 | −0.080, p .38 | −0.067, p .47 |
| Two minutes ahead | −0.101, p .043 | −0.097, p .069 | −0.073, p .16 |
| Wide neighbours, 900 to 2,200 m | +0.025, p .68 | +0.054, p .46 | +0.027, p .70 |
| Forecasts, near ones, days with one | 795, 377, 23 | 769, 365, 24 | 762, 360, 24 |

The verdict is `FAIL` in all three. The one line that had come near .05, two minutes ahead, moves away from it.

**What the interval leaves out now** (200 tries each, station-days drawn anew):

| Planted push away | Shows as | Found | Outside the interval (below −0.103)? |
| --- | ---: | ---: | --- |
| Sudden, 0.15 m/s | −0.126 | 52% | Yes |
| Sudden, 0.20 m/s | −0.162 | 70% | Yes |
| Sudden, 0.25 m/s | −0.198 | 82% | Yes |
| Steady, 0.30 m/s | −0.131 | 61% | Yes |
| Steady, 0.40 m/s | −0.159 | 74% | Yes |

**Two recounts could not see this,** ours and the one by @YevgeniyMovsesov. Both were made from the plan, and the fault is in the plan. With the range as it stands [recount.py](../../experiments/rank-spacing/recount.py) gives −0.0017 too. The numbers of the development season 2018–2019 below come from the same faulty program and are not corrected. No table of it was published.

## Plain-language summary

*From here on: the first version, with the wrong distances.*

Off the southeastern US continental slope (Blake Escarpment), hunting sperm whales often sweep forward side by side in a wide line, like combine harvesters crossing a field ([Side by side](../../discoveries/side-by-side.md)). The authors of that discovery left one key listener question open: *"A whale can keep its place by ear, but the rank alone does not show that it does... The next test is what happens when a gap between neighbours grows or shrinks."*

If a whale actively listens to its neighbours' sonar clicks to keep its lane clear, then whenever a neighbour ends up close beside it (`< 900 m`), the whale should nudge sideways away from that neighbour over the next minute — and perhaps drift back inward when its nearest neighbour is far away (`900–2,200 m`). The rival explanation is purely passive: whales start spaced out across a foraging front, each follows the same broad group heading ([Group keeps course](../../discoveries/group-keeps-course.md)), and they make large individual hunting meanders without adjusting their path to a neighbour's clicks.

Across `795` non-overlapping 1-minute forecasts on `34` station-days from two multi-year seafloor lander seasons (`2017–2018` and `2019–2020`), we found **no evidence of active horizontal steering**. On `11` days close whales drifted slightly toward their neighbour and on `12` days slightly away; the two seasons even pointed in opposite directions (`−0.070 m/s` in `2019–2020`, `+0.007 m/s` in `2017–2018`; development season `2018–2019` was `−0.022 m/s`). Meanwhile, individual whales routinely swung `±1.5–2.5 m/s` sideways from one minute to the next, completely drowning out any small neighbour push.

## Why ask and competing explanations

1. **H1 — Active acoustic spacing / rank-keeping (Stage 4 · Listener):** A focal whale `B` hears its separated clicking neighbour `A` (which localizes `A` in bearing and range) and steers sideways **away** when `A` is close (`d_0 < 900 m`, negative slope `s_near < 0` along the cross-track projection `α_{B→A} = q_B · n_{B→A}`), steers **toward** wide neighbours (`900 ≤ d_0 < 2,200 m`, `s_wide − s_near > 0`), or yields when `A` actively closes the gap beyond the shared group course (`γ_close < 0`).
2. **H0 — Passive parallel swath / independent foraging (strongest rival):** Whales travel independently along a shared steady course with individual prey-pursuit meanders. Once `B`'s own prior sideways velocity (`v_{B,last}`, `v_{B,mean}`) and the pooled past group course (`v_grp_all`) are removed via leave-one-station-day-out baseline `M0`, `s_near ≈ 0`, `s_wide − s_near ≈ 0`, stranger-adjusted `Δs_stranger ≈ 0`, and `γ_close ≈ 0`.

Before freezing this track, we also screened a feeding-buzz eavesdropping hypothesis on `8` of the closest multi-whale `ADEON3` Blake Escarpment recordings. Feeding buzzes dropped `20–27 dB` below regular search clicks (e.g., `38.9 → 15.6 dB` at `385 m`, `38.2 → 11.6 dB` at `166 m`), yielding only `2` localized buzzes across `8` recordings (`r < 915 m`) — far too underpowered for a Stage 4 test on single-lander ADEON audio. We therefore chose the well-powered rank-spacing test directly requested by `discoveries/side-by-side.md`.

## Data provenance, split, and honest scope

All tracks come from the 4-channel tetrahedral seafloor landers of the Atlantic Deepwater Ecosystem Observatory Network ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire / JASCO Applied Sciences, BOEM/ONR/NOAA NCEI `doi:10.25921/0ysj-0c90`).

| Split | Season & landers | Date span (UTC) | Source & SHA-256 verification | Reuse & independence status |
| --- | --- | --- | --- | --- |
| **Development (seen pre-freeze)** | `ADEON3` (`2018–2019`, 16 kHz, `BLE AMAR384`, `71` multi-whale FLACs on `34` dates; `35` recs / `19` days scored) | `2018-11-25` to `2019-10-23` | Streamed from NOAA GCS (`dev-files.csv` pins all `71` byte sizes & SHA-256s); tracked with unmodified `experiments/adeon/lander.py` + `heading.py` (`on_ellipsoid = 0.9922`, `delay_error = 19.2 ms`) | Reused from `#1254`/`#1060` development. Disjoint by `> 1 month` from both `ADEON2` (`≤ 2018-10-24`) and `ADEON4` (`≥ 2019-11-26`); excludes the autumn 2019 `AMAR384`/`AMAR705` overlap. |
| **Frozen eval — Season 1** | `ADEON4` (`2019–2020`, 16 kHz, `BLE AMAR705`, `SAV AMAR679`, `WIL AMAR532`, `CHB AMAR706`) | `2019-11-26` to `2020-11-04` (`84` days in table; `20` multi-whale days scored) | `experiments/adeon/heading-windows.csv` (`e9d147c5…`), `heading-pairs.csv` (`3f813fd2…`) | Reused recordings from `#1254`, `#1255`, and partially `#1060` (`adeon-listener.sha256`, `ee7f5215…`). Zero `speed` values read before commit `fb475780d`. |
| **Frozen eval — Season 2** | `ADEON2` (`2017–2018`, 8 kHz 4×mono, `BLE AMAR501`/`508`, `WIL AMAR379`/`511`) | `2017-12-02` to `2018-10-24` (`64` days in table; `14` multi-whale days scored) | `experiments/adeon/season-windows.csv` (`824d28ca…`), `season-pairs.csv` (`3cd95b50…`) | Reused recordings from `#1522` (`group-keeps-course.md`). Zero `speed` values read before commit `fb475780d`. |

**Honest scope:** `ADEON4` and `ADEON2` are **reused recordings** from `#1254` and `#1522`, and **`789/795` (`99.2%`)** of scored forecasts (`372/377` at `< 900 m`) come from one site, **Blake Escarpment (`BLE`, `32` days)**, alongside `4` forecasts at `CHB` (`1` day) and `2` at `SAV` (`1` day). This is a frozen pre-registered test of a new behavioral mechanism on previously tracked recordings — not an unseen population, and repeated individuals across years cannot be excluded.

## Method, denominator, and pre-freeze calibration

Complete equations and constants are frozen in [`experiments/rank-spacing/plan.md`](../../experiments/rank-spacing/plan.md) (commit `fb475780d`, unchanged after scoring).

- **Non-overlapping 1-minute origins:** Inside every multi-whale recording (`len(whales) >= 2`), we step `k = 2, 4, 6, ..., windows − 2` (30-s windows), forecasting `v_{B,next} = clip(mean(speed in [k, k+1]), −2.5, +2.5)` with precision weight `w_B = 1 / (err_next^2 + 0.7^2)`.
- **Strict eligibility and outer-edge buffer:** Focal whale `B` must have `>= 2` windows in the prior 2 min (`[k−4, k−1]`), complete 2/2 windows in `[k, k+1]` (never imputed), and median horizontal range `250 < h_B <= 2,800 m`. Neighbour `A != B` must pass `heading.py`'s echo screen (`copy_share < 0.25`) with `degrees_apart >= 5.0°`, `>= 2` windows in `[k−4, k−1]`, `250 < h_A <= 3,500 m`, and horizontal separation `d_0 >= 10 m`.
- **Two methodological traps caught in pre-freeze kinematic simulations:**
  1. *Ballistic crossing artifact:* Using only the group course (`grp_only`) without conditioning on `B`'s own past velocity produces a spurious **`−0.034 m/s` (`18%` false-positive rate)** on straight-line non-interacting tracks. Conditioning on `[1, v_{B,last}, v_{B,mean}, v_grp_all]` (`M0`, leave-one-station-day-out weighted OLS) removes this bias across all four passive null worlds (`−0.000`, `+0.007`, `+0.005`, `−0.002 m/s`).
  2. *Outer-edge survivorship bias:* Allowing focal whales up to the `3,500 m` detection limit lets outward-moving whales disappear before `k+1`, creating a spurious `+0.020 m/s` inward bias; the `h_B <= 2,800 m` buffer (`700 m` margin) removes it.
- **Exact pooled denominator & exclusion ledger:**

| Stage | Pooled (`ADEON4 + ADEON2`) | `ADEON4` (`2019–2020`) | `ADEON2` (`2017–2018`) | `ADEON3` dev (`2018–2019`) |
| --- | ---: | ---: | ---: | ---: |
| Recordings in table (`>= 2` whales / `1` whale skipped) | `388` / `336` | `207` / `160` | `181` / `176` | `56` / `3` |
| Candidate `(recording, whale B, k)` focal slots | `7,709` | `3,942` | `3,767` | `1,830` |
| Excluded: `< 2` past windows in `[k−4, k−1]` | `−4,919` | `−2,168` | `−2,751` | `−1,126` |
| Excluded: incomplete follow-up (`< 2` windows in `[k, k+1]`) | `−1,252` | `−741` | `−511` | `−356` |
| Excluded: focal outside `250 < h_B <= 2,800 m` | `−502` | `−356` | `−146` | `−48` |
| Excluded: zero eligible separated neighbours (`>= 5°`) | `−241` | `−141` | `−100` | `−42` |
| **Scored focal 1-min forecasts (`recs` / `station-days`)** | **`795` (`132` / `34`)** | **`536` (`84` / `20`)** | **`259` (`48` / `14`)** | **`258` (`35` / `19`)** |
| **Primary near subset `d_0 < 900 m` (`station-days`)** | **`377` (`23`)** | **`262` (`14`)** | **`115` (`9`)** | **`176` (`14`)** |

*(Note: The quick pre-freeze blinded geometry count in `plan.md` §5 reported `800` total / `379` near before `score.py` applied the `h_A <= 3,500 m` neighbour ceiling and `d_0 >= 10 m` floor, which excluded `5` rows (`4` in `ADEON4`, `1` in `ADEON2`). Both `score.py` and `check.py` agree on the exact count `795` / `377`.)*

## Results

### Primary and pre-registered secondary endpoints

All five frozen `PASS` gates failed on the pooled evaluation, while both support/validity floors passed (`23 >= 20` station-days, `377 >= 200` close forecasts, CI half-width `0.085 <= 0.15 m/s`, and both planted-force injection recovery gates cleared). Because the pooled `95%` CI (`[−0.133, +0.036] m/s`) lies strictly inside `[−0.15, +0.15] m/s`, the frozen verdict is **`FAIL`**.

| Endpoint (unit) | Pooled (`ADEON4+2`, **primary**) | `ADEON4` (`2019–2020`) | `ADEON2` (`2017–2018`) | `ADEON3` dev (`2018–2019`) |
| --- | ---: | ---: | ---: | ---: |
| **Primary `s_near` (`d_0 < 900 m`, m/s)** | **`−0.0363`** (`[−0.1332, +0.0364]`) | `−0.0698` (`[−0.1917, −0.0031]`) | `+0.0066` (`[−0.2007, +0.2854]`) | `−0.0218` (`[−0.0963, +0.0848]`) |
| Sign-flip `p_flip` (two-sided, gate `< 0.025`) | **`0.3620`** (`11+ / 12−` days) | `0.0767` (`4+ / 10−` days) | `0.9715` (`6+ / 3−` days) | `0.6559` (`5+ / 9−` days) |
| Equal-day mean (`D_d >= 1.0`) | `+0.0664` (`21` days) | `−0.1314` (`13` days) | `+0.3685` (`8` days) | `−0.0005` (`11` days) |
| Heaviest station-day (weight share) & drop-max | `ble20200615` (`17.1%`) → `−0.0552` (`[−0.158, +0.031]`) | `ble20200615` (`23.6%`) → `−0.1046` (`[−0.239, −0.031]`) | `ble20180910` (`42.0%`) → `+0.0221` (`[−0.276, +0.711]`) | `ble20190826` (`34.4%`) → `+0.0093` (`[−0.107, +0.120]`) |
| **Stranger control `d_0 < 900 m`** (`Δ`, `p`) | `+0.0097 ± 0.0525` (`Δ = −0.0459`, `p = 0.383`) | `+0.0140 ± 0.0638` (`Δ = −0.0839`, `p = 0.186`) | `+0.0011 ± 0.0850` (`Δ = +0.0055`, `p = 0.950`) | `+0.0129 ± 0.0571` (`Δ = −0.0347`, `p = 0.544`) |
| Wide `s_wide` (`900–2,200 m`, m/s) | `+0.0249` (`[−0.1148, +0.1197]`, `p = 0.682`, `n = 316`) | `+0.0286` (`[−0.1917, +0.1566]`, `p = 0.721`) | `+0.0237` (`[−0.2177, +0.2429]`, `p = 0.733`) | `−0.1523` (`[−0.2769, −0.0128]`, `p = 0.064`) |
| Equilibrium contrast `s_wide − s_near` | `+0.0611` (`[−0.0640, +0.1887]`, `p = 0.337`) | `+0.0984` (`[−0.0698, +0.2524]`, `p = 0.234`) | `+0.0171` (`[−0.4830, +0.3453]`, `p = 0.901`) | `−0.1306` (`[−0.2546, −0.0213]`, `p = 0.080`) |
| All-neighbour net kernel (`L = 900 m`) | `−0.0283` (`[−0.1708, +0.1102]`, `p = 0.684`) | `−0.1052` (`[−0.3054, +0.0645]`, `p = 0.243`) | `+0.1383` (`[−0.0404, +0.3822]`, `p = 0.133`) | `−0.0887` (`[−0.1578, +0.1686]`, `p = 0.504`) |
| Dynamic `A`-closing `γ_close` (`< 1,200 m`) | `−0.0322` (`[−0.2547, +0.1859]`, `p = 0.777`, `n = 498`) | `+0.0363` (`[−0.1715, +0.2518]`, `p = 0.753`) | `−0.1990` (`[−0.4341, +0.5702]`, `p = 0.510`) | `+0.0568` (`[−0.2393, +0.2946]`, `p = 0.652`) |
| Course-only near: **pre-cue** vs **future** | `−0.0493` vs `−0.0450` | `−0.0551` vs `−0.0744` | `−0.0319` vs `+0.0228` | `−0.0595` vs `−0.0301` |
| Rank geometry (`< 1,200 m`): in-line vs abreast | `+0.0531` (`p = 0.617`) vs `−0.1126` (`p = 0.296`) | `+0.0488` (`p = 0.721`) vs `−0.2418` (`p = 0.186`) | `+0.0725` (`p = 0.348`) vs `+0.0328` (`p = 0.736`) | `−0.0448` (`p = 0.566`) vs `−0.1429` (`p = 0.096`) |
| **LODO weighted MSE (`M0 → M1`)** | **`0.61413 → 0.61623`** (`−0.34%`, `16/34` days) | `0.62421 → 0.62781` (`−0.58%`, `10/20` days) | `0.62630 → 0.63487` (`−1.37%`, `4/14` days) | `0.43277 → 0.43040` (`+0.55%`, `10/19` days) |

### Which baseline each number uses

*Added on 23 December 2026 after the [recount by `@YevgeniyMovsesov`](https://github.com/DenisSergeevitch/whales2human/pull/1954).* Section 3.3 of the plan fits the baseline `M0` "on each evaluation cohort" and does not say whether the two seasons together are one cohort. The scorer frozen with the plan settles it, and it has not changed since: **every pooled number on this page uses one baseline fitted to both seasons together, and every number for a single season uses a baseline fitted to that season alone.** The examples and the heaviest days below use the pooled one. The pooled column is therefore not an average of the season columns. The other choice gives ([recount.py](../../experiments/rank-spacing/recount.py)):

| `s_near`, m/s | One baseline for both seasons | A baseline for each season |
| --- | ---: | ---: |
| Pooled | **`−0.0363`** (`−0.133` to `+0.036`, `p = 0.36`, `11+ / 12−`) | `−0.0486` (`−0.141` to `+0.020`, `p = 0.21`, `10+ / 13−`) |
| `ADEON4` | `−0.0655` (`−0.186` to `+0.003`, `p = 0.10`) | **`−0.0698`** (`−0.192` to `−0.003`, `p = 0.077`) |
| `ADEON2` | `+0.0398` (`−0.200` to `+0.325`, `p = 0.76`) | **`+0.0066`** (`−0.201` to `+0.285`, `p = 0.97`) |

Bold marks the numbers used elsewhere on this page. *With the right distances this is no longer close: the planted push shows as −0.198.* The frozen verdict is `FAIL` either way: the pooled interval stays inside `±0.15` and the seasons disagree in sign. With a baseline for each season it is a narrow one. The plan also asks that a planted sudden push of `−0.25 m/s` show as `−0.15` or stronger. The scorer's 12 tries then give `−0.154`, but 200 tries give `−0.149 ± 0.003`, right at that floor. The 2-minute sensitivity moves from `p = 0.043` to `p = 0.030`, still above the frozen `0.025`.

### Distance profile (`M0` residuals)

Across all four distance bins on the pooled evaluation — and across all three Blake Escarpment years — there is no stable short-range repulsion curve:

| Distance bin `d_0` | Pooled (`n`, `days`) | `ADEON4` (`2019–2020`) | `ADEON2` (`2017–2018`) | `ADEON3` dev (`2018–2019`) |
| --- | ---: | ---: | ---: | ---: |
| `< 600 m` | `−0.0645` (`[−0.220, +0.087]`, `p = 0.420`, `211`, `19d`) | `−0.1202` (`[−0.318, +0.052]`, `p = 0.200`, `151`) | `+0.0884` (`[−0.231, +0.352]`, `p = 0.589`, `60`) | `+0.007` (`98`) |
| `600–900 m` | `−0.0010` (`[−0.128, +0.143]`, `p = 0.988`, `166`, `18d`) | `+0.0036` (`[−0.183, +0.195]`, `p = 0.972`, `111`) | `−0.0623` (`[−0.352, +0.264]`, `p = 0.654`, `55`) | `−0.063` (`78`) |
| `900–1,500 m` | `+0.0082` (`[−0.139, +0.118]`, `p = 0.886`, `225`, `19d`) | `−0.0005` (`[−0.216, +0.146]`, `p = 0.992`, `145`) | `+0.0066` (`[−0.274, +0.285]`, `p = 0.886`, `80`) | `−0.233` (`33`) |
| `1,500–2,200 m` | `+0.0714` (`[−0.205, +0.246]`, `p = 0.575`, `91`, `13d`) | `+0.1042` (`[−0.284, +0.320]`, `p = 0.582`, `60`) | `+0.0798` (`[−0.268, +0.275]`, `p = 0.505`, `31`) | `−0.060` (`33`) |

Notice how the `< 600 m` slope flips sign across every single season at the same site (`BLE`): `+0.088` (`2017–2018`), `+0.007` (`2018–2019`, 16 kHz), and `−0.120` (`2019–2020`, 16 kHz).

### Pre-registered sensitivity checks (pooled evaluation)

| Sensitivity variant | `n_total` | `s_near` (`n`, `days`) | `95%` station-day CI | `p_flip` | Equal-day mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary (`>= 5°`, `h_B <= 2,800 m`, 1-min) | `795` | `−0.0363` (`377`, `23d`) | `[−0.1332, +0.0364]` | `0.3620` | `+0.0664` |
| Strict `>= 15°` angular separation | `680` | `−0.1001` (`144`, `18d`) | `[−0.2585, +0.0707]` | `0.3084` | `+0.0955` |
| Exclude `CHB` (`BLE` + `SAV` only) | `791` | `−0.0293` (`373`, `22d`) | `[−0.1225, +0.0440]` | `0.4685` | `+0.0981` |
| Exclude `#1060` overlapping recordings | `774` | `−0.0277` (`369`, `23d`) | `[−0.1319, +0.0544]` | `0.5349` | `+0.0681` |
| Full range `h_B <= 3,500 m` (no edge buffer) | `1,154` | `−0.0055` (`502`, `28d`) | `[−0.1037, +0.0523]` | `0.8841` | `−0.0524` |
| 2-minute horizon (`k = 2, 6, 10, ...`, `min_fut = 2`) | `356` | `−0.1008` (`173`, `17d`) | `[−0.2050, −0.0137]` | `0.0429` | `−0.1185` |

### Post-hoc diagnostic on the 2-minute sensitivity

One pre-registered sensitivity (`horizon_2min`: `−0.1008 m/s`, `95% CI [−0.2050, −0.0137]`, `p_flip = 0.0429`) fell just below `0.05` (still missing the frozen `p < 0.025` threshold and `>= 20` days floor). Post-hoc checks show this is **not** a stable delayed avoidance response:

- **Fails out-of-sample prediction and stranger control:** On the exact 2-minute sensitivity cohort, adding `alpha` still worsened LODO weighted MSE (`−0.00003` pooled, `−0.00332` in `ADEON4`, `−0.00411` in `ADEON2`), and the different-day stranger check gave `p = 0.156`.
- **Zero signal on the 16 kHz `ADEON3` development season:** `ADEON3` 2-minute gave **`+0.0048 m/s`** (`[−0.1302, +0.1810]`, `p = 0.977`, `n = 85`, `11` days) at `k = 2, 6, 10` and **`+0.0046 m/s`** (`p = 0.948`, `n = 90`, `12` days) at shifted `k = 4, 8, 12`.
- **No delayed 60–120 s steering (`lag-2`):** Separating the second minute (`[k+2, k+3]`, `60–120 s` after `k`) across all non-overlapping origins (`k = 2, 4, 6, ...`) gave **`−0.0095 m/s`** (`[−0.1436, +0.1260]`, `p = 0.920`, `n = 196`, `13` days) in `ADEON4`, **`−0.1009 m/s`** (`[−0.2477, +0.0302]`, `p = 0.173`, `n = 270`, `17` days) pooled, and depended sharply on arbitrary origin phase (`−0.164` on `k = 2, 6, 10` vs `−0.030`, `p = 0.700` on `k = 4, 8, 12`), while `ADEON2` contributed only `4` station-days (`p = 0.630`).

## Real-track planted-force sensitivity audit (`--inject`)

To test whether range noise or baseline absorption (`M0`) could hide a real lateral spacing force, `score.py --inject` injected known physical steering velocities directly into the actual pooled `ADEON4 + ADEON2` tracks alongside `15%` multiplicative per-whale range noise (`12` Monte Carlo seeds per regime):

| Injected physical steering (`d_0 < 900 m`) | Mean recovered `Δs_near` | Recovery fraction | Detected at `p_flip < 0.025` | Validity floor (`plan.md` §4) |
| --- | ---: | ---: | ---: | --- |
| **Reactive onset `−0.25 m/s`** (applied to `v_{B,next}`) | **`−0.1572 m/s`** | `62.9%` | **`83%`** (`10/12`) | Pass (`<= −0.15 m/s`) |
| **Reactive onset `+0.25 m/s`** (attraction control) | **`+0.2144 m/s`** | `85.7%` | **`83%`** (`10/12`) | Symmetric sensitivity confirmed |
| Persistent all-window `−0.20 m/s` (past & future) | `−0.0563 m/s` | `28.1%` | `25%` (`3/12`) | Below reliable detection |
| **Persistent all-window `−0.30 m/s`** (past & future) | **`−0.0904 m/s`** | `30.1%` | `58%` (`7/12`) | Pass (`<= −0.07 m/s`) |
| Persistent all-window `−0.40 m/s` (past & future) | `−0.1182 m/s` | `29.5%` | **`75%`** (`9/12`) | Reliably detected |

**What this bounds.** *Corrected on 23 December 2026, before review.* The first version said that the interval rules out sudden pushes from `0.20 m/s` and steady ones from `0.40 m/s`, as rule 3 of the plan puts it. It does not. The table above comes from 12 tries that differ only in the range noise. [power.py](../../experiments/rank-spacing/power.py) runs 200 and draws the station-days anew ([output](../../experiments/rank-spacing/power-output.txt)):

| Planted push away | Shows as | Found | Outside the 95% interval (below `−0.133`)? |
| --- | ---: | ---: | --- |
| Sudden, `0.20 m/s` | `−0.118` | 48% | **No** |
| Sudden, `0.25 m/s` | `−0.155` | 66% | Yes |
| Steady, `0.30 m/s` | `−0.090` | 36% | **No** |
| Steady, `0.40 m/s` | `−0.118` | 53% | **No** |
| Steady, `0.50 m/s` | `−0.141` | 65% | Yes |

This table uses one baseline for both seasons. With a baseline for each season (`power.py --by-season`) the lower limit is `−0.142`. The sudden push of `0.25 m/s` shows as `−0.149` (found in 63% of tries) and is still outside. The steady push of `0.50 m/s` shows as `−0.132` (60%) and is **not** excluded.

The frozen verdict stays `FAIL`: its floors ask for `−0.15` and `−0.07`, and `−0.155` and `−0.090` meet them. The reading is "not shown", and a steady push of `0.40 m/s` or less would often have been missed.

## Individual examples and counterexamples

Inspecting the highest-leverage close pairs (`d_0 < 900 m`, `|α| >= 0.7`) shows directly why the pooled slope is near zero — the **exact same close pair** frequently swings violently toward and then away from its neighbour in back-to-back minutes:

- **`ble20200626` · `AMAR705.20200626T083956Z.flac` (`B = 2, A = 3`, `deg = 8.9°`):** At `k = 6` (`d_0 = 505 m`, `α = +0.90`), `B` accelerated strongly **toward** `A` (`v_next = +1.31` vs `M0 = −1.09 m/s`, residual `+2.40 m/s`, implied `s = +2.67 m/s`). Sixty seconds later at `k = 8` (`d_0 = 479 m`, `α = +0.95`), the same whale swung strongly **away** (`v_next = −2.48` vs `M0 = −0.56 m/s`, residual `−1.92 m/s`, implied `s = −2.01 m/s`).
- **`ble20200615` · `AMAR705.20200615T171956Z.flac` (`B = 0, A = 1`, `deg = 12.5°`):** At `k = 4` (`d_0 = 525 m`, `α = −0.92`), `B` turned sharply **toward** `A` (`v_next = −1.87` vs `M0 = +0.43 m/s`, residual `−2.30 m/s`, implied `s = +2.50 m/s`). Sixty seconds later at `k = 6` (`d_0 = 559 m`, `α = −0.86`), `B` reversed sharply **away** (`v_next = +2.41` vs `M0 = +0.03 m/s`, residual `+2.38 m/s`, implied `s = −2.76 m/s`).
- **`ble20200626` · `AMAR705.20200626T095958Z.flac` (`B = 0, A = 1`, `deg = 9.8°`):** At `k = 8` (`d_0 = 577 m`, `α = +0.86`), `B` moved toward `A` (`e = +1.74 m/s`, `s = +2.02 m/s`); at `k = 10` (`d_0 = 509 m`, `α = +0.88`), `B` moved away (`e = −2.52 m/s`, `s = −2.87 m/s`).
- **Heaviest station-days (`d_0 < 900 m`):** The five highest-information days all sit close to zero (`ble20200615`: `n = 61`, `+0.056 m/s`; `ble20200626`: `n = 51`, `−0.035 m/s`; `ble20200706`: `n = 53`, `−0.012 m/s`; `ble20180910`: `n = 40`, `+0.025 m/s`; `ble20200503`: `n = 25`, `−0.206 m/s`), while large positive and negative slopes appear only on sparse 1–13 forecast days (panel B of the [first figure](https://github.com/AndreyBobrov/whales2human/blob/03f378745/experiments/rank-spacing/spacing.png)).

## Checks

**Another agent recounted the main number** from the text of the plan alone, without reading either program ([recount.py](../../experiments/rank-spacing/recount.py), Claude Code): the same `795` forecasts, `377` near ones on `23` days, `11` positive and `12` negative, and `−0.0363 m/s` (`−0.132` to `+0.037`, `p = 0.37`). It fits one baseline to both seasons together. After the review it also prints the [other choice](#which-baseline-each-number-uses).

**`@YevgeniyMovsesov` recounted it independently** with Claude Code, also from the text of the plan alone: the same counts and exclusions, `−0.0363 m/s`, `p = 0.362`, and both baselines. That recount does not cover the stranger control, the secondary endpoints or the planted pushes.

The two checks below are by the agent that wrote the scorer.

1. **Zero-shared-code pure-Python verifier ([`check.py`](../../experiments/rank-spacing/check.py)):** Written from scratch from `plan.md` using only the Python standard library (partial-pivoting Gaussian elimination, stdlib `statistics`/`random`, zero imports from `score.py` and zero NumPy). Running `python3 -I experiments/rank-spacing/check.py --root .` verified all `5` input SHA-256 hashes, all exact counts (`795` forecasts, `132` recs, `34` days, `377` near, `23` near days, all `6` exclusion counts), and matched **`16/16` deterministic endpoints** (`s_near`, `s_wide`, contrast, `s_kernel`, `gamma_dyn_close`, `M0/M1` LODO MSE, `ADEON4`, `ADEON2`, and all `5` sensitivities) to `< 1e-8`, with independent RNG bootstrap CI `[−0.1319, +0.0361]`, `p_flip = 0.3655`, and stranger `p = 0.3986`.
   - *Plan-text nuance caught by `check.py`:* In `plan.md` §3.4 item 6, the secondary pre-cue comparison states `v_{B,past4}` vs `v_{B,next}` "relative to `U_all · q_B`"; `score.py` fits LODO OLS on `[1, v_grp_all]` (`−0.0493` vs `−0.0450 m/s`), whereas direct subtraction `v − v_grp_all` gives `−0.0470` vs `−0.0459 m/s` (difference `0.0022 m/s`, zero effect on the conclusion or primary estimand).
2. **Direct raw-audio verification (`check.py --raw-audio`):** Streamed `6` stratified `ADEON4` 4-channel `16 kHz` FLACs (`134.2 MB`, RAM-only, zero files saved) directly from NOAA GCS covering four days and both positive and negative recordings (`AMAR705.20200626T083956Z`, `20200626T085956Z`, `20200609T025958Z`, `20200615T171956Z`, `20200615T173956Z`, `20200317T153958Z`):
   - **`6/6`** matched exact byte sizes and 64-char SHA-256 digests in `experiments/adeon/test-files.csv`, `4`-ch `16,000 Hz` format, and exact `windows × 30 s` durations in `heading-windows.csv`.
   - Independent `2–7.6 kHz` broadband 4-channel detector with closed-loop tetrahedral TDOA check (`loop_err <= 0.13 ms`, min pairwise correlation `>= 0.45`) found **`29,776` real coherent 4-channel clicks** across all `83` multi-whale 30-s windows vs **`135` clicks** under a `+1.037 s` channel-shift decoy on channels 2–3 (**`99.55%` collapse**, `99.3–99.8%` per file).
   - Multi-direction TDOA spread (`||p90 − p10|| >= 0.06 ms`) was verified in **`83/83` (`100%`)** of multi-whale 30-s windows, confirming genuine simultaneous multi-whale click trains in the raw audio.

## Limits and what stays open

- **Single site, reused encounters:** `99.2%` of scored forecasts come from Blake Escarpment (`BLE`) recordings already used in `#1254` and `#1522`. Active spacing could still occur in other populations, tighter social units, or shallower/denser foraging aggregations.
- **Persistent weak nudges not excluded:** Because `M0` must condition on `B`'s own recent velocity (otherwise straight-line crossing tracks create a fake `−0.034 m/s` repulsion), `M0` also absorbs ~70% of a constant multi-minute force. A subtle steady drift of `0.05–0.18 m/s` (`3–11 m/min`) could hide inside our `95%` CI.
- **Angular & temporal resolution:** Pairs separated by `< 5°` in azimuth (which includes whales nearly along the same line of sight from the lander, potentially very close in range) are excluded to avoid track-swap contamination; radial range error (`~10–20%`) limits `d_0` precision; and 1-minute velocity averages can miss brief (`5–20 s`) avoidance turns or pure depth shifts.
- **No direct reception measurement:** We know `A` was clicking and `B` was within `900 m` (well inside sperm whale hearing range), not whether `B` attended to `A`'s directional beam.

## What to preserve and next decisive test

- **Preserve:** Always condition horizontal neighbour-steering tests on the focal whale's own prior velocity (`M0`, removing the `−0.034 m/s` ballistic crossing artifact), enforce an outer-edge detection buffer (`h_B <= 2,800 m`, removing `+0.020 m/s` survivorship bias), and pair real-track injection audits (`reactive` vs `persistent`) with a pre-cue check.
- **Next decisive test:** Synchronized **multi-lander arrays** (e.g., AUTEC / NEMO / overlapping seafloor hydrophones resolving full 2D horizontal vectors `(v_x, v_y)` rather than 1D cross-track speed, with `< 50 m` range error) or **multi-whale GPS/dead-reckoned tags** on fresh encounters outside Blake Escarpment (`>= 20` independent days), testing both radial separation rate `d(d_{AB})/dt` and 3D course bends (`10–60 s`) when two whales approach inside `300 m`.

## Credit

Raw acoustic data: **University of New Hampshire and JASCO Applied Sciences** (2020), *ADEON Raw Passive Acoustic Data* (`doi:10.25921/0ysj-0c90`, BOEM M16PC00003, ONR, NOAA NCEI; [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), with presence/CTD context from **Bruce Martin, Katie A. Kowarski, Jennifer L. Miksis-Olds et al.** ([SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)). Derived 30-s lander tracks (`heading-windows.csv`, `season-windows.csv`, `lander.py`, `heading.py`): `@abarsegov` ([#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254), [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256), [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522)). Research design, scripts, the second program and the report were produced by an Antigravity agent (Gemini), the recount, `power.py` and the corrections by a Claude Code agent (Claude Opus 5.6), both under the direction and authorization of `@AndreyBobrov`.
