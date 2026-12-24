# Does an overlapping companion coda predict a signed turn toward the joining caller?

T-1474 · @svetamorag · [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474) · 2026-12-22 · Stage 4 · Listener · Parent: `#1272` (`overlap-turn`) · [frozen pre-scoring plan](../../experiments/signed-bearing-overlap-plan.md) (`24e4913a`) · [scorer](../../experiments/signed_bearing_overlap.py) · [independent checker](../../experiments/signed_bearing_overlap_check.py) · [replay guide](../../experiments/README.md#signed-bearing-overlap-turns)

**Data-blocked for multi-date confirmation (17 of 18 public archives lack at least one required observable); exploratory single-tag pilot not supported (1 / 5 frozen gates passed: Gate 3 passed under the frozen rule; Gates 1, 2, 4, and 5 failed).** Our prior 65-test study on Dominica tags ([`theories/failed/overlap-turn.md`](../failed/overlap-turn.md), `#1272`, merged `2026-12-22`) reported no forward unsigned 3D body-turn response after overlapping companion codas (`0/51` forward movement tests passing; empirical `T47` power simulations estimated `~80%` power at `+3.26°`) and identified pre-call steadiness and heading convergence as a dominant confound. A remaining possibility was that a whale makes a modest **directed** turn toward (or away from) the joining caller's side that is diluted when unsigned turns from port and starboard are pooled.

An audit of **18 public sperm whale archives** shows that **zero multi-date public datasets** currently combine overlapping codas, calibrated caller-to-listener bearings, and continuous listener heading trajectories. Only **one single-tag, single-date public subset**—`sw061b` on `2015-03-02` ([S07](../../SOURCES.md#s07-wham-clips) 120 kHz stereo clips `1204–1422` + [S06](../../SOURCES.md#s06-depth-and-posture) `sw15_061bprh10.mat` + [S19A](../../SOURCES.md#s19a-retagged-deployment) lines `2–219`)—simultaneously contains all three physical streams on a verified clock. Using only the wearer's own codas and the tag's 45° yaw slip (`R_tw(t)` from `A/M → Aw/Mw`), we calibrated the DTAG-3 lateral hydrophone baseline (`b_y = +18.50 µs`, `d = 2.77 cm`, `R² = 0.9582`, Channel 1 = starboard, Channel 2 = port) and tested strictly causal signed 5-second heading turns (`t_pred = t_A1 + 1.0 s`) under a plan frozen before scoring.

Across **31** unambiguous two-source overlapping companion codas (`+17` starboard / `−14` port across 3 recording chunks on `sw061b`), adding the caller's signed side **worsened** leave-one-chunk-out (LORO) squared error from **`129.6004` to `208.0504 deg²`** (**`−78.4500 deg²`**; MAE **`8.1377° → 9.0855°`**, **`−0.9478°`**). The wearer turned slightly *away* from the caller (**raw `−1.9211°`**, **`M0`-residualized `−2.9310°`**, **`beta_side = −0.3148°`**), indistinguishable from within-chunk side permutations (**`p_mse = 0.8262`**, two-sided **`p_toward = 0.3566`**, null SD **`2.7395°`**). Under the **frozen Gate 3 rule** (comparing post-cue `M0`-residualized turn `|−2.9310°|` against raw pre-cue drift `|−1.6960°|` and post-cue MSE gain `−78.4500` against pre-cue gain `−1541.5348 deg²`), **Gate 3 passes** (1 of 5 frozen gates passed; Gates 1, 2, 4, and 5 fail, so the pilot verdict stands). Raw pre-cue drift on pooled Panel 1 (`−1.6960°`) ran in the same direction as raw post-cue drift (`−1.9211°`) at slightly smaller magnitude; in a **post-plan residualized pre-cue diagnostic** (added after the frozen plan; earlier revision misreported this as frozen Gate 3), `M0_pre`-residualized pre-cue turn (`+6.3937°`) exceeded post-cue `|−2.9310°|`, and on the direct `Wearer→Other` overlap subset (`n = 9`), the pre-cue placebo beat post-cue in both raw turn (`−6.0555°` vs `−4.0134°`) and MSE gain (**`+6.1678` vs `+2.3273 deg²`**). Because `sw061b` is one reused whale on one date, this pilot cannot retire the hypothesis at the species level; a definitive Stage 4 test requires **at least 99 overlapping events across `>= 7` independent dates** (for 80% power at `±5°`, assuming 15 events/date and ICC `0.10`) or **`>= 274` events across `>= 19` dates** (at `±3°`).

---

## 1. Exhaustive 18-Archive Public Feasibility Audit

Of the 18 candidate archives below, **8 were opened and verified directly by file/SHA-256** (rows 1–3: `S07`, `S06` v2, `S19A`, `S01`; row 4: `S05` workbook; row 5: `S987A` 8 CSVs; row 6: in-repo `S08` `far-groups-codas.csv`; row 7: `S09` README; row 9: `S185B` 6 track/geometry files), while **10 were checked from their descriptions, static PDFs/reports, `SOURCES.md`, `LOG.md`, and DataCite (`115` records) / Zenodo (`50` records) metadata** without downloading raw audio or external tables (row 4 `S64D`, row 8 `SADEON`/`SAON`, rows 10–17 `S272S`, `S365O`/`S59D`, `S344L`/`S344J`/`S174G`, `S431I`, `S432C`, `S147M`/`S-MAU-APP`/`S1133G`/`S506M`, `S382B`, `S04`, and row 18 API sweep), matching the [SOURCES.md](../../SOURCES.md) use-log row.

| # | Archive | Dates & Region | Verified Counts / Blockers | Overlapping Codas | Caller–Listener Bearing | Listener Heading | Status |
| --- | --- | --- | --- | :---: | :---: | :---: | --- |
| 1 | [S07](../../SOURCES.md#s07-wham-clips) + [S06](../../SOURCES.md#s06-depth-and-posture) + [S19A](../../SOURCES.md#s19a-retagged-deployment) | `2015-03-02`, Dominica (`sw061b`) | 219 verified 120 kHz stereo WAVs (218 joined, 214/218 full / 106/110 causal non-wearer measured), `sw15_061bprh10.mat` (350,694 10 Hz samples) | Yes (59 unique overlap companions) | Calibrated 1D lateral cone (`b_y = +18.50 µs`, `R² = 0.9582`) | Yes (10 Hz `head`, `pitch`, `roll`) | **Exploratory single-tag pilot ONLY (1 whale, 1 reused date)** |
| 2 | [S06](../../SOURCES.md#s06-depth-and-posture) + [S19A](../../SOURCES.md#s19a-retagged-deployment) + [S01](../../SOURCES.md#s01-dominica-dialogues) pairs | 2014–2016, Dominica (27 `prh` MATs, 9 pair dates) | 3,933 rows (`#1272`: 121 dev + 25 later spaced overlaps) | Yes | **No** (scalar range delay only, zero relative azimuth; [T-297](pair-range.md), [T-749](two-tag-labels.md)) | Yes | Excluded |
| 3 | [S06](../../SOURCES.md#s06-depth-and-posture) v2 vertical array | `2018-04-13`, Dominica | 30 five-channel WAVs (`deployment1_file001..030`) | Yes | **No** (vertical line has 360° azimuthal symmetry; bent geometry in [T-750](array-identity.md), [T-1218](vertical-line.md)) | **No** (0 temporal overlap with 2014–2016 `S06` tags) | Excluded |
| 4 | [S05](../../SOURCES.md#s05-birth-encounter) + [S64D](../../SOURCES.md#s64d-birth-drone-tracks) + [S64C](../../SOURCES.md#s64c-birth-cooperation) | `2023-07-08`, Dominica birth | Verified workbook (`b186685b…`): 5,731 codas, 17 segments, **2,122** overlapping pairs (**2,709** within `[0.01, 1.0 s]`) | Yes | **No** (single far-field hydrophone; `SegmentWhale` not linked to drone whales; [T-88](../failed/third-click.md)) | Blocked (missing 1 s audio-to-drone start times, guestbook gate, no drone yaw, 1 encounter; [T-64](birth-listeners.md)) | Excluded |
| 5 | [S987A](../../SOURCES.md#s987a-dominica-bearings-and-fluke-positions) (AVATARS) | `2024-02-29` to `03-04`, Dominica | Verified all 8 CSVs: **15,413** towed-array AoA rows + **12** visual fluke fixes | **No** (0 codas) | **No** (boat-to-whale echolocation AoA) | **No** (12 discrete photos only) | Excluded |
| 6 | [S08](../../SOURCES.md#s08-hawaiian-array) (HICEAS 2017) | `2017-07-19` (+ 3 encounters), Hawaii | `experiments/far-groups-codas.csv`: 1,642 rows, **721** codas (**84** overlapping pairs, **89** within 1 s, **43** with `|Δdelay| >= 5 ms`) | Yes | **No** (1D towed-array cone from 17–29 km; groups 7–12+ km apart; L/R ambiguity) | **No** (no body heading; 5 s turn at >10 km shifts ship bearing `<0.06°` vs `0.5°–2°` noise) | Excluded |
| 7 | [S09](../../SOURCES.md#s09-whalesonic) (WhaleSonic) | Nov 2023–Jan 2024, Norway | Verified README (`89091c83…`): 82 buoy HDF5 (78 h) + 7,488 bottom FLACs (52 d) | **No** (foraging males; no coda catalog) | Partial (click localization, no body frame) | **No** (0 orientation tags) | Excluded |
| 8 | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) / [SAON](../../SOURCES.md#saon-adeon-onsets) | 2017–2020, US Atlantic (`BLE`/`SAV`/etc.) | 127 + 33 four-channel 16 kHz FLACs on 50 cm bottom lander (790–900 m) | **No** (deep foraging clicks; PR `#1255` covers search clicks) | **No** (single lander ray only, no range) | **No** | Excluded |
| 9 | [S185B](../../SOURCES.md#s185b-bahamas-tracks) (AUTEC/NUWC) | Mar 2002, Bahamas | Verified all 6 files: **3,782** 3D track rows (`autec1..5.txt`), **3,348/3,772 (88.76%)** linear `<1 cm/s` | **No** (foraging clicks only) | **No** (`0/5` tracks verified H1 audio sync in [T-185](bahamas-echo.md)) | **No** (10 s linearly interpolated tracks) | Excluded |
| 10 | [S272S](../../SOURCES.md#s272s-duet-transitions) (Schulz 2007) | `2004-05-14` & `06-17`, Sargasso Sea | Static thesis Table 8.1 (22 codas, 1 s truncation); audited in [T-1103](../failed/partner-bearing.md) | 1–2 pairs | Static 1-pair geometry only | **No** (29–53 s constant course fits; 0 scorable events) | Excluded |
| 11 | [S365O](../../SOURCES.md#s365o-azores-arrival-angles) / [S59D](../../SOURCES.md#s59d-stereo-timing) | 2010, Azores (`pm10_222a/b`) | Static JASA PDF Figure 1 only | Reported | Static figure only | **No** (no public WAV, click tables, or `prh` files) | Excluded |
| 12 | [S344L](../../SOURCES.md#s344l-three-tag-distances) / [S344J](../../SOURCES.md#s344j-simultaneous-tags) / [S174G](../../SOURCES.md#s174g-gulf-trio) | `2002-09-11`, Gulf (`sw02_254a/b/c`) | Static PDF depth + 3 s pairwise scalar distances | **No** (creaks only) | **No** (scalar ranges only) | **No** (depth only) | Excluded |
| 13 | [S431I](../../SOURCES.md#s431i-irish-towed-survey) | `2015-09-25`, Ireland | Static PDF PAMGuard bearing plot (8 tracks, 20 min) | **No** | **No** | **No** | Excluded |
| 14 | [S432C](../../SOURCES.md#s432c-spanish-acoustic-survey) | `2007-07-19`, Bay of Biscay | Static PDF PAMGuard bearing plot (13 runs, 55 min) | **No** | **No** | **No** | Excluded |
| 15 | [S147M](../../SOURCES.md#s147m-mauritius) / [S-MAU-APP](../../SOURCES.md#s-mau-app-adult-codas-and-approaches-in-mauritius) / [S1133G](../../SOURCES.md#s1133g-mauritius-dialogue) / [S506M](../../SOURCES.md#s506m-mauritius-transcripts) | 2013–2024, Mauritius | Checked from reports/metadata: Viethen (2024, `S-MAU-APP`) describes the **OPALE** 5-hydrophone localization antenna (`27/50` analysed recordings), and Giraudet slides show 3-hydrophone delays, but no public array files or whale headings are linked | Narrative / reports | **No public files** (OPALE 5-ch array is a **lead** for caller directions, but array audio/bearings are not publicly linked) | **No** (no public whale headings or 3D tracks) | Excluded (OPALE lead) |
| 16 | [S382B](../../SOURCES.md#s382b-bleik-stereo) | `2011-07-23`, Bleik Canyon | 1 stereo 44.1 kHz hull WAV (3 males + orcas) | **No** (slow clicks only) | **No** (uncalibrated hull baseline) | **No** | Excluded |
| 17 | [S04](../../SOURCES.md#s04-may-recordings) | `2018-05-20` & `05-23`, Dominica | 27 mono 60 kHz tag sheets (`sw140a/b`, `sw143a`) | Yes | **No** (mono audio) | **No** (`prh` files not public) | Excluded |
| 18 | 2024–2026 DataCite / Zenodo / CETI sweep | Global (`S682D`, `S492G`, `S147C`, `zenodo.25462167`, `24578501`) | 115 DataCite + 50 Zenodo records audited | Buzzes / pinger trials / forehead simulation / vowel reanalysis | **No** | **No** | Excluded |

---

## 2. Outcome-Blind Physical Calibration on `sw061b` (`2015-03-02`)

Before scoring any turn outcome, we calibrated the DTAG-3 stereo geometry of `sw061b` purely from static orientation physics and the wearer's own codas (`Focal == 1`):

1. **Whale-frame handedness:** `pitch > +0.5 rad` (`n = 43`) yields median 10 s depth change `−12.34 m` (ascending), `Aw_z = +1.00 g` upright, `Mw_z ≈ −20 µT < 0` (Dominica magnetic dip), and `head = atan2(-Mw_y, Mw_x)` on flat upright samples (`n = 481`). Thus **`+x_w` = forward**, **`+y_w` = starboard**, **`+z_w` = dorsal (up)**, and **`Δhead > 0` = turning starboard**.
2. **Tag-to-whale rotation `R_tw(t)`:** Reconstructed via the Triad method from `(A, M) → (Aw, Mw)` (`|R_tw A − Aw| = 0.000000`, `det(R_tw) = +1.000000`). Across the 10 stereo chunks (`t = 126–7,327 s`), the tag slipped **45° in yaw** (`+14.2° → −30.7°`) and **26° in roll** (`+12.6° → −13.7°`), explaining why [T-914](stereo-caller-label.md) observed the wearer's stereo delay drifting across chunks.
3. **Lateral hydrophone baseline:** Across the 6 major chunks (`n >= 5` wearer codas, `103` wearer codas; **214/218** total codas measured by pure-stdlib 2–45 kHz FFT ×16 cross-correlation, matching T-914's `214/218`), the wearer's own inter-channel delay $\tau = t_{\text{ch2}} - t_{\text{ch1}}$ tracks the tag-frame lateral projection of the rostrum $R_{01}(t)$ linearly:

| Recording chunk | Wearer `n` | Median `tau` (µs) | MAD (µs) | `R01(t)` |
| --- | ---: | ---: | ---: | ---: |
| `sw061b001_124` | 29 | −7.81 | 1.04 | −0.253 |
| `sw061b001_513` | 15 | −4.17 | 1.04 | −0.226 |
| `sw061b001_629` *(excluded from fit, `n < 5`)* | 4 | +1.04 | 0.00 | −0.221 |
| `sw061b001_3872` | 24 | +0.26 | 1.82 | +0.016 |
| `sw061b001_4333` | 12 | +1.04 | 0.52 | +0.058 |
| `sw061b001_7071` | 11 | +7.29 | 1.56 | +0.505 |
| `sw061b001_7223` | 12 | +8.85 | 1.04 | +0.516 |

OLS across the 6 major chunks yields **`tau0 = −0.987 µs`**, **`b_y = +18.498 µs`** (`d = 2.77 cm`), **`R² = 0.9582`**, **`RMSE = 1.199 µs`**. Because $b_y > 0$, **Channel 1 is starboard (`+y_t`) and Channel 2 is port (`−y_t`)**. Even with full front-back cone ambiguity, any external coda clearing the 2D yaw dead zone $|\tau_A^{\text{causal}} - \tau_0| > |R_{01}(t_{A1})|\cdot |b_y|$ has an unambiguous port (`−1`) vs starboard (`+1`) shortest-turn half-plane; the 3D yaw+roll sensitivity additionally requires $|\tau_A^{\text{causal}} - \tau_0| > (|R_{01}| + |R_{21}|)\cdot |b_y|$.

---

## 3. Pilot Results on `sw061b` (`2015-03-02`, Frozen Plan `24e4913a`)

Of **59** unique non-wearer codas overlapping a wearer coda within `[0.01, 1.00] s`, **2** lacked `>= 3` clean causal clicks by `t_pred = t_A1 + 1.0 s`, **9** failed the `|Δτ| > 4 µs` two-source screen (**48** kept), **13** failed pre-outcome pitch (`|pitch| < 60°`) or circular resultant (`R >= 0.90`) screens (**35** kept, **0** additional target drops), and **4** fell inside the 2D tag-yaw dead zone, leaving **`n = 31`** (`+17` starboard / `−14` port across 3 `REC` chunks; **`n = 25`** clearing the 3D yaw+roll dead zone).

| Panel | `n` (`+`/`−`, RECs) | Post LORO MSE `M0 → M1` (`deg²`) | Gain (`deg²`) | MAE `M0 → M1` (`°`) | Raw / Resid Toward (`°`) | `beta_side` (`°`) | Perm `p_mse` / `p_toward` | Pre-Cue Placebo Toward (`°`) & Gain (`deg²`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Panel 1 (Pooled Overlaps)** | **31** (`+17`/`−14`, 3) | **129.6004 → 208.0504** | **−78.4500** | **8.1377 → 9.0855** | **−1.9211 / −2.9310** | **−0.3148** | **0.8262 / 0.3566** | raw `−1.6960`, resid `+6.3937`, gain `−1541.53` |
| Panel 1a (`Wearer→Other`) | 9 (`+7`/`−2`, 2) | 105.0208 → 102.6935 | +2.3273 | 7.4066 → 7.1697 | −4.0134 / −1.4977 | −1.6811 | 0.6853 / 0.6693 | raw `−6.0555`, resid `−1.5328`, gain **`+6.1678`** |
| Panel 1b (`Other→Wearer`) | 22 (`+10`/`−12`, 3) | 177.2259 → 102.2987 | +74.9272* | 9.2058 → 7.7946 | −1.0651 / +1.4296 | +0.0749 | 0.0220* / 0.4176 | raw `+0.0874`, resid `+9.5552`, gain `−377.12` |
| Panel 2 (All Incoming) | 49 (`+28`/`−21`, 3) | 1601.2426 → 1330.9030 | +270.3396* | 19.1334 → 17.8940 | −1.4900 / +11.3006 | −0.4518 | 0.1968 / 0.6424 | raw `−0.3632`, resid `+17.3317`, gain `−739.33` |
| Panel 2b (Strictly Non-Overlap) | 12 (`+7`/`−5`, 3) | 6504.8840 → 6718.8874 | −214.0034* | 46.7012 → 47.7925 | −2.1973 / +37.2319 | −1.3208 | 0.6683 / 0.6264 | raw `+1.6271`, resid `−42.7630`, gain `+113.81` |

*\*Depth-extrapolation artifact diagnosed by leave-one-REC-out influence:* `sw061b001_124` and `sw061b001_3872` occur near the surface, whereas the single eligible overlap in `sw061b001_7071` (`S19A` line `172`, `t_A1 = 7,176.4 s`) occurs at depth; holding out `7071` forces the linear `depth_pred_m` term trained on shallow chunks to extrapolate wildly (`M0 = −31.44°`, `M1 = −52.62°`, `ΔSE = −2,102.45 deg²` on Panel 1). Dropping `sw061b001_7071` (`n = 30` shallow events) eliminates the extrapolation and still leaves Panel 1 **negative** (`gain = −7.4468 deg²`, `toward_resid = −0.4130°`, `beta = +0.4816°`), and in a post-hoc shallow-only check of Panel 1b (`n = 19` in the independent verifier) the apparent `+74.93 deg²` MSE jump collapses to `+3.4640 deg²` (`toward_resid = +1.0347°`, `beta = +0.5179°`). On Panel 2b shallow-only (`n = 9`), LORO MSE is `159.049 → 159.443 deg²` (`gain = −0.394 deg²`, raw toward `−2.438°`, `beta = −1.118°`).

### Panel 2 Partition & Overlap-Specific Contrast (Plan Section 4.2)

Panel 2 (`n = 49` unambiguous incoming non-wearer codas) partitions cleanly into **`31`** verified two-source overlapping codas (`Panel 1`), **`12`** strictly non-overlapping incoming codas (`Panel 2b`: `min |t_A1 − t_B1| > 1.0 s` and zero temporal overlap with any wearer coda), and **`6`** excluded overlap-adjacent codas (removed from Panel 2b after review caught 4 unresolved overlaps in the first draft): **4** `[0.01, 1.00] s` overlaps failing the `|Δτ| > 4 µs` two-source screen (`S19A` lines `101`, `103`, `107`, `120`), **1** simultaneous overlap (`line 43`, `|Δt| = 0.0031 s`), and **1** duration-overlapping coda (`line 175`, starts `1.0583 s` from a wearer onset while that wearer coda is still active).

Comparing **Panel 1 (`n = 31` two-source overlaps)** against **Panel 2b (`n = 12` strictly non-overlapping)** (`total n = 43`):
- **Raw `Y_toward` contrast (`overlap − non-overlap`):** **`+0.2762°`** (`−1.9211°` vs `−2.1973°`; both groups drift ~2° away).
- **Shared-`M0` residualized `Y_toward` contrast:** **`−18.4906°`** (`+0.8607°` vs `+19.3513°`, within-REC permutation two-sided **`p = 0.7393`**; distorted by `sw061b001_7071` depth extrapolation).
- **Interaction model (`M0 + side + is_overlap` vs `+ is_overlap × side`):** LORO MSE `939.6153 → 880.7775 deg²` (`gain = +58.8378 deg²`, `beta_inter = +0.3631°`, `p_mse = 0.2298`).
- **Post-hoc shallow-only contrast (dropping `sw061b001_7071`; `n = 30` vs `n = 9`, `total n = 39`):** raw `Y_toward` diff **`+0.7063°`** (`−1.7315°` vs `−2.4377°`), shared-`M0` residualized diff **`+0.7320°`** (`−1.5380°` vs `−2.2700°`, **`p = 0.7852`**), and interaction LORO MSE **`72.1410 → 74.7952 deg²`** (**`gain = −2.6542 deg²`**, `beta_inter = +0.2910°`, **`p_mse = 0.6853`**). Overlapping codas show no excess directed turn over non-overlapping incoming codas.

### Frozen Gate Ledger (Plan Section 4.4)

- **Gate 1 (LORO `ΔMSE > 0` & `ΔMAE >= +0.25°`):** **FAIL** (`−78.4500 deg²`, `−0.9478°`).
- **Gate 2 (Within-`REC` perm `p_mse < 0.05` & `p_toward < 0.05`):** **FAIL** (`p_mse = 0.8262`, `p_toward = 0.3566`).
- **Gate 3 (Frozen pre-cue placebo: `|toward_resid| > |pre_toward_raw|` & `post ΔMSE > pre ΔMSE`):** **PASS** (`|−2.9310°| > |−1.6960°|` and `−78.4500 > −1541.5348 deg²`). *(Post-plan diagnostic added after freezing: comparing `|toward_resid|` against `M0_pre`-residualized pre-cue turn `|+6.3937°|` fails; an earlier draft mistakenly printed that post-plan check as Gate 3.)*
- **Gate 4 (Cross-chunk sign consistency & drop-largest-REC gain > 0):** **FAIL** (`fold_betas` flipped sign `−2.97°`, `+1.20°`, `+0.48°`).
- **Gate 5 (`>= 5` independent dates & 80% power at `±5°`):** **FAIL** (`n_dates = 1`, reused `sw061b`).
- **Total:** **1 / 5 frozen gates passed** → verdict **PILOT NOT SUPPORTED & DATA-BLOCKED FOR MULTI-DATE CONFIRMATION**.

### Planned Sensitivities & Controls (Panel 1)

- **Channel-polarity flip control:** Negating `side → −side` inverted `toward_raw` (`−1.921066° → +1.921066°`) and `beta_full` (`−0.314812° → +0.314812°`) identically (`sum = 0.00e+00`) and left LORO MSE gain invariant (`diff = 0.00e+00`).
- **3D yaw+roll dead zone (`n = 25`):** MSE `109.390 → 91.734` (`+17.656 deg²`), but `toward_resid = +0.040°` and `beta = −0.071°` (null).
- **5 s spaced anchors (`n = 21`):** MSE `328.949 → 471.935` (`−142.987 deg²`), `toward_resid = −4.615°`, `beta = −0.384°`.
- **Continuous lateral cue `u_wy` (`n = 31`):** MSE `129.600 → 182.370` (`−52.770 deg²`), `toward_resid = −2.931°`, `beta = −0.575°`.
- **2 s and 10 s horizons (`n = 31`):** `toward_resid = −5.863°` (`beta = −1.128°`) and `−15.736°` (`beta = −3.760°`) — both negative (away) with LORO MSE dominated by line `172`.
- **Pre-`t_A1` baseline (drop `during_signed_turn_1s`, `n = 31`):** MSE `250.911 → 400.889` (`−149.978 deg²`), `toward_resid = −4.219°`.
- **LORO hardware calibration (`n = 30`):** MSE `167.028 → 231.659` (`−64.632 deg²`), `toward_resid = −3.795°`, `beta = −0.488°`.
- **Fold-slope stability:** `fold_betas` flipped sign across the 3 chunks (`−2.9709°`, `+1.2045°`, `+0.4816°`).

### Behavioral Counterexamples (`S19A` row numbers, header = 1)

- **Sustained turn *away* from a port caller (`sw061b001_3872`):** On lines `91` (`W→O`, `tau = −9.90 µs`, port), `92` (`O→W`, `−24.74 µs`), and `94` (`O→W`, `−12.50 µs`), `sw061b` was already curving starboard before the calls (`pre5 = +9.71°, +16.45°, +20.02°`) and continued turning starboard away from the port caller (`post5 = +16.24°, +20.86°, +19.43°`; `toward = −16.24°, −20.86°, −19.43°`).
- **Sustained turn reversing *away* from a starboard caller (`sw061b001_124`):** On lines `31` and `33` (`O→W`, starboard `tau = +6.25, +4.17 µs`), `sw061b` reversed from starboard (`pre5 = +6.85°, +7.53°`) to port (`post5 = −3.09°, −7.95°`). Conversely, line `13` (`O→W`, port `−10.68 µs`) turned sharply toward port (`post5 = −30.21°`, `toward = +30.21°`), where `M0` predicted `+0.91°` and `M1` moved the forecast the wrong way to `+1.43°`.

---

## 4. Independent Zero-Shared-Code Verification

[experiments/signed_bearing_overlap_check.py](../../experiments/signed_bearing_overlap_check.py) re-implements the pipeline with zero shared code: independent MAT v5 and WAV parsers, exact `decimal.Decimal` click-time sums and `[0.01, 1.00] s` overlap boundaries, Cholesky ridge factorization (`L L^T`), and a **zero-FFT time-domain biquad high-pass (2 kHz) + parabolic normalized cross-correlation** delay estimator:

- **Exact arithmetic match on Panel 1, placebo, Gate 3, Panel 2b, and overlap contrast:** max kinematics difference (`pre5`, `post5`) **`0.00e+00°`**, Panel 1 LORO `MSE0` diff **`8.53e-14`**, `MSE1` diff **`1.14e-13`**, `beta_side` diff **`1.11e-16`**, pre-cue placebo max diff **`3.64e-12`** (independently confirming frozen Gate 3 = PASS, post-plan residualized check = FAIL), Panel 2b (`n = 12`, exact 12/12 membership match & exact-Decimal non-overlap verified) max MSE diff **`9.09e-13`**, full overlap contrast errors **`<= 7.96e-13`**, and shallow-only overlap contrast errors **`<= 1.33e-15`**.
- **Zero-FFT acoustic robustness:** Time-domain calibration gives `tau0 = −1.124 µs`, `b_y = +18.773 µs` (`d = 2.82 cm`), `R² = 0.9531` (`212/218` full, `104/110` causal non-wearer). It selects `n = 29` Panel 1 overlaps (29/29 shared rows agree **100%** in port/starboard sign; only near-threshold lines `11` and `29` drop) and all `12/12` strictly non-overlapping Panel 2b rows, yielding the identical verdict (`Panel 1` `MSE 425.8848 → 523.1669`, `gain = −97.2821 deg²`, `toward_raw = −2.6344°`, `toward_resid = −5.8186°`, `beta = −0.6576°`; frozen Gate 3 = PASS, post-plan resid = FAIL; shallow-only `n = 28`: `MSE 58.2983 → 62.3767`, `gain = −4.0785 deg²`; `Panel 2b` `n = 12`: `MSE 6504.8840 → 6718.8874`, `gain = −214.0034 deg²`).

---

## 5. Power & What Minimal Synchronized Archive Would Settle This

In empirical power simulations on `sw061b` (`200` trials per planted effect), Panel 1 (`n = 31`, observed `M0` residual SD **`11.384°`**) has **`80.5%`** power for a large `±5.0°` systematic turn (`85.5%` on `toward_resid` alone), **`11.5%`** at `±3.0°`, and **`0.0%`** at `±2.0°`—and comes from **one whale on one reused date**.

To run a confirmatory Stage 4 listener test (two-sided $\alpha = 0.05$, 80% power, assuming `m = 15` eligible overlapping codas per encounter-date and within-date ICC $\rho = 0.10$, design effect $\text{DEFF} = 2.4$):

- **For a `±5°` directed turn:** **`N_iid = 41`** independent events → **`N = 99` overlapping events across `>= 7` independent dates**.
- **For a `±3°` directed turn:** **`N_iid = 114`** independent events → **`N = 274` overlapping events across `>= 19` independent dates**.

**Required archive specification:** Either (a) multi-date **stereo DTAG / open bio-logger** deployments (with `prh` orientation `A/Aw/M/Mw/head/pitch/roll` + continuous stereo audio `>= 96 kHz` + coda annotations, extending `S07` beyond `sw061b` to `>= 7` independent dates), or (b) **synchronized drone/tag/array encounters** with `< 1 s` absolute clock alignment, independent 2D/3D acoustic caller localization linked to tracked whales, and verified pre-call heading trajectories (for example, requesting raw multi-hydrophone recordings from the **Mauritius OPALE five-hydrophone antenna** documented in `S-MAU-APP` paired with synchronized listener headings). Keep the causal prediction rule (`t_pred = t_A1 + 1.0 s`), pre-cue signed convergence placebo, and within-encounter shift null frozen. No discovery changed and the translation progress bar stays at **7 / 28 (25%)**.
