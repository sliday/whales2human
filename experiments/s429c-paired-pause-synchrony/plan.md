# Frozen Plan · Does a Companion's 30 s Foraging Pause Forecast a Paired Sperm Whale's Next Pause? (`S429C`)

- **Branch:** `research/s429c-paired-pause-synchrony`
- **Stage:** Stage 4 (cross-whale paired-tag foraging-pause forecasting with concurrent and strictly-future placebos)
- **Source:** `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, verified at runtime, never committed to Git).
- **Clock & shared-click hygiene:** Uses the exact canonical 8-date paired-tag clocks from `experiments/next_click.py::EXACT` + `known()` (splitting `sw15_078c` at `SKIP = 16346.25 s` so only measured-clock stretches are scored), applies `usual()` uniformly to every tag so 2018–2021 buzz clicks are treated as pauses on the same footing as 2014–2015 tags, and removes exact-run shared clicks via `shared(run=4, tol=0.002, near=2.5)` (never fixed `±0.15 s` nearest-click thinning).

## 1. Pair Alignment, Binning, and Feature Specification (Frozen)

1. **Pairs (11 directed pair stretches across 8 dates):** All pairs in `known()` from `EXACT` (`sw14_119a/b`, `sw15_061b/c`, `sw15_078a/b`, `sw15_078a/c`, `sw15_078b/c`, `sw15_078c2/d`, `sw15_090a/b`, `sw15_091a/b`, `sw18_140a/b`, `sw19_241a/b`, `sw21_215a/b`), scored in both directions (`A -> B` and `B -> A`), grouped by the 8 dates (`tag[:8]`) for Leave-One-Date-Out (LODO) evaluation.
2. **Preprocessing per pair `(tag1, tag2)` aligned onto `tag1`'s clock (`t2_aligned = t2 + offset`):**
   - Apply `usual()` to both tags' sorted click streams (retaining depth `z` at each click).
   - Remove cross-tag shared clicks on both tags using `shared(t1, t2_aligned, run=4, tol=0.002, near=2.5)` and `shared(t2_aligned, t1, run=4, tol=0.002, near=2.5)`.
3. **30 s aligned bins:** On the overlap `[max(t1[0], t2[0]), min(t1[-1], t2[-1])]`, partition into contiguous non-overlapping 30 s bins `k = 0, 1, ...` (`[t_start + 30k, t_start + 30(k+1))`).
   - Within each 30 s bin for whale `W`, define:
     - **`pause_W(k)`:** Total duration within the 30 s bin occupied by inter-click gaps `> 2.5 s` (clipped to the bin edges `[b0, b1]`) divided by `30.0` (so `pause_W(k) in [0, 1]`; `0` = continuous regular clicking, `1` = full 30 s pause/buzz silence).
     - **`pace_W(k)`:** Median `ln(ICI)` over valid regular intervals (`0.20 < ICI <= 2.50 s`) starting in bin `k` (requires `>= 3` regular intervals in bin `k` for B's baseline bin `k`, and `>= 1` click in bin `k` for depth).
     - **`depth_W(k)`:** Mean depth `z` (in km) of retained clicks in bin `k`.
     - **`vz_W(k)`:** Vertical velocity `(z_last - z_first) / max(t_last - t_first, 1.0)` (in m/s) within bin `k`.
4. **Eligibility:** Keep ordered transitions `(k -> k+1)` where:
   - Both whale A and whale B have `depth >= 100.0 m` in bin `k` and `>= 1` click within `±60 s` of bin `k+1` (i.e., both whales are actively foraging underwater, not at the surface),
   - Listener B has finite `pace_B(k)`, `depth_B(k)`, `vz_B(k)` in bin `k`, and bin `k+1` falls inside both tags' active dive (`depth_B(k+1) >= 100.0 m` if B clicks in `k+1`, or linear interpolated depth `>= 100.0 m`),
   - For the strictly-future placebo (`k+2`), require bin `k+2` to lie inside the overlap window as well (evaluated on the exact same eligible bin set where `k+2` exists so primary, concurrent, and future placebos are directly comparable!).

## 2. Models, Inference, and Placebos (Frozen)

- **Target:** `y = pause_B(k+1)` (listener B's foraging-pause fraction in the next 30 s bin).
- **LODO Ridge Regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring with `ddof = 1`):**
  - **`M0` (listener B own-state baseline):** `[pause_B(k), pace_B(k), depth_B(k), vz_B(k)]`.
  - **`M1` (causal companion cue):** `M0 + [pause_A(k)]`.
  - **`M_conc` (concurrent placebo):** `M0 + [pause_A(k+1)]`.
  - **`M_fut` (strictly-future placebo):** `M0 + [pause_A(k+2)]`.
- **Metrics & Inference:**
  - Equal-date mean relative MSE reduction `rel_gain = 100 * (MSE(M0) - MSE(M1)) / MSE(M0)` across the 8 dates, plus pooled `rel_gain`, positive-date count, and mean `beta_A`.
  - Exact two-sided `2^8 = 256` date sign-flip `p_date` on `dMSE_d`, 95% date-bootstrap CI (`2,000` resamples, linear quantiles), and `500`-shift circular-shift `p_shift` (shifting `pause_A` circularly within each directed pair's bin sequence).
- **Guard `G1` (active-to-active):** Restrict to bins where companion A also had `>= 3` regular clicks in bin `k` (ruling out long inter-dive silences).
- **Verification:** `--self-test` (independent AR(1) pause series gives `rel_gain <= 0`, planted lag-1 causal coupling gives `rel_gain > +5%` and `rel_gain(k) > rel_gain(k+2)`) + independent pure-Python stdlib `check.py` (exact Gaussian elimination, zero `numpy`/`scipy`) verifying counts and all LODO MSEs to `< 1e-9`.

## 3. Frozen Decision Rules

- **`CAUSAL_PAUSE_COUPLING`:** Equal-date `rel_gain(k) >= +1.0%`, `p_date <= 0.02`, `p_shift <= 0.01`, positive on `>= 6/8` dates, AND `rel_gain(k) > rel_gain(k+2)` (strictly beats the strictly-future placebo) AND `rel_gain(k) > 0.5 * rel_gain(k+1)` (not crushed by concurrent synchrony).
- **`CONFOUNDED_SHARED_STATE`:** `rel_gain(k) > 0%` and `p_shift <= 0.05`, BUT `rel_gain(k+2) >= rel_gain(k)` OR `rel_gain(k+1) >= 2.0 * rel_gain(k)`.
- **`NOT_SUPPORTED`:** `rel_gain(k) <= 0%` OR `p_date > 0.05` OR `p_shift > 0.05`.
- **`INCONCLUSIVE`:** Otherwise.
