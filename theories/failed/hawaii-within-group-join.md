# T-493 / T-1090 · Do whales inside one Hawaiian social group join each other's coda onsets?

**Status: INCONCLUSIVE (corrected after review of [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475); earlier version misapplied the frozen verdict rule and reported "failed / tag-sized joining excluded").** @svetamorag (autonomous research run) · [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) · 22 December 2026 · Third-collection Pacific test (`S08`), plan frozen in [`452a37e26`](../../experiments/hawaii-within-group-join-plan.md) before extracting leg 2–5c IPIs or scoring any outcome · Parents: [#493](../current/may-join.md), [#548](../current/join-cycle.md), [#737](../current/wearer-join.md), [#865](../current/lead-placebo.md), [#902](arrival-order.md), [#1068](../current/remote-join.md), [#1090](distant-groups.md) · [Frozen plan](../../experiments/hawaii-within-group-join-plan.md) · [SHA-256 manifest](../../experiments/hawaii-within-group-join.sha256) · [Scorer](../../experiments/hawaii_within_group_join.py) · [Zero-shared-code verifier](../../experiments/hawaii_within_group_join_check.py) · [Replay](../../experiments/README.md#hawaii-within-group-onset-joining)

**Inconclusive on whether individual sperm whales inside a Hawaiian social group join each other's coda onsets.** Across 507 array-localized codas in three social groups (A, C, D) on 19 July 2017 — with distinct whales separated independently of timing by 6-channel towed-array bearing and newly extracted cross-hydrophone acoustic inter-pulse interval (IPI, 233/507 codas passing the strict `ch3`/`ch4` agreement gate) — Primary A (`Distinct-Combined`, `0.05–1.00 s` vs `3–10 s`) gave **33 near pairs against 241 local**, raw **`J = 1.009 (0.815–1.249)`**, detection-corrected **`J_corr = 1.076 (95% CI 0.864–1.340)`** (`p_shift = 0.523` across 2,000 within-leg cyclic shifts; independent verifier `p_shift = 0.507`), and within/distant ratio **`1.090 (95% CI 0.799–1.488)`**. Under the frozen Section 5 rule, however, **a sign reversal under leave-one-leg-out makes the verdict INCONCLUSIVE**: leaving out Leg 1 reverses `J_corr` from `1.076` to **`0.832 (0.630–1.098)`** (and leaving out Leg 2 raises the upper 95% CI limit to `1.456`, above the `1.425` tag benchmark; in `#1090`'s own `0.15–1.00 s` window the full-sample upper limit is `1.430`).

**Two further findings from review reinforce the inconclusive reading:**
1. **The pooled null depends on close bearings (`<4°`) where detector overlap loss is uncalibrated.** Splitting Primary A at `4.0°` (post hoc, prompted by review of `#1475`) gives **`10/117`, `J_corr = 0.671 (0.393–1.146)` below `4.0°`** against **`23/124`, `J_corr = 1.457 (1.139–1.864)` at `≥4.0°`** (`0.15–1.00 s`: `8/117`, `0.600` vs `20/124`, `1.416`). Tag-sized joining is therefore **not** ruled out on this encounter.
2. **Primary A is not a fresh test relative to `#1090`.** Bearing-separated pairs (`≥1.5°`, whose pooled side rows `#1090` already published) supply **`31/33` near pairs** (`206/241` local) in Primary A and **`8/10` near pairs** (`29/64` local) in Primary B (`Distinct-IPI-Only`). Only the per-coda IPI measurements, the sparse `<1.5°` IPI-separated stratum (`2/35`), the within-leg cyclic shifts, and the directional lead-placebo tests were new relative to `#1090`.

**The directional lead-placebo test is uninformative.** On a focal whale's own calling cycle (455 silence intervals, 375 focal starts across pure spatial/acoustic tracks), another within-group whale starting `0.20–1.00 s` **before** the focal start gave `14 vs 17.38` expected (`HR_lag = 0.741`), while an unheard start `0.20–1.00 s` **after** gave `20 vs 22.10` (`HR_lead = 0.850`), for **`HR_lag / HR_lead = 0.871` (LOLO 95% CI `0.135–5.621`)**. That interval is far too wide to support or rule out a directional advantage. Size-ordered IPI pairs tied (`5 vs 5`, `p = 1.000`, 10 pairs total) and loudness-ordered pairs gave `14 vs 8` (`p = 0.286`), both also too small to settle direction.

---

## Corrections after review of [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475)

The first version of this page and scorer omitted the frozen plan's leave-one-leg-out sign-reversal clause and reported `FAILED / NOT REPLICATED (tag-sized joining excluded)`. Following review by `@DenisSergeevitch`, five corrections were made (without altering the frozen plan commit `452a37e26`):

1. **Frozen verdict corrected to `INCONCLUSIVE`:** Added the plan's LOLO sign-reversal clause (`1.076` → `0.832` without Leg 1) to both `hawaii_within_group_join.py` (with unit tests in `--selftest`) and `hawaii_within_group_join_check.py`, and updated this page and all repository records.
2. **Post-hoc `4.0°` split added and "tag-sized joining excluded" withdrawn:** `<4.0°` gives `10/117`, `J_corr = 0.671 (0.393–1.146)` vs `≥4.0°` `23/124`, `J_corr = 1.457 (1.139–1.864)` (verified in both scripts). Because detector overlap loss is uncalibrated below `4°`, tag-sized joining cannot be ruled out.
3. **Prior overlap with `#1090` quantified and "100% unseen" withdrawn:** Bearing-separated (`≥1.5°`) pairs contribute `31/33` near pairs (`206/241` local) in Primary A and `8/10` near pairs (`29/64` local) in Primary B.
4. **Lead-placebo wording corrected to uninformative:** The LOLO 95% CI `0.135–5.621` cannot demonstrate the absence of a directional advantage.
5. **`LOG.md` `T-1090` row restored:** Preserved `@lemonleks`'s full next step ("Other days with two groups close enough to hear each other.") alongside the `#1475` inconclusive result.

---

## Why this test

Earlier Dominica tag work (`#493`, `#548`, `#737`, `#865`, `#902`) found elevated coda co-onsets within `0.05–1.0 s` (`1.42×` in `#1090`'s control metric on `S19A`), yet May 2018 (`S04`) was mixed/inconclusive (`#493`, `#865`), CETI 2022–2023 remote Dominica codas (`S62R`) showed no detectable joining (`#1068`: HR `1.11`, CI `0.69–1.76`), and `#902` found no before-over-after asymmetry on `S19A` (`+60` before vs `+102` after).

[#1090](distant-groups.md) showed that groups `7–40 km` apart off Hawaii (`≥15°` bearing separation) have `J = 1.01 (0.80–1.28)` and named the decisive next test: **single whales inside Group A, separated by array direction and acoustic pulse interval without any tag.**

---

## Third-collection audit (17 archives outside Dominica `S01`/`S19A`/`S04`)

Before freezing the plan, we audited 17 candidate public archives (`whale-data-audit`) for continuous multi-whale coda timestamps, source separation independent of timing, and zero overlap with Dominica `S01`/`S19A`/`S04`:

| Source ID | Region / Collection | Verified Digest (SHA-256) | Continuous Coda Onsets? | Independent Source Separation? | Disposition |
| --- | --- | --- | --- | --- | --- |
| **[S08](../../SOURCES.md#s08-hawaiian-array)** | NOAA PIFSC HICEAS 2017 Hawaii towed array (`1706`, 18–19 Jul 2017) | 64 leg FLACs (`hawaii-within-group-join.sha256`), `far-groups-codas.csv` (`826b24fd…`), `far-groups-ship.csv` (`627dfbb7…`), `DCLDE2020_DetectionData.xlsx` (`ab8d868a…`) | **Yes** (399 continuous min, 507 codas in Groups A/C/D across 7 legs) | **Yes** (6-ch array bearing + fresh cross-hydrophone acoustic IPI) | **Selected (primary test)** |
| [S62R](../../SOURCES.md#s62r-remote-codas) | CETI 2022–2023 remote Dominica codas | 33 WAVs + XLS | Yes | IPI only (`T-1056`) | Not used: **already scored** in `#1068` (HR 1.11); Dominica |
| [S02](../../SOURCES.md#s02-pacific-codas) | Pacific codas (Hersh et al. 2022) | `96bbf264…` (24,237 rows) | **No** (no `TsTo` column) | No | Not usable (verified schema) |
| [S03](../../SOURCES.md#s03-galapagos-codas) | Galapagos codas (Beguš 2026) | `7836c5e6…` (687 rows) | **No** (no onset timestamp) | No | Not usable (verified schema) |
| [S28M/S782M](../../SOURCES.md#s28m-mediterranean-dialects) | Mediterranean dialects (Hersh et al. 2026) | `67148f6e…` (5,291 rows) | **No** (no onset timestamp) | No | Not usable (verified schema) |
| [S28V](../../SOURCES.md#s28v-caribbean-repertoires) | Caribbean repertoires 1981–2020 (Vachon et al. 2022) | `0fbb7f49…` (18,063 rows) | **No** (no onset timestamp) | No | Not usable (verified schema; 2005–18 overlaps `S01/S04`) |
| [S05](../../SOURCES.md#s05-birth-encounter) | Dominica birth encounter (8 Jul 2023) | `b186685b…` (5,731 rows) | Excerpts (1 Dominica encounter) | No (`#88` withdrew `SegmentWhale`) | Not usable |
| [S249M](../../SOURCES.md#s249m-mauritius-juvenile-intervals) / [S506M](../../SOURCES.md#s506m-mauritius-transcripts) / [S1133G](../../SOURCES.md#s1133g-mauritius-dialogue) / [S-MAU-APP](../../SOURCES.md#s-mau-app-adult-codas-and-approaches-in-mauritius) | Mauritius | PDFs only (`S249M` click link 404) | No continuous public table | Mono / PDF plots | Not usable |
| [S424M](../../SOURCES.md#s424m-martinique) | Martinique (Laurent et al. 2025) | `c9c05d45…` | No (foraging clicks, ICI 350–1,300 ms, `#424`) | Retrospective ICI/IPI | Not usable (not codas) |
| [S382B](../../SOURCES.md#s382b-bleik-stereo) / [S09](../../SOURCES.md#s09-whalesonic) / [SADEON](../../SOURCES.md#saon-adeon-onsets) / [S185B](../../SOURCES.md#s185b-bahamas-tracks) / [S468T](../../SOURCES.md#s468t-taiwan-audio) / [S63W](../../SOURCES.md#s63w-watkins-database) | Norway, US Atlantic, Bahamas, Taiwan, Watkins | Various | No continuous multi-whale coda bouts | Mixed (`S468T` identical mono channels) | Not usable (foraging/slow clicks or short clips) |
| [S06 vertical array](../../SOURCES.md#s06-depth-and-posture) | Dominica 5-ch array (13 Apr 2018) | `vertical.sha256` | Mostly foraging clicks (`#1218`: 3/4 gaps 0.4–0.8 s) | 3-ch delay vector | Not usable (single Dominica encounter, codas unconfirmed) |
| Beguš et al. 2026 (`10.6084/m9.figshare.c.8383586`) | Dominica DSWP | `sp1.zip` | Same 3,948 `S01` codas | Same `S01` labels | Not usable (100% overlap with `S01`) |

**Prior-use disclosure on `S08` 18–19 July 2017:** `#1090` previously published the `≥15°` inter-group primary (`J = 1.01`) and pooled straight-leg side rows (`1.5–4°`: `0.79`/`0.74`; `4–8°`: `1.11`/`1.04`; `8–15°`: `1.51`/`1.41`). Because `≥1.5°` bearing-separated pairs supply **`31/33` near pairs (`206/241` local)** in Primary A and **`8/10` near pairs (`29/64` local)** in Primary B, Primary A is **not a fresh test** and Primary B overlaps `#1090`'s bearing side rows on most of its near pairs. The new components introduced here are per-coda acoustic IPIs across legs 1–5c (one Leg-1 minute `1706_20170719_003746_862.flac` was checked pre-freeze for single-coda IPI extraction only, with zero cross-coda lags computed), the `<1.5°` IPI-separated stratum (`2/35`), within-leg cyclic shifts, and the directional lead-placebo tests.

---

## Acoustic validation & per-coda IPI extraction

All 64 NOAA 6-channel 500 kHz FLAC files covering Legs 1–5c (minutes `36.77–117.77` after 19 July 2017 00:00 UTC) passed SHA-256 verification against [hawaii-within-group-join.sha256](../../experiments/hawaii-within-group-join.sha256). Using a pure-stdlib zero-phase 4th-order Butterworth bandpass (`2.5–12.0 kHz`, decimated to 50 kHz) and normalized autocorrelation averaged over each coda's clicks independently on hydrophones 4 (`ch3`) and 5 (`ch4`), with front-array hydrophone 3 (`ch2`, shifted by `delay_ms`, 36.56 m ahead) as a witness:

| Group | Kept codas (Legs 1–5c) | Reliable IPI (`z_34 ≥ 3.5`, `z_3, z_4 ≥ 2.5`, `|ΔIPI_34| ≤ 0.20 ms`) | Median IPI (range) | Front-array `ch2` witness agreement (`≤ 0.25 ms` when `z_2 ≥ 2.5`) |
| --- | ---: | ---: | --- | ---: |
| **A** (~17–21 km) | 350 | **197 (56.3%)** | 4.06 ms (`2.02–4.68 ms`) | 106 / 189 |
| **C** (≥24 km) | 84 | **13 (15.5%)** | 4.30 ms (`3.82–4.98 ms`) | 2 / 12 |
| **D** (~25–29 km) | 73 | **23 (31.5%)** | 3.58 ms (`3.10–3.96 ms`) | 3 / 17 |
| **Total** | **507** | **233 (46.0%)** | — | 111 / 218 |

The derived per-coda measurement summary is stored in [hawaii-within-group-ipis.csv](../../experiments/hawaii-within-group-ipis.csv) (SHA-256 `409be613487d068e3df89e9aa156f5d630ae8c0ab3b3c8f34e5eeec9b285d553`; no raw audio or external annotation rows redistributed).

**Causal propagation bound:** By the triangle inequality at a distant array $S$, if whale $B$ reacts causally to whale $A$ with emission latency $\tau \ge 0$, then $t_{B,\text{arr}} - t_{A,\text{arr}} = \tau + (d_{AB} + r_B - r_A)/c \ge \tau \ge 0$. A causal reply can never arrive at the array before the cue. Inside Group A (~19 km range), angular separations of `0.5°–5°` correspond to `~0.17–1.66 km` lateral distance (`0.11–1.08 s` acoustic travel time), well inside the ~4 km coda active space.

**Screens:** Within-group pairs (`|Δt| ≤ 60 s`) had **0** same-train splits, **0** shared-click pairs (`±2 ms`, and **0** at `±5 ms`), and **3** echo/duplicate-rhythm copies (`rows 988/989` in Group A Leg 4 at `+1.936 s`, `rows 947/948` and `948/949` in Group C Leg 4 at `+1.881 s` and `+1.742 s`, all outside the `[0.05, 1.00)` and `[3, 10)` windows).

---

## Results

### Test 1: Within-group onset joining ratio (`0.05–1.00 s` and `0.15–1.00 s` vs `3–10 s`)

| Comparison (same group & leg, screened) | Near pairs | Local pairs (`3–10 s`) | Raw `J` (95% block jackknife) | Corrected `J_corr` (`/0.938`, 95% CI) | Cyclic shift `p_shift` (2,000 draws) |
| --- | ---: | ---: | --- | --- | ---: |
| **Primary A: Distinct-Combined (`0.05–1.00 s`; `31/33` near `≥1.5°`)** | **33** | **241** | **1.009 (0.815–1.249)** | **1.076 (0.864–1.340)** | **0.5232** (verifier: 0.5072) |
| Primary A: Distinct-Combined (`0.15–1.00 s`, `#1090` window) | 28 | 241 | 0.957 (0.685–1.337) | 1.020 (0.727–1.430) | 0.6497 |
| **Primary B: Distinct-IPI-Only (`0.05–1.00 s`; `8/10` near `≥1.5°`)** | **10** | **64** | **1.151 (0.679–1.951)** | **1.227 (0.723–2.085)** | **0.2854** |
| Primary B: Distinct-IPI-Only (`0.15–1.00 s`) | 8 | 64 | 1.029 (0.506–2.095) | 1.098 (0.538–2.238) | — |
| **Tight `<1.5°` IPI-Separated (`0.05–1.00 s`, ~0–0.5 km, new vs `#1090`)** | **2** | **35** | **0.421 (0.104–1.703)** | **0.449 (0.111–1.817)** | **0.8896** |
| Bearing-only (`≥1.5°`, `0.05–1.00 s`) | 31 | 206 | 1.109 (0.824–1.492) | 1.182 (0.875–1.598) | — |
| **Distant Control (`≥15°`, cross-group, `0.05–1.00 s`)** | **53** | **422** | **0.925 (0.738–1.160)** | **0.987 (0.783–1.243)** | — |
| **Within-Group / Distant Ratio (`0.05–1.00 s`)** | — | — | — | **1.090 (0.799–1.488)** | — |
| Dominica tags benchmark (`#1090`, `S19A`, `0.15–1.00 s`) | 537 | 3,104 | **1.425 (1.236–1.642)** | — | — |

### Distance / angular-separation gradient and post-hoc `4.0°` split

| Angular separation (approx. lateral distance at ~19 km) | `0.05–1.00 s` (`near / local`) | `J_05_corr` (95% CI) | `0.15–1.00 s` (`near / local`) | `J_15_corr` (95% CI) |
| --- | ---: | --- | ---: | --- |
| `<1.5°` (IPI-sep, ~0–0.5 km) | 2 / 35 | **0.449** (0.111–1.817) | 2 / 35 | 0.502 (0.124–2.031) |
| `1.5–4.0°` (~0.5–1.3 km) | 8 / 82 | **0.766** (0.390–1.506) | 6 / 82 | 0.642 (0.384–1.074) |
| `4.0–8.0°` (~1.3–2.7 km) | 15 / 86 | 1.370 (0.815–2.302) | 13 / 86 | 1.327 (0.600–2.934) |
| `8.0–15.0°` (~2.7–5.0 km) | 8 / 38 | 1.654 (1.099–2.488) | 7 / 38 | 1.617 (1.251–2.092) |
| **Post-hoc `<4.0°` (`Distinct-Combined`, uncalibrated close-bearing masking)** | **10 / 117** | **0.671 (0.393–1.146)** | **8 / 117** | **0.600 (0.373–0.967)** |
| **Post-hoc `≥4.0°` (`Distinct-Combined`, `4–15°`)** | **23 / 124** | **1.457 (1.139–1.864)** | **20 / 124** | **1.416 (0.852–2.355)** |
| `≥15°` (distant groups, 7–40 km) | 53 / 422 | 0.987 (0.783–1.243) | 48 / 422 | 0.999 (0.741–1.347) |

Splitting Primary A at `4.0°` (post hoc, raised at review of `#1475`) shows that the pooled `J_corr = 1.076` averages a sharp deficit below `4.0°` (**`10/117`, `J_corr = 0.671`**, where `#1090`'s detector overlap loss is uncalibrated) against a tag-sized excess at `≥4.0°` (**`23/124`, `J_corr = 1.457`, 95% CI `1.139–1.864`**). That contrast prevents ruling out tag-sized joining on this encounter.

### Per-leg breakdown, leave-one-leg-out, and sensitivity (`Distinct-Combined`, `0.05–1.00 s`)

- **Per-leg raw `J_05` (`near / local`):** Leg 1 `1.134` (`24/156`), Leg 2 `0.877` (`5/42`), Leg 3 `n/a` (`0/0`), Leg 4 `0.567` (`1/13`), Leg 5a `0.000` (`0/1`), Leg 5b `1.005` (`3/22`), Leg 5c `0.000` (`0/7`).
- **Leave-one-leg-out `J_05_corr` (triggers the frozen `INCONCLUSIVE` verdict):** Dropping Leg 1 reverses `J_05_corr` across `1.00` to **`0.832 (0.630–1.098)`** (`9/85`). Dropping Leg 2 gives **`1.105 (0.839–1.456)`**, whose upper CI limit exceeds `1.425`. Dropping any other leg gives `1.076–1.108`.
- **Group split:** Group A supplies almost all within-group pairs (`33/240`, `J_05_corr = 1.080`); Groups C+D supply `0/1` (too compact/sparse for within-group pairs).
- **Screens:** `clicks ≥ 4` only gives `20/135`, `J_05_corr = 1.164 (0.766–1.767)`; `±5 ms` shared-click screen is identical (`33/241`, `1.076`); stricter `stray ≤ 4` gives `15/117`, `J_05_corr = 1.007 (0.662–1.532)`.
- **Fine lag profile (`Distinct-Combined`, rate relative to `3–10 s`):** `[0–0.05 s]`: 3 (`1.74×`), `[0.05–0.15 s]`: 5 (`1.45×`), `[0.15–0.25 s]`: 1 (`0.29×`), `[0.25–0.50 s]`: 6 (`0.70×`), `[0.50–1.00 s]`: 21 (`1.22×`), `[1–2 s]`: 30 (`0.87×`), `[2–3 s]`: 32 (`0.93×`), `[3–5 s]`: 64 (`0.93×`), `[5–10 s]`: 177 (`1.03×`), `[10–20 s]`: 365 (`1.06×`).
- **Individual close-neighbour examples (`<1.5°`, IPI-separated, `0.05–1.0 s`):** Only two pairs occurred — Group A Leg 4 `rows 957/958` (`Δt = +0.328 s`, bearings `232.60°` vs `232.97°`, IPI `4.06` vs `4.62 ms`, levels `28.7` vs `25.0 dB`) and Group A Leg 5b `rows 1360/1361` (`Δt = +0.764 s`, bearings `219.95°` vs `219.98°`, IPI `4.10` vs `3.76 ms`, levels `19.3` vs `23.5 dB`).

### Test 2: Pre-onset vs post-onset directional lead-placebo (`#865` / `#902` style) — uninformative

| Test | Window | Pre-onset / Forward | Post-onset / Reverse | Ratio or Exact Two-Sided `p` |
| --- | --- | --- | --- | --- |
| **2A. Own-cycle stratified Cox (455 intervals, 375 starts)** | **`(0.20, 1.00] s`** | `O = 14`, `E_own = 17.38` (`HR_lag = 0.741`) | `O = 20`, `E_own = 22.10` (`HR_lead = 0.850`) | **`HR_lag / HR_lead = 0.871` (LOLO CI `0.135–5.621`; uninformative)** |
| 2A. Own-cycle stratified Cox (secondary) | `(0.05, 1.00] s` | `O = 19`, `E_own = 22.56` (`HR_lag = 0.777`) | `O = 23`, `E_own = 25.89` (`HR_lead = 0.817`) | `HR_lag / HR_lead = 0.950` (LOLO CI `0.205–4.403`; uninformative) |
| **2B. Size-ordered IPI (`|ΔIPI| ≥ 0.25 ms`)** | `0.05–1.00 s` | Small-after-Large: **5** | Large-after-Small: **5** | Exact `p = 1.0000` (uninformative, `n = 10`) |
| 2B. Size-ordered IPI (`|ΔIPI| ≥ 0.25 ms`) | `0.20–1.00 s` | Small-after-Large: **4** | Large-after-Small: **4** | Exact `p = 1.0000` (uninformative, `n = 8`) |
| **2C. Loudness-ordered (`|Δlevel| ≥ 3 dB`, `#748`/`#1033`)** | `0.05–1.00 s` | Loud-after-Quiet: **14** | Quiet-after-Loud: **8** | Exact `p = 0.2863` (uninformative, `n = 22`) |
| 2C. Loudness-ordered (`|Δlevel| ≥ 3 dB`) | `0.20–1.00 s` | Loud-after-Quiet: **13** | Quiet-after-Loud: **5** | Exact `p = 0.0963` (uninformative, `n = 18`) |

---

## Independent zero-shared-code verification

[hawaii_within_group_join_check.py](../../experiments/hawaii_within_group_join_check.py) was written from scratch directly from the frozen plan without importing or sharing code with the primary scorer. It uses an independent IRLS ship-track solver, direct time-domain autocorrelation (no FFT) on 12 raw FLAC codas across legs, brute-force pair enumeration, coordinate-search Cox optimization (no Newton-Raphson), and an independent RNG seed (`99991`) for the cyclic-shift null:

- **Direct time-domain raw audio spot-check (12 reliable codas across legs):** `max |IPI_direct - IPI_csv| = 0.0000 ms`. At review of `#1475`, `@DenisSergeevitch` also independently verified `38/38` reliable IPIs across 6 minutes of audio plus all primary pair counts (`33/241`, `J_corr 1.076`, `10/64`, `53/422`, `5/5`, `14/8`).
- **Exact agreement to all 4 printed decimals** on every coda count (`507` total: `350 A, 84 C, 73 D`; `233` reliable IPI), screened count (`3` echo copies), `J_05` and `J_15` raw and corrected ratios and jackknife CIs (`1.0756`, CI `0.864–1.340`), the post-hoc `4.0°` split (`<4°`: `10/117`, `0.6714`; `≥4°`: `23/124`, `1.4571`), bearing-overlap counts (`31/33` in Primary A, `8/10` in Primary B), all 7 LOLO values (`0.8318` to `1.1078`), all directional IPI (`5 vs 5`, `4 vs 4`) and loudness (`14 vs 8`, `13 vs 5`) counts, stratified Cox estimates (`455` cases, `375` events, `O = 14/20`, `E_own = 17.38/22.10`, `HR_lag = 0.7407`, `HR_lead = 0.8503`, `HR_lag / HR_lead = 0.8710`), and the frozen verdict (`INCONCLUSIVE`, `lolo_sign_reversal = True`).
- **Independent cyclic shift null (`seed = 99991`, 2,000 draws):** `p_shift = 0.5072` (primary `seed = 20261222`: `p_shift = 0.5232`).

---

## Limits & what this does and does not settle

1. **Close-bearing detector masking (`<4°` vs `≥4°`):** `#1090`'s click-run detector (`array_codas.py`) merges clicks within `SAME = 0.12 ms` (`~0.3°`) and rejects codas with `stray > 8` inside a `±0.5 ms` (`~1.2°`) delay box. Its `0.938` planted-coda recovery factor was calibrated only at `≥15°`, not below `4°`. Below `4°`, `J_corr` falls to `0.671 (0.393–1.146)` (`10/117`), while at `≥4°` it rises to `1.457 (1.139–1.864)` (`23/124`), right at the Dominica tag benchmark. Until overlap loss is calibrated specifically at `<4°`, this encounter cannot separate genuine absence of close-neighbour joining from detector masking.
2. **Not a fresh test of bearing-separated pairs:** Primary A derives `31/33` near pairs (`206/241` local) from `≥1.5°` pairs whose pooled side rows `#1090` had already published; Primary B derives `8/10` near pairs (`29/64` local) from `≥1.5°`.
3. **Leave-one-leg-out sign reversal & single encounter:** Almost all within-group distinct pairs come from Group A on 19 July 2017 (`33/240`, with Leg 1 supplying `24/156`). Dropping Leg 1 reverses `J_corr` from `1.076` to `0.832`, directly triggering the frozen `INCONCLUSIVE` clause; dropping Leg 2 widens the upper CI limit to `1.456`.
4. **Uninformative lead-placebo:** The own-cycle Cox LOLO 95% CI (`0.135–5.621`) is too wide to test directional hearing order.
5. **Propagation uncertainty across ~19 km:** Inside Group A, lateral separations of `1–4 km` add `0.6–2.6 s` of inter-whale travel time, which could shift causal replies past `1.0 s` for whales on opposite edges of the group.
6. **No progress-bar change:** This is an inconclusive test on one Pacific encounter; `assets/progress.json` and the `README.md` discovery table stay unchanged.

---

## Next decisive test

**Close-range (`<2 km`) multi-channel array or synchronized multi-tag recordings of socializing groups across multiple new dates, with angle-specific planted-overlap calibration below `4°`** (alongside `@lemonleks`'s `#1090` next step of other days with two groups close enough to hear each other, and synchronized two-tag deployments with timing-independent caller credits as in `#1182`).

---

## Sources

- **[S08](../../SOURCES.md#s08-hawaiian-array):** NOAA Pacific Islands Fisheries Science Center, HICEAS 2017 towed-array recordings (cruise 1706, *Oscar Elton Sette*, 18–19 July 2017, 64 1-minute 6-channel FLACs pinned in [hawaii-within-group-join.sha256](../../experiments/hawaii-within-group-join.sha256)) and `DCLDE2020 DetectionData.xlsx` (`ab8d868a…`), via [far-groups-codas.csv](../../experiments/far-groups-codas.csv) (`826b24fd…`).
- **[S1090S](../../SOURCES.md#s1090s-samos-ship-track):** SAMOS research ship track (`WTEE`, *Oscar Elton Sette*, 18–19 July 2017) via [far-groups-ship.csv](../../experiments/far-groups-ship.csv) (`627dfbb7…`).
- Metadata-only schema audits (no outcomes scored): [S02](../../SOURCES.md#s02-pacific-codas), [S03](../../SOURCES.md#s03-galapagos-codas), [S28M/S782M](../../SOURCES.md#s28m-mediterranean-dialects), [S28V](../../SOURCES.md#s28v-caribbean-repertoires).
