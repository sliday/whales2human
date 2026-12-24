# T-2674 · Post-Buzz Recovery in Regular Search-Click Pace (`S299R` Norway Pre-Exposure Baseline)

- **Verdict:** **`NOT_SUPPORTED`** (strictly pre-exposure baseline cutting each tag before its first `CAS`/`HPS`/`MPS` sonar row: `2,808` trains across `12` day-clusters, `522` post-`BUZZ`; adding `prevLabel == 'BUZZ'` worsened held-out LODCO MSE on `ln(ICI_first)` by `−1.281%` equal-cluster / `−0.899%` pooled, `4/12` positive clusters, `p_cluster = 0.1445`, `p_shift = 0.9880`, 95% CI `[−2.757%, +0.017%]`; all-`BP` sensitivity: `4,571` trains, `−0.489%`, `p_shift = 0.9860`)
- **Stage:** Stage 3 (within-whale acoustic state dynamics across consecutive foraging events; zero listener claim)
- **Post-scoring correction:** The initial scorer filtered `ExposureType == 'BP'` globally, which retained `1,763` post-exposure `BP` rows that return between/after `CAS`/`HPS`/`MPS` sonar exposures. Both `score.py` and `check.py` were corrected after review to cut each tag strictly before its first sonar row (`2,808` strictly pre-exposure trains), with the original `4,571`-train score retained as an explicit `"all BP rows"` sensitivity.
- **Frozen plan:** [experiments/s299r-post-buzz-recovery/plan.md](../../experiments/s299r-post-buzz-recovery/plan.md) (committed at `d3b0c0ae0` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s299r-post-buzz-recovery/score.py) (`--self-test` PASS: noise cue `−0.341%`, planted cue `+15.402%`, `p_shift = 0.0099`) · [check.py](../../experiments/s299r-post-buzz-recovery/check.py) (pure-Python stdlib Gaussian elimination, 7/7 LODCO evaluations verified, max abs diff `1.312e-13 < 1e-9`)

## 1. Motivation & Method

Complementing [T-2472](../current/s299r-search-to-buzz.md) (which tested whether a regular search train's acoustics forecast an *imminent* feeding buzz `nextLabel == 'BUZZ'`), we tested the reverse causal direction on strictly pre-exposure baseline rows (`ExposureType == 'BP'` prior to each tag's first `CAS`/`HPS`/`MPS` row) of `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`): does having just completed a feeding buzz (`prevLabel == 'BUZZ'` vs `prevLabel == 'RC'`) systematically reset the **next** regular search train's initial click pace (`ln ICI_first`), median pace (`ln ICI_med`), or intra-train acceleration (`ln ICI_first - ln ICI_med`) beyond concurrent 3D body kinematics and pause duration (`M0 = [depth_first, pitch_first, vspeed_mean, odba_rms, fluken, ln(duration), ln(prev_gap + 1)]`)?

Across `12` day-clusters (`2,808` eligible strictly pre-exposure trains with `0 <= prev_gap <= 300 s`: `522` post-`BUZZ`, `2,286` post-`RC`), we evaluated Leave-One-Day-Cluster-Out (LODCO) L2-regularized ridge regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring with `ddof = 1`), exact day-cluster sign-flip `p_cluster` (`2^12 = 4,096` flips), `2,000`-resample cluster bootstrap 95% CI, and a `500`-shift circular-shift null (`p_shift`).

## 2. Results (LODCO Ridge, `lambda = 1.0`)

| Target / Analysis | Trains | Clusters | `M0` MSE | `M1` MSE | Equal-Cluster `rel_gain` | Pooled `rel_gain` | Positive Clusters | Mean `beta_raw` (`ln ICI`) | `p_cluster` | `p_shift` | 95% Cluster CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1: ln(ICI_first)` (strictly pre-exposure)** | 2,808 | 12 | 0.168546 | 0.169789 | **−1.281%** | −0.899% | 4/12 | +0.0658 | 0.1445 | 0.9880 | `[−2.757%, +0.017%]` |
| Secondary `S1: ln(ICI_med)` | 2,808 | 12 | 0.096298 | 0.096342 | −0.072% | −0.126% | 7/12 | +0.0300 | 0.8799 | 0.5629 | `[−0.726%, +0.568%]` |
| Secondary `S2: ln_accel` | 2,808 | 12 | 0.130078 | 0.131047 | −0.875% | −0.925% | 2/12 | +0.0358 | 0.0269 | 0.9701 | `[−1.393%, −0.331%]` |
| Placebo: `nextLabel == 'BUZZ'` on `P1` | 2,745 | 12 | 0.169248 | 0.167823 | −0.996% | +0.592% | 5/12 | +0.1163 | 0.6792 | 0.5250 | `[−4.475%, +2.643%]` |
| Guard: `prev_gap <= 60 s` on `P1` | 2,755 | 12 | 0.164736 | 0.165677 | −1.486% | −0.731% | 4/12 | +0.0853 | 0.3892 | 0.9900 | `[−3.446%, +0.218%]` |
| Guard: `depth_first >= 200 m` on `P1` | 1,859 | 11 | 0.229670 | 0.229543 | −2.015% | −0.582% | 5/11 | +0.1393 | 0.9658 | 0.9980 | `[−6.085%, +1.480%]` |
| Sensitivity: **all `BP` rows** (incl. post-sonar `BP`) | 4,571 | 12 | 0.160062 | 0.160998 | −0.489% | −0.807% | 4/12 | +0.0256 | 0.0430 | 0.9860 | `[−0.862%, −0.142%]` |

## 3. Interpretation

On strictly pre-exposure `S299R` baseline trains (as well as across all `BP` rows), adding the preceding buzz label (`prevLabel == 'BUZZ'`) did **not** improve out-of-day forecasts of the next regular search train's initial click pace, median pace, or intra-train acceleration beyond concurrent 3D kinematics, train duration, and pause length (`−1.281%` equal-cluster MSE change on `P1`, `p_cluster = 0.1445`, `p_shift = 0.9880`).
