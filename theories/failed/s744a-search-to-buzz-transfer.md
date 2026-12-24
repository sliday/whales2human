# T-2473 · Intra-train search-click acceleration failed cross-ocean transfer from Norway (S299R) to Azores 2017 (S744A)

**Verdict:** **Transfer failed (`TRANSFER_FAILED`).** The frozen intra-train search-click acceleration cue (`ln_accel = ln(ICI_first) − ln(ICI_med)`) that improved out-of-day buzz forecasting across 15 Norway tags in [T-2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) (`ΔLL = +0.01689`, `p = .0135`, standardized slope `+0.392`) **failed to transfer to Azores 2017 (`S744A`, `sw17_196a`, 23 dives, 523 trains, 80 buzzes) and reversed sign**:
- **Primary 1 (`M_kin -> M_kin + ln_accel`, Leave-One-Dive-Out):** `ΔLL = +0.00161` (`95% CI [−0.00171, +0.00475]`, `p = .342`), `ΔAUROC = −0.0033` (`0.8855 -> 0.8822`), and **wrong slope sign (`mean beta = −0.214` vs `+0.392` in Norway)**.
- **Primary 2 (with seafloor distance + prey echoes, `22` dives, `484` trains):** `ΔLL = +0.00131` (`p = .504`), `ΔAUROC = −0.0039` (`0.9135 -> 0.9095`), **`mean beta = −0.245`**.
- **Secondary (model-free within-dive `BUZZ − RC` difference in `ln_accel`):** `−0.0490` (`95% CI [−0.1154, +0.0181]`, `p = .177`, 9 pos / 14 neg dives — opposite sign from Norway).
- **Reference (`+ ln ICI_med` pace):** `ΔLL = −0.00036` (`p = .939`, null as in Norway).

- **PR:** [#2473](https://github.com/DenisSergeevitch/whales2human/pull/2473) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Parent track:** [T-2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) (`S299R` Norway search-to-buzz forecast)
- **Frozen plan:** [experiments/s744a-search-to-buzz-transfer/plan.md](../../experiments/s744a-search-to-buzz-transfer/plan.md)
- **Primary scorer:** [experiments/s744a-search-to-buzz-transfer/score.py](../../experiments/s744a-search-to-buzz-transfer/score.py)
- **Independent L-BFGS-B checker:** [experiments/s744a-search-to-buzz-transfer/check.py](../../experiments/s744a-search-to-buzz-transfer/check.py) (agrees to `1.096e-08 < 1e-6` across all 4 checks)
- **Stage / scope:** Cross-ocean Stage 3 biosonar transfer test (one Azores whale, 23 dives; no social call or listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Primary and guard results (frozen)

Leave-One-Dive-Out CV across `sw17_196a` dives with both `BUZZ` and `RC` trains (L2 logistic ridge `lambda = 1.0`, unpenalized intercept, z-scored inside each training fold; 10,000-flip dive sign-flip `p` and bootstrap 95% CI, seed `20261224`):

| Test | Dives (Trains, Buzzes) | `LL` (`base -> full`) | Equal-dive `ΔLL` | 95% CI | `p` (sign-flip) | `ΔAUROC` | Mean `beta` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary 1: `M_kin -> + ln_accel`** | 23 (523, 80) | `0.35954 -> 0.35793` | +0.00161 | [−0.00171, +0.00475] | .3417 | −0.0033 | **−0.214** |
| **Primary 2: `M_kin_env -> + ln_accel`** | 22 (484, 78) | `0.32087 -> 0.31957` | +0.00131 | [−0.00251, +0.00502] | .5044 | −0.0039 | **−0.245** |
| **Reference: `M_kin -> + ln_ici_med`** | 23 (523, 80) | `0.35954 -> 0.35989` | −0.00036 | [−0.00726, +0.00808] | .9387 | −0.0012 | −0.212 |

Model-free within-dive `mean(ln_accel | BUZZ) − mean(ln_accel | RC)` (23 dives): **`−0.0490`** (`95% CI [−0.1154, +0.0181]`, `p = .1770`, 9 pos / 14 neg).

## Verification and what to preserve

- `score.py --self-test` passed on synthetic signal (`ΔLL = +0.0912`) and noise (`−0.0009`).
- Independent `scipy.optimize.minimize` (L-BFGS-B) checker `check.py` verified the `S744A` SHA-256 digest, train/buzz/dive counts (`559` / `80` / `23`), and all 4 checks to `max_abs_diff = 1.096e-08 < 1e-6`.
- **What to preserve:** On `sw17_196a` (Azores 2017), kinematics + seafloor distance + prey-echo fraction already predict imminent buzzes with **AUROC `0.9135`**, and intra-train click acceleration (`ln_accel`) adds zero skill with the opposite sign from Norway `S299R`. Note that `S744A` is a single whale (23 dives); multi-whale non-Norway deployments with standardized regular-train segmentation are needed to distinguish an archive-segmentation difference (`S299R` manual train boundaries vs. `2.50 s` gap split) from a population/foraging-mode difference.
