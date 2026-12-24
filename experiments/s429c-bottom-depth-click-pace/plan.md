# Frozen Plan · Within-Dive Bottom-Phase Depth–Click-Pace Coupling Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-bottom-depth-click-pace`
- **Stage:** Stage 3 (within-whale acoustic–depth coupling during bottom foraging across 7 oceans/regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
- **Motivation:** Prior work established that sperm whale click pace changes between descent/ascent transit and deep foraging, and varies with body size (`T-1971`) and seafloor distance (`#2580` on a single Azores whale). Here we isolate the **bottom foraging phase** (`z >= 0.75 * max_dive_z` within each dive, removing descent/ascent transit trends) across all **118 listed tags in 7 regions** (`Azores`, `Dominica`, `GoM`, `Norway`, `Mediterranean`, `Delaware`, `Kaikoura`) to test whether sperm whales systematically slow or speed their regular search clicks with instantaneous foraging depth (`slope(ln ICI ~ depth_km)`), and whether male (`sex == 'M'`) and female (`sex == 'F'`) tags differ.

## 1. Click Filtering, Dive Segmentation, and Bottom-Phase Definition (Frozen)

1. **Uniform regular-click filter (`usual()`):** Because `clall.txt` lists fast buzz clicks for 2018–2021 tags only, apply `experiments/next_click.py::usual()` uniformly to every tag after sorting clicks by ascending `sss`: keep click `i` iff both its preceding gap `g[i-1] > 0.2 s` (or `i == 0`) AND its following gap `g[i] > 0.2 s` (or `i == n - 1`).
2. **Valid search-click intervals:** Between consecutive retained usual clicks `i` and `i+1`, define `ici = sss[i+1] - sss[i]` and midpoint depth `z_km = 0.5 * (z[i] + z[i+1]) / 1000.0` (requiring finite `z[i] >= 0`, `z[i+1] >= 0`, and `0.20 < ici <= 2.50 s`).
3. **Dive segmentation:** Split each tag's click stream into dives wherever the gap between consecutive raw clicks exceeds `600.0 s`. Retain dives with `max_dive_z >= 200.0 m`.
4. **Bottom foraging phase (primary):** Within each retained dive, keep valid search-click intervals whose midpoint depth satisfies `z_mid >= 0.75 * max_dive_z`. Require `>= 30` valid bottom-phase intervals AND bottom depth span `max(z_mid) - min(z_mid) >= 50.0 m` (`0.050 km`).
5. **Primary cohort:** Restrict to tags listed in `ListOfTagsUsed.txt` (118 tags across 7 regions); report an explicit all-tags sensitivity including the ~30 unlisted tags in `clall.txt`.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. Within each eligible dive `d`, compute the ordinary least-squares slope `b_d = cov(depth_km, ln_ici) / var(depth_km)` (in `ln ICI` per `km` of depth; `+` = slower clicking deeper, `−` = faster clicking deeper).
2. Aggregate to **equal-tag mean `b_tag`** (average `b_d` across eligible dives within each tag, then average `b_tag` across all eligible listed tags), AND report **equal-region mean `b_region`** across the 7 regions (plus per-region breakdown).
3. **Inference:**
   - **Two-sided tag sign-flip `p_tag`** (`10,000` flips, seed `20261224`) and **95% tag-bootstrap CI** (`2,000` resamples, linear quantiles).
   - **500-shift circular-shift null (`p_shift`, seed `20261224`):** Circularly shift `ln_ici` against `depth_km` by a random non-zero offset within each dive's bottom phase (preserving both depth-trajectory autocorrelation and ICI autocorrelation), recompute `b_tag`, and compute two-sided `p_shift = (1 + count(|b_shift - mean_shift| >= |b_obs - mean_shift|)) / 501`.
4. **Secondary & Guards:**
   - **Sex contrast (`S1`):** Difference `mean(b_tag | sex == 'M') - mean(b_tag | sex == 'F')` with two-sided label-permutation `p_sex` (`5,000` permutations).
   - **Guard `G1` (stricter bottom core):** `z_mid >= 0.85 * max_dive_z` and depth span `>= 30.0 m` (`>= 30` intervals) to exclude descent/ascent shoulders.
   - **Guard `G2` (all tags):** Include unlisted `clall.txt` tags.
   - **Guard `G3` (Spearman rank slope check):** Equal-tag mean within-dive Spearman `rho(depth_km, ln_ici)` to rule out extreme-ICI leverage.
5. **Verification:** `--self-test` (independent autocorrelated depth & ICI gives `p_shift > 0.10`, planted `+0.50 / km` slope gives `p_shift < 0.01` and recovers `~+0.50`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying exact dive/tag counts and all equal-tag/equal-region slopes to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary Listed Tags)

- **`DEPTH_COUPLED_BOTTOM`:** `|b_tag| >= 0.05` `ln ICI / km`, `p_tag <= 0.01`, `p_shift <= 0.01`, same sign in at least `5/7` regions, AND persists (same sign, `p_tag <= 0.025`, `p_shift <= 0.025`) under Guard `G1` (`z >= 0.85 * max_dive_z`).
- **`NULL_OR_NO_COUPLING`:** `p_tag > 0.05` OR `p_shift > 0.05` OR `|b_tag| < 0.02`.
- **`MIXED_OR_INCONCLUSIVE`:** Otherwise.
