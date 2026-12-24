# Frozen plan: Do hunting sperm whales actively keep their spacing in a rank?

Written 2026-12-23 before any speed value in `experiments/adeon/heading-windows.csv` (`ADEON4`, 2019–2020) or `experiments/adeon/season-windows.csv` (`ADEON2`, 2017–2018) was read or scored.
Owner: `@AndreyBobrov` · Stage 4 (`LISTENER`) · Track ID to follow draft PR number (`T-<PR>`).

## 1. Scientific question and closest prior result

**Closest result, shared encounters, and distinguishing observation.** The merged discovery [Side by side](../../discoveries/side-by-side.md) (`#1254`, `@abarsegov`) found that foraging sperm whales at Blake Escarpment spread out abreast across the group's course (`cos 2θ = −0.50`, `−0.60` to `−0.28`, `−0.44` with the course from other recordings) and explicitly named the next listener test: *"A whale can keep its place by ear, but the rank alone does not show that it does... The next test is what happens when a gap between neighbours grows or shrinks."* Related studies on the same [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) landers found that a neighbour's velocity adds `+0.01 (−0.03 to +0.06)` beyond a pooled group course ([T-1522](../../discoveries/group-keeps-course.md)), that regular clicks and pauses show no clear reaction on 183 files of 2019–2020 ([T-1255](../../theories/failed/neighbour-clicks.md), inconclusive by its own injection gate), and that 3-click accelerations and 8 s pauses produced no reliable 3D angular bend on 26 files of `BLE` and `SAV` ([T-1060](../../theories/failed/adeon-3d-listener.md)). We share the `ADEON4` (`2019–2020`) and `ADEON2` (`2017–2018`) recordings with `#1254`, `#1255`, and `#1522` (reused encounters; never previously scored for horizontal spacing regulation or proximity steering). The distinguishing observation is whether a focal whale `B`'s **next 1-minute sideways velocity residual** (after removing `B`'s own prior sideways velocity and the group's pooled past course) systematically steers **away from a close separated neighbour `A` (`d_0 < 900 m`)** (negative slope `s_near` along `α_{B→A} = q_B · n_{B→A}`), and/or **toward a wide neighbour (`900 ≤ d_0 < 2,200 m`)** (`s_wide − s_near > 0`), beyond different-day strangers placed at the same relative geometry.

### Competing explanations

1. **H1 — Active acoustic spacing / rank-keeping (Stage 4 · Listener):** Each foraging whale hears its neighbours' clicks (which localize `A` in bearing and range) and actively adjusts its horizontal velocity to regulate lateral spacing in the rank: steering **away** when a neighbour is too close (`d_0 < 900 m`, `s_near < 0`) to prevent foraging-swath overlap, and/or steering **toward** wider neighbours (`900 ≤ d_0 < 2,200 m`, `s_wide > 0`, contrast `s_wide − s_near > 0`) to maintain group cohesion, or yielding when a neighbour actively closes the gap beyond the shared group course (`γ_close < 0`).
2. **H0 — Passive parallel swath / independent foraging (strongest rival):** Whales begin scattered across a broad front (or continental-slope foraging corridor) and travel independently along a shared steady course ([T-1522](../../discoveries/group-keeps-course.md)). No individual steers in response to a neighbour's proximity or closing motion. Once `B`'s own prior sideways velocity and the pooled past group course are removed, `s_near ≈ 0`, `s_wide − s_near ≈ 0`, stranger-adjusted `Δs_stranger ≈ 0`, and `γ_close ≈ 0`.

## 2. Data provenance, overlap audit, and split

All observations come from the 4-channel bottom-mounted tetrahedral landers of the Atlantic Deepwater Ecosystem Observatory Network ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire / JASCO Applied Sciences, BOEM/ONR/NOAA NCEI `doi:10.25921/0ysj-0c90`, public archive).

| Split | Season & deployments | Date span (UTC) | Source files & SHA-256 pins | Prior uses & independence status |
| --- | --- | --- | --- | --- |
| **Development (seen before freeze)** | `ADEON3` (`2018–2019`, 16 kHz, `BLE AMAR384`, 71 multi-whale recordings on 34 dates) | `2018-11-25` to `2019-10-23` | Streamed directly from NOAA GCS; exact file names, byte sizes, and SHA-256 digests in [`dev-files.csv`](dev-files.csv). Extracted via unmodified `experiments/adeon/lander.py` + `heading.py` (`on_ellipsoid = 0.9922`, `delay_error = 19.2 ms`). | Reused from `#1254` / `#1060` development. Strictly separated by >1 month from both `ADEON2` (`≤ 2018-10-24`) and `ADEON4` (`≥ 2019-11-26`); excludes the late-October/November 2019 `AMAR384`/`AMAR705` simultaneous overlap period. |
| **Frozen evaluation — Season 1** | `ADEON4` (`2019–2020`, 16 kHz, `BLE AMAR705`, `SAV AMAR679`, `WIL AMAR532`, `CHB AMAR706`) | `2019-11-26` to `2020-11-04` (`84` station-days total in table; `20` multi-whale focal days) | `experiments/adeon/heading-windows.csv` (`e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f`), `experiments/adeon/heading-pairs.csv` (`3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d`) | Reused recordings from `#1254` (`shared-course.md`, `side-by-side.md`), `#1255` (`neighbour-clicks.md`), and partially `#1060` (`experiments/adeon-listener.sha256`, `ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5`). **Zero `speed` values read before this commit** (geometry/denominator audit only). |
| **Frozen evaluation — Season 2** | `ADEON2` (`2017–2018`, 8 kHz 4×mono, `BLE AMAR501`/`508`, `WIL AMAR379`/`511`) | `2017-12-02` to `2018-10-24` (`64` station-days total in table; `14` multi-whale focal days) | `experiments/adeon/season-windows.csv` (`824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8`), `experiments/adeon/season-pairs.csv` (`3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0`) | Reused recordings from `#1522` (`group-keeps-course.md`). **Zero `speed` values read before this commit** (geometry/denominator audit only). |

**Honest scope statement:** Because `ADEON4` and `ADEON2` are reused encounters from `#1254` / `#1522` (at essentially one site, Blake Escarpment `BLE`, plus sparse `SAV`/`WIL`/`CHB` days), this is a **frozen pre-registered test of a new behavioral mechanism on previously tracked recordings**, not an independent new population. Repeated individuals across years cannot be excluded. After scoring, we will also verify a stratified sample of raw 4-channel `ADEON4` FLAC files directly from NOAA GCS against `heading-windows.csv` and `experiments/adeon/test-files.csv`.

## 3. Complete method (all rules and constants frozen)

A reader with this plan and the four CSV files above can reproduce every count and statistic without reading `score.py`.

### 3.1 Coordinate frame and constants (copied from `experiments/adeon/lander.py` and `heading.py`)

- **Lander depths (`H`, m):** `ble = 868.0`, `sav = 790.0`, `wil = 460.0`, `chb = 401.0`, `jax = 317.0`, `hat = 291.0`, `vac = 212.0`.
- **Window duration:** `STEP = 30.0 s`. Window index `t` covers `[30t, 30(t+1)) s`.
- **Individual wandering scale:** `SPREAD = 0.7 m/s`.
- **Group-course shrinkage prior:** `PRIOR = 2.16`.
- **Target speed clip:** `[-2.5, +2.5] m/s`.
- For each window row `(recording, station_day, windows, whale, window, speed, error, bearing, range, depth)`:
  - Horizontal range `h = sqrt(max(range^2 − (H − depth)^2, 0))`.
  - Lander-frame 2D horizontal coordinates `p = (h cos(bearing), h sin(bearing))`.
  - Sideways (cross-track) unit vector `q(bearing) = (−sin(bearing), cos(bearing))`.
  - Window precision weight `w_t = 1 / (error^2 + 0.7^2)`.

### 3.2 Forecast origins, eligibility, and exclusions

Within each recording having at least two tracked whales (`len(whales) >= 2`), evaluate non-overlapping 1-minute forecast origins `k = 2, 4, 6, ..., windows − 2` (so target blocks `[k, k+1]` are strictly disjoint across consecutive `k`). At each `(recording, whale B, k)`:

1. **Past history of `B`:** Collect all present windows of `B` in `[max(0, k − 4), k − 1]` (`pb_4`, up to 2 min) and `[max(0, k − 8), k − 1]` (`pb_8`, up to 4 min). Exclude as `insufficient_past` if `len(pb_4) < 2`.
2. **Complete follow-up of `B`:** Collect present windows of `B` in `[k, k + 1]` (`fb_2`). Exclude as `missing_followup` if `len(fb_2) < 2` (never impute missing windows).
3. **Focal outer-edge buffer (`h_B`):** Let `h_B = median(h in pb_4)`. Exclude as `out_of_range_B` unless `250.0 < h_B <= 2800.0 m`. *(Rationale from pre-freeze kinematic simulation: whales near the `3,500 m` detection limit moving outward vanish before `k+1`, creating a spurious `+0.020 m/s` inward survivorship bias; a `700 m` buffer eliminates this bias completely.)*
4. **Target and weight:**
   - `v_{B,next} = clip(mean(speed in fb_2), −2.5, +2.5)`.
   - `err_next = sqrt(sum(error^2 in fb_2)) / 2`, precision weight `w_B = 1 / (err_next^2 + 0.7^2)`.
5. **Pooled past group course `U_all` (strictly past `< k`):** Over all whales `i` in the same recording with `>= 2` present windows in `[max(0, k − 8), k − 1]`, let `M_i = sum_t w_t q_t q_t^T`, `rhs_i = sum_t w_t speed_t q_t`, and `n_i = count`. Solve `(2.16 I_2 + sum_i M_i / n_i) U_all = sum_i rhs_i / n_i`. Let `brg_B` be the `bearing` of the latest window in `pb_4`, `q_B = q(brg_B)`, and `v_grp_all = U_all · q_B`.
6. **Eligible separated neighbours `A != B`:** A whale `A != B` in the same recording qualifies at `k` if:
   - Pair `(A, B)` appears in `heading-pairs.csv` / `season-pairs.csv` (echo-screened in `heading.py` with `copy_share < 0.25`) with **`degrees_apart >= 5.0`**,
   - `A` has `>= 2` present windows in `[max(0, k − 4), k − 1]` (`pa_4`),
   - `h_A = median(h in pa_4)` satisfies `250.0 < h_A <= 3500.0 m`,
   - Horizontal separation `d_0 = hypot(x_A − x_B, y_A − y_B) >= 10.0 m`, where `x_i = median(x in p_i4)` and `y_i = median(y in p_i4)`.
   - Exclude `(rec, B, k)` as `no_eligible_neighbour` if zero `A` qualify.
7. **Nearest neighbour `A*` and observable projection `α`:** Select `A*` minimizing `(d_0, whale_id_A)`. Let `n_{B→A*} = (p_{A*} − p_B) / d_0` and
   $$\alpha \;=\; q_B \cdot n_{B \to A^*} \;\in\; [-1, +1].$$
   If whale `B` steers horizontally along `n_{B→A*}` at speed `s` (positive = toward `A*`, negative = away from `A*`), its exact sideways velocity projection is `s · α`.

### 3.3 Baseline forecast `M0` and primary estimand `s_near`

- **Baseline `M0` (Leave-One-Station-Day-Out precision-weighted OLS):** On each evaluation cohort, predict `v_{B,next}` from `[1, v_{B,last}, v_{B,mean}, v_grp_all]` where `v_{B,last}` is the speed of the latest window in `pb_4` and `v_{B,mean} = mean(speed in pb_8)`. For every station-day `d`, fit `M0` using `w_B`-weighted least squares strictly on all other station-days `d' != d`, and set `e_B = v_{B,next} − v_hat_{B,M0}`.
- **Primary estimand (`s_near`, m/s, pooled `ADEON4 + ADEON2`):** Restrict to focal forecasts with a close nearest neighbour `d_0 < 900.0 m` (chosen from `ADEON3` dev median spacing `635 m` and `formation-plan.md`'s `895 m` median distance, before touching evaluation speeds):
  $$s_{\text{near}} \;=\; \frac{\sum_{i : d_0 < 900} w_{B,i} \, e_{B,i} \, \alpha_i}{\sum_{i : d_0 < 900} w_{B,i} \, \alpha_i^2}.$$
- **Uncertainty & inference (station-day cluster unit):**
  - `95%` confidence interval via `10,000` whole-station-day bootstrap resamples (`seed = 20261223`) of `(N_d, D_d)` where `N_d = sum_{i in d} w_i e_i α_i` and `D_d = sum_{i in d} w_i α_i^2`.
  - Exact Monte Carlo two-sided `p_flip` via `10,000` whole-station-day sign-flips of `N_d` holding `D_d` fixed.
  - Sensitivity to dominant group: report `max_day`, `max_day_share`, full leave-one-station-day-out range, `drop_max_est` + `drop_max_ci95`, and `eq_day_mean` (mean of per-day slopes across days with `D_d >= 1.0`).
  - **Different-day stranger control (`1,000` draws):** For each focal `B` in `d_0 < 900 m`, randomly pair `B` with a focal whale position `p_{A*}` from a *different* station-day falling in `10 <= d_0 < 900 m` in the same lander frame, compute `α_stranger = q_B · (p_{A*} − p_B) / d_0`, and compute `s_stranger`, `Δs_stranger = s_near − s_stranger`, and two-sided empirical `p_stranger`.

### 3.4 Pre-registered secondary endpoints and sensitivity checks

Reported transparently alongside the primary test (never used to rescue a failed primary verdict):
1. **Wide-neighbour slope `s_wide`** (`900 <= d_0 < 2,200 m`) and **Equilibrium contrast `s_wide − s_near`** (`95%` day-bootstrap CI and `p_flip`).
2. **4-bin distance profile:** `< 600 m`, `600–900 m`, `900–1,500 m`, `1,500–2,200 m`.
3. **All-neighbour net exponential-kernel (`L = 900 m`):** Slope of `e_B` on `P_B = q_B · sum_A exp(−d_{AB}/900) n_{B→A}` (cancels symmetric flanking neighbours).
4. **Dynamic gap-closing response `γ_close` (`d_0 < 1,200 m`):** Let `dv_A = mean(speed_A in pa_4) − U_all · q_A`, `c_{A→B} = dv_A · (q_A · (−n_{B→A}))`, and `par_A = dv_A · (q_A · q_B)`. Fit `M0_dyn` adding `par_A` (to separate true gap-closing from parallel shared-course drift), then compute the slope of `e_{B,dyn}` on `α · c_{A→B}`.
5. **LODO precision-weighted MSE gain** of adding `[I(d_0 < 900) α, I(900 <= d_0 < 2200) α]` to `M0`.
6. **Pre-cue / time-reversal check** (`v_{B,past4}` vs `v_{B,next}` relative to `U_all · q_B`) and **rank-geometry split** (in-line `cos 2θ > 0` vs abreast `cos 2θ < 0` for `d_0 < 1,200 m` when `|U_all| > 0.15 m/s`).
7. **Sensitivity reruns on pooled evaluation:** strict `>= 15°` separation; excluding `CHB`; excluding `#1060` recordings; 2-minute non-overlapping horizon (`step_k = 4, fut_len = 4, min_fut = 2`); full range `h_B <= 3,500 m`.
8. **Real-track planted-force audit (`--inject`):** Inject physical steering `s_rep` into raw evaluation tracks with `15%` multiplicative per-whale range noise under both **reactive onset** (`−0.25, +0.25 m/s` on target `v_{B,next}` only) and **persistent all-window** (`−0.20, −0.30, −0.40 m/s` across every 30-s window, past and future!).

## 4. Decision rules (frozen before scoring)

1. **Support & validity floor:** Pooled evaluation must supply `>= 20` station-days and `>= 200` focal forecasts in `d_0 < 900 m`, `95%` bootstrap CI half-width `<= 0.15 m/s`, AND `--inject` must recover `<= −0.15 m/s` for reactive `−0.25 m/s` and `<= −0.07 m/s` for persistent `−0.30 m/s` under `15%` range noise. If any floor is missed → **`INCONCLUSIVE (underpowered)`**.
2. **`PASS (active spacing supported)`:** Support floor met, AND all five gates hold on pooled evaluation:
   - Two-sided `p_flip < 0.025`,
   - `95%` station-day bootstrap CI of `s_near` strictly excludes `0`,
   - Stranger-adjusted `|s_near − s_stranger| > 0.06 m/s` with the same sign as `s_near`,
   - Both seasons (`ADEON4` and `ADEON2`) agree in sign with pooled `s_near`,
   - Dropping the heaviest station-day preserves the sign and `95%` CI exclusion of `0`.
3. **`FAIL (active spacing not supported)`:** Support floor met, one or more `PASS` gates fail, AND the pooled `95%` CI of `s_near` lies entirely inside `[−0.15, +0.15] m/s` (excluding reactive spacing velocities `>= 0.20 m/s` and strong persistent repulsion `>= 0.40 m/s`).
4. **`INCONCLUSIVE`:** Support floor met, `PASS` gates fail, and the `95%` CI extends outside `[−0.15, +0.15] m/s`.

## 5. Pre-freeze development results and kinematic validation (already seen)

1. **Kinematic simulations (4 passive null worlds + planted forces, `15%` range noise, `0.25 m/s` speed noise, `h_B <= 2,800 m`):**
   - Naive course-only residual (`grp_only`) suffered a **ballistic crossing artifact** (`−0.034 m/s`, `18%` false positives on straight-line non-interacting tracks). Conditioning on `B`'s own past velocity (`M0`) eliminated this completely across all four passive null worlds: steady `−0.000`, drifting course `+0.007`, passive side-by-side rank `+0.005`, ballistic `−0.002 m/s`.
   - With `36` station-days, planted persistent repulsion `−0.25` and `−0.30 m/s` achieved `86%` and `90%` detection power.
2. **Self-test (`score.py --self-test`):** `null = +0.004 (p = 0.566)`, `rep(−0.35) = −0.098 (p = 0.0001, 24/24 neg days)`, `att(+0.35) = +0.110 (p = 0.0001, 24/24 pos days)`.
3. **`ADEON3` (`2018–2019` `BLE AMAR384`) development set (`35` multi-whale recs, `19` station-days, `258` focal 1-min forecasts, `176` at `d_0 < 900 m` on `14` days):**
   - `s_near = −0.0218 m/s` (`95%` CI `[−0.0963, +0.0848]`, `p_flip = 0.6559`, `eq_day = −0.0005`, `drop_max = +0.0093`).
   - Stranger control: `+0.0129 ± 0.0571` (`Δ = −0.0347`, `p = 0.5435`).
   - `s_wide (900–2200 m) = −0.1523 m/s` (`[−0.2769, −0.0128]`, `p = 0.0635`); contrast `s_wide − s_near = −0.1306 m/s`.
   - Dynamic A-closing (`d < 1,200 m`, beyond `par_A`): `+0.0568` (`[−0.2393, +0.2946]`, `p = 0.6520`).
   - Real-track injection (`15%` range noise): reactive `−0.25 → −0.1742 (69.7%)`, reactive `+0.25 → +0.1557 (62.3%)`, persistent `−0.20 → −0.0778 (38.9%)`, persistent `−0.30 → −0.1050 (35.0%)`, persistent `−0.40 → −0.1262 (31.6%)`.
4. **Blinded evaluation geometry audit (ZERO speeds read):**
   - `ADEON4` (`2019–2020`): `540` focal 1-min forecasts (`20` station-days, `85` recs), `264` at `d_0 < 900 m`, `207` at `900–2,200 m`.
   - `ADEON2` (`2017–2018`): `260` focal 1-min forecasts (`14` station-days, `48` recs), `115` at `d_0 < 900 m`, `114` at `900–2,200 m`.
   - Pooled: `800` focal 1-min forecasts (`34` station-days, `133` recs), `379` at `d_0 < 900 m` (`sum(α^2) = 217.9`), comfortably exceeding the `>= 20` days and `>= 200` close forecasts floor.

## 6. Verification commands

```sh
python3 -I experiments/rank-spacing/score.py --self-test
python3 -I experiments/rank-spacing/score.py --inject
```

After scoring once, an independent zero-shared-code verifier (`experiments/rank-spacing/check.py`) will re-implement the entire plan from scratch and verify a stratified sample of raw `ADEON4` 4-channel FLAC recordings directly from NOAA GCS.
