# Frozen 50-Task Expansion Plan (`overlap-suite` Tasks T01–T50)

Frozen before executing any of the 50 expansion tasks on real data. Extends the unified Stage 4 (Listener) investigation of overlapping/chorusing sperm whale codas (Iteration 1 `overlap-turn` and Iterations 02–11) into a systematic, **Holm-Bonferroni FWER-controlled** 50-task research battery across five scientific pillars.

- **Recordings:** Reused Dominica deployments (`S19A`, `S06` v2, `S01`; 7 development dates + 6 scorable later dates; `sw133b` blank `Focal`). Exploratory on reused encounters — not independent biological replication.
- **Multiple-testing control (mandatory across 50 tasks):** Because testing 50 hypotheses on shared recordings creates severe false-positive risk at nominal `p < 0.05`, every task is evaluated BOTH against its per-task frozen gates (support floor, meaningful gain `>= +1%` relative MSE or `>= +0.002` Brier, consistent sign in `>= 5/7` folds, positive delete-one-date jackknife minimum, 1,000-draw cyclic rotation `p_rot < 0.05`, pre-cue placebo `<` post-cue gain, positive held-out later-date transfer when later floor met) AND against **Holm-Bonferroni family-wise error control (`alpha_FWER = 0.05` across all scored hypothesis tasks, requiring smallest `p_rot <= 0.05 / M`)** plus **Benjamini-Hochberg FDR (`q <= 0.05`)**. Any task surviving FWER + placebo + transfer triggers an adversarial disproof check.

## Pillar A: Acoustic-Cue Specificity (Tasks T01–T10; target = 5 s 3D turn `ln(1 + deg)`)

All 10 tasks use the Iteration 1 causal anchor set (`t_pred = t_B1 + 1.0 s`, 5 s causal spacing, active-exchange coverage guard `[-15, -0.01] s`, 10-feature motion/activity baseline, date-equal-weighted ridge `lambda = 10.0`):

- **T01 (`b_enters_a`):** Wearer B starts while a prior non-wearer A coda is still clicking into `[t_B1, t_pred]` (`prior_a_clicking = 1` vs `0`, dropping `prior_a_clicking` from baseline).
- **T02 (`a_faster_overlap`):** Overlapping A has strictly shorter mean observed ICI than B by `>= 15%` (using clicks `<= t_pred` only) vs non-faster/non-overlap.
- **T03 (`a_slower_overlap`):** Overlapping A has strictly longer mean observed ICI than B by `>= 15%` (clicks `<= t_pred` only).
- **T04 (`a_more_clicks`):** Overlapping A emits strictly more observed clicks in `[t_B1, t_pred]` than B emits in `[t_B1, t_pred]`.
- **T05 (`a_fewer_clicks`):** Overlapping A emits `1–2` clicks in `[t_B1, t_pred]` (brief interruption) vs non-overlap/longer.
- **T06 (`a_113_prefix`):** Overlapping A's first 3–4 clicks observed by `t_pred` match the EC1 `1+1+3` opening pattern (`ICI1 >= 0.25 s`, `ICI2 >= 0.25 s`, `ICI3 <= 0.22 s`, or 2 long opening gaps `>= 0.25 s`).
- **T07 (`a_regular_prefix`):** Overlapping A's observed clicks (`>= 3`) have regular spacing (`max(ICI)/min(ICI) <= 1.35`).
- **T08 (`a_larger_ipi`):** Overlapping A has a larger body-size proxy than B (`IPI_A - IPI_B >= +0.15 ms`, Gordon 1991 `S91G`).
- **T09 (`a_smaller_ipi`):** Overlapping A has a smaller body-size proxy than B (`IPI_A - IPI_B <= -0.15 ms`).
- **T10 (`multi_voice_chorus`):** Two or more clean non-wearer codas enter during `[t_B1 + 0.01, t_B1 + 1.00]` s (chorus burst).

## Pillar B: Additional Kinematic & Gait Channels (Tasks T11–T20; cue = `overlap_entry`)

All 10 tasks test `overlap_entry` at `t_pred = t_B1 + 1.0 s` against a matched prior-kinematic + activity baseline:

- **T11 (`jerk_2s_peak`):** Peak 2 s triaxial jerk `ln(0.01 + max_{2s} fs * ||A[k] - A[k-1]||)` (startle response to overlap vs non-overlap).
- **T12 (`pitch_rms_5s`):** 5 s pitch oscillation RMS `ln(0.005 + std(pitch_{post 5s} - linear_trend))` (fluke-stroke amplitude).
- **T13 (`arc_10s`):** 10 s cumulative 3D angular path length `ln(1 + arc_10s_deg)` (10 s causal spacing).
- **T14 (`signed_pitch_5s`):** Signed 5 s pitch shift `mean_pitch(t_pred + 5) - mean_pitch(t_pred)` in degrees (nose-down vs nose-up).
- **T15 (`vspeed_decel_5s`):** 5 s vertical speed deceleration `|vspeed_post_5s| - |vspeed_pre_5s|` (m/s; braking vs accelerating vertically).
- **T16 (`acc_var_5s`):** 5 s triaxial acceleration variance `ln(1e-4 + var(Ax)+var(Ay)+var(Az))` (total dynamic agitation).
- **T17 (`roll_rate_5s`):** 5 s circular roll-rate RMS `ln(0.1 + rms_deg_per_s(d_roll/dt))` (lateral rocking speed).
- **T18 (`straightness_10s`):** 10 s heading straightness ratio `net_turn_10s / (arc_10s + 1.0)` (curvilinear vs straight course, 10 s spacing).
- **T19 (`odba_burst_ratio`):** 5 s locomotor burst ratio `ln(0.1 + max_1s_ODBA_post_5s / (pre_ODBA_5s + 0.01))`.
- **T20 (`depth_excursion_30s`):** 30 s signed depth excursion `depth(t_pred + 30) - depth(t_pred)` (m; 30 s causal spacing).

## Pillar C: Behavioral-Context Stratification & Depth-Interaction Audits (Tasks T21–T30)

Directly stress-tests every subgroup hint observed in Iterations 02 and 07 (with full rotation, pre-cue placebo, jackknife, and later-date transfer):

- **T21 (`shallow_dz_10s`):** Iteration 07 shallow subgroup (`depth(t_pred) <= 20 m`) signed 10 s depth shift (`Y_dz`) with full 1,000-draw rotation, pre-cue placebo, jackknife, and held-out later shallow transfer!
- **T22 (`deep_dz_10s`):** Iteration 07 deep subgroup (`depth(t_pred) > 20 m`) signed 10 s depth shift (`Y_dz`) with full 1,000-draw rotation, pre-cue placebo, jackknife, and held-out later deep transfer!
- **T23 (`depth_x_overlap_interaction`):** Full-sample 10 s depth shift adding `overlap_entry * depth_z` interaction term (testing whether shallow-deeper / deep-shallower regression-to-depth-mean holds out-of-sample and beats rotation & pre-cue placebo!).
- **T24 (`surface_turn_5s`):** Surface social interval (`depth(t_pred) <= 10 m`) 5 s 3D turn.
- **T25 (`descending_turn_5s`):** Descending wearers (`vspeed_pre_5s > 0.25 m/s`) 5 s 3D turn.
- **T26 (`ascending_turn_5s`):** Ascending wearers (`vspeed_pre_5s < -0.25 m/s`) 5 s 3D turn.
- **T27 (`gliding_turn_5s`):** Low-propulsion / gliding wearers (`pre_ODBA_5s <= 0.08 g`) 5 s 3D turn.
- **T28 (`stroking_turn_5s`):** Active-stroking wearers (`pre_ODBA_5s > 0.08 g`) 5 s 3D turn.
- **T29 (`banked_turn_5s`):** Already-banked wearers (`|mean_roll(t_pred)| >= 30 deg`) vs upright (`< 30 deg`) 5 s 3D turn.
- **T30 (`turn_15s_adversarial`):** Adversarial audit of Iteration 02's 15 s negative-slope hint (`beta = -0.464`): test IPI-verified distinct callers (`|dIPI| >= 0.15 ms`), strict clean entry (`prior_a_clicking=0`), leave-one-tag-out on later dates (without tiny-N `sw115b`), and `DEV_ALT` rotation.

## Pillar D: Causal Vocal Follow-Ups & Reverse-Causality Controls (Tasks T31–T40)

All vocal follow-up tasks require documented bout coverage (another annotated coda on the same `REC` within 30 s after the horizon) so unannotated intervals are never treated as silence:

- **T31 (`next_b_latency`):** Time `ln(0.1 + t_B_next - t_pred)` to wearer B's next coda (given one occurs within 15 s; conditional latency).
- **T32 (`next_b_within_5s`):** Binary logistic forecast of whether wearer B starts another coda in `(t_pred, t_pred + 5.0]` s (restricted to active follow-up coverage within 30 s).
- **T33 (`next_b_click_shift`):** Change in click count `nClicks(B_next) - nClicks(B_anchor)` (given `B_next` within 15 s).
- **T34 (`next_b_tempo_shift`):** Change in mean ICI `ln(mean_ICI(B_next) / mean_ICI(B_anchor))` (given `B_next` within 15 s).
- **T35 (`next_b_gap1_shift`):** Change in opening gap `ln(ICI1(B_next) / ICI1(B_anchor))` (given `B_next` within 15 s).
- **T36 (`next_voice_is_other`):** Binary logistic forecast of whether the very next annotated coda starting after `t_pred` (within 15 s, same `REC`) is non-wearer (`Focal == 0`) vs wearer (`Focal == 1`).
- **T37 (`next_b_type_switch`):** Binary logistic forecast of whether `B_next` changes `guy_coda_type` relative to `B_anchor` (given `B_next` within 15 s and both non-empty).
- **T38 (`rev_opening_tempo`):** Reverse causality: does B's own opening tempo (`ln(mean_ICI_obs)` observed strictly in `[t_B1, t_B1 + 0.5 s]`) predict whether A enters in `(t_B1 + 0.5, t_B1 + 1.0]` s (logistic Brier)?
- **T39 (`rev_depth_vspeed`):** Reverse causality: do B's pre-`t_B1` depth & vertical speed predict `overlap_entry` beyond calling rates (logistic Brier)?
- **T40 (`rev_roll_odba`):** Reverse causality: do B's pre-`t_B1` circular roll change & `ODBA_pre_5s` predict `overlap_entry` beyond calling rates & depth (logistic Brier)?

## Pillar E: Synchronized Two-Tag Kinematics, Power Bounds & FWER Meta-Audit (Tasks T41–T50)

- **T41 (`pair_align_2s`):** Synchronized two-tag 2 s fast 3D body-axis alignment change (`align(t_pred+2) - align(t_pred)`).
- **T42 (`pair_align_15s`):** Synchronized two-tag 15 s sustained 3D body-axis alignment change (`align(t_pred+15) - align(t_pred)`, 15 s spacing).
- **T43 (`pair_yaw_conv_5s`):** Synchronized two-tag 5 s horizontal heading convergence (`|yaw_A - yaw_B|` change, causal `|pitch| <= 60°` on both tags).
- **T44 (`pair_pitch_conv_5s`):** Synchronized two-tag 5 s vertical pitch convergence (`|pitch_A - pitch_B|` change).
- **T45 (`pair_odba_sync_5s`):** Synchronized two-tag 5 s swimming-effort synchronization (`|ODBA_A - ODBA_B|` change).
- **T46 (`pair_vspeed_sync_10s`):** Synchronized two-tag 10 s vertical-speed synchronization (`|vspeed_A - vspeed_B|` change).
- **T47 (`mde_turn_5s`):** Empirical Minimum Detectable Effect (MDE) power curve via synthetic effect injection onto the real 427 Dominica anchors (exact 80% power threshold in degrees for 5 s 3D turn to clear Gates 1–4!).
- **T48 (`mde_odba_5s`):** Empirical MDE power curve via synthetic effect injection onto the real 427 anchors (exact 80% power threshold in g for 5 s ODBA!).
- **T49 (`mde_dz_10s`):** Empirical MDE power curve via synthetic effect injection onto the real 293 anchors (exact 80% power threshold in meters for 10 s depth shift!).
- **T50 (`fwer_meta_audit`):** Complete **Holm-Bonferroni FWER (`alpha = 0.05`)** and **Benjamini-Hochberg FDR (`q = 0.05`)** synthesis across ALL 61 tests (Iteration 1 + Iterations 02–11 + Tasks T01–T49), flagging any nominal or FWER survivor and verifying whether any single effect survives rotation + placebo + later-date transfer + alternate-tag consistency.
