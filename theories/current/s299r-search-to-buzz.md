# T-2472 · Intra-train search-click acceleration forecasting imminent feeding buzzes beyond 3D body kinematics (S299R Norway): Inconclusive on pre-exposure baseline

**Verdict:** **Inconclusive (`INCONCLUSIVE`) under the frozen `p <= .01` criterion after cutting each tag strictly before its first active sonar exposure.** Across `2,934` strictly pre-exposure baseline regular search-click trains (`863` ending in `BUZZ`, `2,071` ending in `RC`) on `15` Norway tags (`12` distinct day-clusters — a deviation from `plan.md`'s 13 because `sw16_134a/b` share a day alongside `sw17_182a/b` and `sw17_186a/b`), adding search-train acoustics (`ln ICI_med`, `ln ICI_first - ln ICI_med`, `zpeak0`) to the 3D-kinematic baseline improved out-of-day LODO log loss by **`ΔLL = +0.03362` nats/train** (`0.54914 -> 0.51552`, `95% CI [+0.00929, +0.06354]`, **`p = .0259`** Monte Carlo / `.023` exact, **10/12 day-clusters positive**; `ΔAUROC = +0.0511`), which misses the frozen `p <= .01` threshold and therefore classifies as **Inconclusive**. Single-channel ablations show that raw median click pace adds essentially zero (`+0.00002`, `p = .990`), while **intra-train acceleration (`ln ICI_first − ln ICI_med`)** carries the timing gain (**`+0.01819` nats/train, `p = .0102`, 10/12 day-clusters positive, `ΔAUROC = +0.0434`**) and persists under committed post hoc prior-buzz history controls (`+0.01786`, `p = .0233`; `+0.02332` on `2,400` non-post-buzz trains). On **all `BP` rows** (including `1,857` trains occurring between/after `CAS`/`HPS`/`MPS` exposures, `4,791` trains / `1,330` buzzes), the full gain is `+0.02768` (`p = .0081`, 10/12).

- **PR:** [#2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Frozen plan:** [experiments/s299r-search-to-buzz/plan.md](../../experiments/s299r-search-to-buzz/plan.md) *(deviation: 12 day-clusters rather than 13, because `sw16_134a/b` share a day)*
- **Primary scorer:** [experiments/s299r-search-to-buzz/score.py](../../experiments/s299r-search-to-buzz/score.py)
- **Independent L-BFGS-B checker:** [experiments/s299r-search-to-buzz/check.py](../../experiments/s299r-search-to-buzz/check.py) (agrees to `7.133e-09 < 1e-6` across all 6 LODO models)
- **Stage / scope:** Exploratory Stage 3 caller-own biosonar forecast on reused `S299R` pre-exposure baseline data (no social call or listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Primary LODO results and ablations (strictly pre-exposure baseline: `2,934` trains, `863` buzzes, `12` day-clusters)

Each tag is cut strictly before its first active sonar exposure (`CAS`, `HPS`, or `MPS`), removing `1,857` post-exposure `BP` trains. Leave-One-Day-Cluster-Out (`12` day-clusters, L2 logistic ridge `lambda = 1.0`, unpenalized intercept, z-scored inside each training fold; 10,000-flip sign-flip `p` and bootstrap 95% CI, seed `20261224`):

| Model comparison | Equal-day `LL` (`base -> full`) | Equal-day `ΔLL` | 95% CI | `p` (sign-flip) | Pos / Neg days | Pooled `ΔLL` | `ΔAUROC` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary (pre-exposure): `M_kin` -> `M_full`** | `0.54914 -> 0.51552` | **+0.03362** | [+0.00929, +0.06354] | **.0259** | **10 / 2** | +0.03061 | +0.0511 |
| **Guard: Timing only (`pace + accel`, no `zpeak0`)** | `0.54914 -> 0.53164` | **+0.01750** | [+0.00758, +0.02713] | .0103 | **10 / 2** | +0.01633 | +0.0432 |
| **Ablation: `+ pace` (`ln ICI_med`) only** | `0.54914 -> 0.54912` | +0.00002 | [−0.00239, +0.00218] | .9901 | 7 / 5 | −0.00005 | +0.0087 |
| **Ablation: `+ accel` (`ln ICI_first - ln ICI_med`) only** | `0.54914 -> 0.53095` | **+0.01819** | [+0.00796, +0.02801] | **.0102** | **10 / 2** | +0.01699 | +0.0434 |
| **Ablation: `+ level` (`zpeak0`) only** | `0.54914 -> 0.53126` | +0.01788 | [−0.00978, +0.04826] | .2819 | 8 / 4 | +0.01973 | +0.0162 |
| **Guard: No `ln_dur` (`M_kin_nodur` -> `+ AC`)** | `0.54829 -> 0.51451` | +0.03378 | [+0.01106, +0.05919] | .0182 | 10 / 2 | +0.03162 | +0.0357 |
| **Guard: No `ln_dur` (`M_kin_nodur` -> `+ timing`)** | `0.54829 -> 0.53053` | +0.01776 | [+0.00787, +0.02740] | .0102 | 10 / 2 | +0.01665 | +0.0342 |
| *Sensitivity: all `BP` rows (`4,791` trains / `1,330` buzzes), full* | `0.52237 -> 0.49469` | +0.02768 | [+0.01061, +0.04822] | .0081 | 10 / 2 | +0.02993 | +0.0282 |
| *Sensitivity: all `BP` rows, `+ accel` only* | `0.52237 -> 0.50548` | +0.01689 | [+0.00644, +0.02735] | .0135 | 9 / 3 | +0.01728 | +0.0241 |

Full-sample standardized logistic slopes (`M_full`, pre-exposure): `fluken = −0.748`, `vspeed_mean = +0.509`, `zpeak0 = +0.505`, `ln_accel = +0.378`, `odba_rms = +0.234`, `pitch_mean = +0.192`, `ln_dur = −0.151`, `ln_ici_med = −0.111`, `depth_last = +0.093`.

## Post hoc adversarial attack: previous-buzz history control (committed in `score.py`)

Because feeding buzzes occur in bouts and post-buzz recovery can alter `ICI_first`, `score.py` computes `prev_is_buzz` and `ln_prev_gap` from consecutive rows of each tag sorted by `sfromtot` and re-evaluates LODO on the pre-exposure cohort:
- `M_kin + hist -> + AC_COLS`: **`ΔLL = +0.03217` (`p = .0317`, 9/12 day-clusters positive, `ΔAUROC = +0.0370`)**.
- `M_kin + hist -> + ln_accel`: **`ΔLL = +0.01786` (`p = .0233`, 8/12 positive, `ΔAUROC = +0.0294`)**.
- Strictly restricting to pre-exposure trains **not preceded by a buzz** (`prev_is_buzz == 0`, `n = 2,400`): `+ ln_accel` gave **`ΔLL = +0.02332` (`p = .0258`, 9/12 positive)**.

## Verification and next step

- `score.py --self-test` passed on synthetic noise (`ΔLL = −0.00041`) and signal (`ΔLL = +0.09360`).
- Independent `scipy.optimize.minimize` (L-BFGS-B) checker `check.py` verified the `S299R` SHA-256 digest, pre-exposure row/buzz counts (`2,934` / `863`), and all 6 LODO models to `max_abs_diff = 7.133e-09 < 1e-6`.
- **Next step:** Test whether `ln_accel` (`ln ICI_first - ln ICI_med`) transfers out-of-sample onto independent non-Norway deployments (`S744A` Azores 2017 `sw17_196a`, Dominica) and larger multi-whale pre-exposure archives.
