# Frozen Plan · Global Intra-Train Search Acceleration and Ensuing Pause Duration (`S429C`)

- **Branch:** `research/global-train-acceleration-pause`
- **Stage:** Stage 3 (caller-side foraging-train acoustics across 7 global regions; `118` listed tags in `S429C`, zero listener claim)
- **Sources:** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, and `ListOfTagsUsed.txt`, SHA-256 `47565640...` verified at runtime). Both files are read directly; no raw data committed to Git.
- **Motivation:** Follows up [T-2472](../../theories/current/s299r-search-to-buzz.md) (where intra-train search-click acceleration `ln(ICI_first) - ln(ICI_med)` was the strongest acoustic lead forecasting imminent feeding buzzes on Norway `S299R` pre-exposure baseline, `+0.0182` nats, `p = .010`) and separates genuine *interior* train acceleration from [T-1767](../../theories/current/late-click.md)'s late-final-click effect by placing `T-1767`'s final-gap ratio inside the baseline `X0`.

## 1. Click Preprocessing and Train Segmentation (Frozen)

1. Load the `118` listed tags and their `location` (7 regions: `Azores`, `Delaware`, `Dominica`, `GoM`, `Kaikoura`, `Mediterranean`, `Norway`) from `ListOfTagsUsed.txt`. Restrict `clall.txt` strictly to these listed tags (excluding unlisted sonar-exposed tags per `T-1953`).
2. Sort each tag's clicks by time `t` (keeping unique timestamps with their depth `z`).
3. Apply `experiments/next_click.py::usual()` uniformly to every tag: drop any click whose preceding or following gap is `<= 0.20 s` (`(np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)`), so buzzes on 2018–2021 tags become uniform pauses identical to pre-2018 tags.
4. Segment each tag's usual clicks into **search-click trains** separated by any inter-click gap `>= 5.0 s`.
5. A train with clicks `t[0..K-1]` and internal gaps `g[0..K-2] = diff(t)` is **eligible** if:
   - `K >= 10` (`>= 9` internal gaps, all in `(0.20, 5.0) s`);
   - `z[0]` and `z[-1]` are finite;
   - The train is followed by a next click in the same deployment with `5.0 <= gap_after <= 600.0 s` (excluding multi-hour surface intervals / tag-off gaps; a `gap_after <= 3600 s` guard is also reported).

## 2. Features, Targets, and Cross-Validation (Frozen)

- **Baseline features `X0` (6 features, explicitly including `T-1767`'s late-final-click ratio):**
  1. `ln_n_clicks = ln(K)`
  2. `ln_train_dur = ln(t[-1] - t[0])`
  3. `med_ln_ici = median(ln(g[:-1]))` (median log-ICI of interior gaps, excluding `g[-1]`)
  4. `z_end = z[-1]` (depth at end of train, m)
  5. `dz_train = (z[-1] - z[0]) / (t[-1] - t[0])` (vertical velocity across train, m/s)
  6. `ln_last_ratio = ln(g[-1]) - med_ln_ici` (`T-1767`'s late-final-click cue, placed in baseline so added cues must improve *beyond* it)
- **Added interior acceleration features `X_add` (2 features, strictly excluding `g[-1]`):**
  1. `ln_accel_interior = mean(ln(g[0:3])) - mean(ln(g[-4:-1]))` (positive = accelerating across interior of train)
  2. `ln_accel_2472 = ln(g[0]) - med_ln_ici` (`T-2472` metric, excluding `g[-1]`)
- **Targets:**
  - **P1 (Primary — Continuous ensuing silence duration):** `y1 = ln(gap_after)`. Ridge regression (`alpha = 10.0`, features z-scored strictly on training folds, unpenalized intercept).
  - **P2 (Secondary — Short foraging pause vs long silence):** Binary target `y2 = 1` if `5.0 <= gap_after <= 30.0 s` (short foraging/buzz pause) vs `y2 = 0` if `gap_after > 60.0 s` (long silence; trains with `30 < gap_after <= 60 s` omitted from P2). L2-regularized logistic regression (`C = 0.1`, i.e., `lambda = 10.0` on z-scored features), scored by held-out mean log-loss reduction `dLL = LL0 - LL1` (nats/train).
- **Cross-validation:**
  - **Primary:** Leave-One-Region-Out (**LORO**, 7 global regions, equal-region mean `dMSE` / `dLL`), exact sign-flip `p` across the 7 regions (`2^7 = 128`, min one-sided `p = 1/128 = 0.00781`), plus Leave-One-Tag-Out (**LOTO**, equal-tag mean across all tags with `>= 10` eligible trains, 10,000-flip sign-flip `p` and 2,000-resample tag-bootstrap 95% CI).

## 3. Falsification, Placebos, and Guards (Frozen)

1. **Within-tag circular-shift null (`500` shifts, seed `20261224`):** Circularly shift `X_add` across trains within each tag (offset `>= 5` trains, tags with `>= 12` trains) and re-run full 7-region LORO ridge; compute `p_shift = (1 + count(null >= obs)) / 501`.
2. **Within-train interior-gap shuffle placebo (`seed = 20261225`):** Randomly permute the interior gaps `g[:-1]` inside each train (preserving `med_ln_ici`, `ln_train_dur`, `ln_last_ratio`, and the exact gap distribution while destroying temporal ordering) and re-run 7-region LORO; real forward order must beat shuffled-interior order.
3. **Non-Norway transfer guard (6 regions excluding `Norway`):** Re-run LORO across the 6 regions independent of `T-2472`'s Norway `S299R` dataset.
4. **Extended gap-ceiling guard (`gap_after <= 3600 s`):** Verify P1 is not an artifact of the `600 s` ceiling.
5. **Self-test (`--self-test`) & Independent stdlib `check.py`:** Pure-Python stdlib implementation (zero shared code) matching eligible train counts, `MSE0`, `MSE1`, and `dMSE` across all 7 LORO regions to `< 1e-9`.

## 4. Decision Rules (Frozen)

- **`SUPPORTED_GLOBAL_EXPLORATORY`:** P1 LORO `rel_gain >= +0.5%`, positive on `>= 6/7` regions (exact `p <= 0.0156`), LOTO tag sign-flip `p < 0.005`, circular-shift `p_shift < 0.01`, beats the within-train shuffled-interior placebo (`real_dmse > shuf_interior_dmse`), AND remains positive (`dMSE > 0`, `>= 5/6` regions) in the 6-region non-Norway guard.
- **`NOT_SUPPORTED`:** P1 LORO `dMSE <= 0`, or LOTO 95% CI upper bound `< +0.5%`, or fails circular-shift (`p_shift >= 0.05`) or shuffled-interior placebo (`real_dmse <= shuf_interior_dmse`).
- **`INCONCLUSIVE`:** Otherwise.
