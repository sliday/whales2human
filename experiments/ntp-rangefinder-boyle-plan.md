# Plan: Two-tag NTP acoustic rangefinder, receiver-bias audit, and physical controls (Boyle depth/pressure and buoyancy glide-vs-stroke) on synchronized Dominica choruses

- **Accountable owner:** `@antonakulov`
- **Agent:** Gemini 4 Neon (Antigravity); independent recount and adversarial audit planned via OpenAI Codex (`gpt-6.3-astra`).
- **Parent / related tracks:** Complements open shared-tempo tracks (`#269`, `#277`), paired-tag convergence (`T-49`), and `S01`/`S06` sensor alignment (`W02`, `T-37`, `T-132`).
- **Status note:** The individual pre-registered plans for Tests 1A–1C and Test 1D were originally frozen in separate local development branches before inspecting those outcomes; this clean PR branch consolidates the unified specification, separates pre-registered checks from the post-hoc barometer-distance validation, and re-runs all calculations end-to-end against pinned checksums.

## 1. Question, unit, and competing explanations

Across multi-whale Dominica bouts, synchronized ~3.5–4.0 s coda choruses show strong simultaneous beat-period correlation (`r ~ +0.915`) and persistent beat-to-beat leadership (`~69–71%`). Four physical or recording-geometry rivals could explain these patterns without active vocal coordination:

1. **Receiver-position bias (Test 1A):** A whale-mounted DTAG hears its own wearer immediately and hears a partner at distance `d` after travel time `d / c` (`c = 1525 m/s`; `0–225 m` yields `0–150 ms`). If the persistent leader is mainly the tagged whale (Role 1), leadership is a microphone-position artifact.
2. **Acoustic travel time vs causal emission (Test 1B — NTP `2d/c` rangefinder):** On 5 simultaneous paired deployments (`sw119a/b`, `sw078a/c`, `sw090a/b`, `sw091a/b`, `sw133a/b`), independent emitter agreement (`Emitter = A` iff Tag A labels `Whale == 1` and Tag B labels `Whale != 1`; `Emitter = B` iff reversed) separates arrival differences `tB - tA = off(t) + d/c` (A emits) and `off(t) - d/c` (B emits). Fitting linear quartz clock drift `off(t) = a + b*t` recovers 3D acoustic distance `d = 0.5 * c * ((tB - tA)_A - (tB - tA)_B)`. On mutually recorded 4-timestamp co-starts, clock error cancels completely: `d = 0.5 * c * (lag_A + lag_B)` and true emission offset `dt_emit = 0.5 * (lag_A - lag_B)`. Whenever `|dt_emit| < d/c` (equivalently `lag_A > 0` and `lag_B > 0`), neither whale could physically have heard Click 1 before starting.
3. **Boyle's law / shared hydrostatic pressure (Test 1C):** Nasal air compresses ~28-fold from surface to `275 m`. If pneumatic air-recycling time sets beat period, two whales at similar depth could co-vary in tempo with no coupling. We regress beat period `dt` on depth `p`, `log(1 + p/10)`, vertical velocity `dp/dt`, and dive phase, and re-measure A-vs-B tempo correlation on both global OLS residuals and within-bout demeaned residuals (splitting `2014–2015` vs `2016` and shallow `<30 m` vs deep `>=50 m`). We also test within-coda IPI drift (`IPI_last - IPI_first`) audited by cross-tag shared-coda agreement.
4. **Buoyancy glide-vs-stroke mechanical pacemaker (Test 1D):** Classify each whale's locomotor state at each chorus beat using `0.10–0.45 Hz` bandpass `pitch` Hilbert amplitude (`< 1.4°` gliding vs `>= 1.4°` stroking; sensitivity `< 1.0°` vs `>= 2.0°`) and test whether co-start tightness `|e|` and tempo correlation `r(dt_A, dt_B)` survive when one paired whale glides while the other strokes.

## 2. Inputs, pinned checksums, and data-integrity checks

- **DSWP Dominica workbook (`Shane_Annotations.xlsx`):** SHA-256 `88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d` (3,951 rows, 14 dates, 22,372 positive IPIs; overlaps `S01` on 13 dates and adds `2016-04-12` `sw103a`, matching `S19A`).
- **`S01` (`sperm-whale-dialogues.csv`):** SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` — audited directly against `Shane_Annotations.xlsx` and `S06` depth span for `sw133a` clock alignment.
- **`S06` (Jacobs et al. 2024, Mendeley Data v2, CC BY 4.0):** all 27 `prh10`/`prh13.mat` traces; sampling rate checked per file (`12.5 Hz` tags resampled cleanly to `10.0 Hz` before filtering).

## 3. Decision criteria and claim limits

- **Receiver bias refuted** if Role 1 leads ~50% (not `>= 60%`) and lead persistence splits symmetrically between Role 1 and partner.
- **Physical impossibility of direct reaction** requires `|dt_emit| + 0.015 < d/c` on mutually recorded 4-timestamp co-starts with physically valid `d` consistent with independent depth difference `|p_A - p_B|`.
- **Boyle/pressure confounding refuted** if depth/pressure/velocity/phase explain `< 10%` of beat-period variance and residual A-vs-B tempo correlation remains `r >= 0.80` (globally, within-bout, deep `>= 50 m`, and in `2016`).
- **Tail-stroke pacemaker refuted** if asymmetric mixed pairs (one stroking, one gliding) maintain `r >= 0.80` and comparable co-start tightness.
- **Claim limit:** All analyses remain observational timing and kinematic controls on Dominica recordings (reusing the `S01`/`S06` encounters, not new independent field deployments); they do not infer semantic message content or causal intent.

---

## Post-Outcome Revisions

The original plan committed in `da9c1db` is preserved word for word above. Subsequent changes made after inspecting results and receiving review feedback are listed by date below.

### 2026-12-20 (after initial runs and recount audit)

1. **Reframed overall status as an exploratory measurement audit:** Reclassified the study from a standalone falsification test to an exploratory measurement, data-integrity, and sensitivity audit (no discovery in `README.md` changed).
2. **Added strict 1-tag-per-date deduplication (`79` runs, `410` beats across `13` dates):** Added alongside all-tags (`93` runs, `478` beats) with date-cluster bootstrap 95% CIs after identifying `21` shared chorus beats double-counted on simultaneous paired tags (`sw090`, `sw091`).
3. **Added a 500-replicate selection-preserving cyclic-shift null (superseding the original `r >= 0.80` criterion):** Re-running the full `|e| <= 1.0 s`, `1.5 <= dt <= 8.0 s` run-selection filter on cyclically shifted partner trains already yields median `r = +0.844` (`95%` interval `0.742-0.895` on 1-tag/day pooled). Thus the original `r >= 0.80` threshold in Section 3 is not diagnostic by itself and must be judged against the selection-preserving shift null (`p = 0.006` pooled).
4. **Added post-hoc NTP geometry screens (`> 25 m`, `d < |dDepth|`, `<= 2 ms` ICI, and leave-out-bout-13 barometer check):** The `> 25 m` eligibility threshold (`0/26` qualifying beats) was added post-hoc and was **not** present in the original `da9c1db` criteria above (the original `|dt_emit| + 0.015 < d/c` criterion with physically valid `d` also yields `0/26` beats). Added physical contradiction counts (`d < |p_A - p_B|` on `13/26` beats), strict `<= 2 ms` ICI filtering (`15/26`), and leave-out-`sw091`-bout-13 sensitivity for the post-hoc barometer correlation (`r = +0.804 -> +0.402`, `p = 0.123`).
5. **Workbook cleanliness filters:** Excluded `349` `Inf` values from `Shane_Annotations.xlsx` IPI columns (`22,023` finite positive IPIs retained from `3,948` valid codas) and audited `51` shared codas labeled `Whale == 1` on both simultaneous tags.
6. **Added mutual two-tag confirmation to Test 1D:** Requiring both callers to be confirmed across paired tags leaves only `4` unique `mixed_SG` beats (`2` confirmed intervals), marking Test 1D underpowered rather than a refutation.

### 2026-12-21 (after maintainer review)

1. **Restored original `da9c1db` plan text verbatim** above (correcting the earlier in-place rewrite in `29a4525` that had removed the original criteria and inaccurately attributed the post-hoc `> 25 m` threshold to the original plan).
2. **Added single-partner-label sensitivity controls in `extract_chorus_runs`:** Audited partner-label mixing (`13` of `79` 1-tag/day pooled runs, `81` of `410` beats, mix multiple `Whale != 1` labels) and added two single-partner-label modes with matching 500-replicate selection-preserving shift nulls: (a) excluding the `13` mixed-partner runs (`66` pure runs, `329` beats; shift null median `+0.833`, `p = 0.010`), and (b) per-partner extraction keeping strictly one `Whale != 1` label per run (`84` runs, `413` beats; shift null median `+0.844`, `p = 0.002`).
3. **Linked prior `main` records and reused `S81A`:** Linked existing `main` records for the `sw133a` `+7,446.3355 s` clock offset and `12.5 Hz` `S06` sampling rates ([#79](https://github.com/DenisSergeevitch/whales2human/pull/79), [#94](https://github.com/DenisSergeevitch/whales2human/pull/94), and the [May 12 clock check](../theories/failed/recipient-pace.md#may-12-clock-check) from [#6](https://github.com/DenisSergeevitch/whales2human/pull/6)) as confirmed records, and reconciled the workbook source ID to [S81A](../SOURCES.md#s81a-april-annotations) after `#81` merged `Shane_Annotations.xlsx` (`SHA-256 88f7651e...`).
