# Does a longer click-rate ramp predict a vertical direction change?

2026-12-24 · @SeiOkami with OpenAI Codex · exploratory plan

At the annotated final click of a feeding buzz, does a larger fraction
spent ramping up click rate improve a forecast of the tagged caller's
subsequent vertical direction label? We expect a positive slope: slower
buildup at the same overall cadence could accompany pursuit adjustment.
The rival uses prior motion, dive order, overall cadence and the preceding
ramp. Retrospective segmentation selects buzzes. Labels give a before/after
sign contrast and cannot locate the turn. The source assigns the wearer.
There is no identified recipient.

## Inputs and clocks

Verify SHA-256 for [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes),
Zaffina et al. (2026), [v1.0.0, revision 8ae26d8](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e).

| File under data/ | SHA-256 |
|---|---|
| dswp/buzz_events.csv | `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a` |
| dswp/buzz_clicks.csv | `1b5244e499b29724b8c09d80d9061bd679816ea4fe9249227715401bb5c26b75` |
| ceti2024/buzz_features.csv | `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27` |

Credit DSWP (2014–18), Project CETI (2024), the field and annotation teams
and Zaffina et al. Derived tables are CC BY 4.0. Keep source rows private.

The [DSWP pipeline](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/docs/dswp_pipeline.md)
describes signed pre/post slope summaries. Its 20/30/40 m straightness
windows use the first/last click anchors. Those distances describe
straightness rather than the signed slope window lengths. The
[CETI export](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/validation/ceti2024.py#L108-L135)
maps ramp, pre-velocity and signs from `duration_start`, `pre_buzz_vvel`,
`vsign_before` and `vsign_after`. This mapping leaves the ramp definition,
sign conventions and signed-slope window lengths and anchors unverified
across releases. The horizon is each release's own after-label window.
Fit and score separate DSWP and CETI estimands. No cross-fit or pooling.

One case per current buzz with exact predecessor k−1, using positive
integer order k within (`deployment_id` or CETI `unit_id`, `dive_id`).
Reject duplicate keys, absent group IDs and gaps. Require matching DSWP
individual IDs in each pair. Both rows require
finite positive duration, click count, median and peak rate, ramp duration
in [0, duration], finite signed pre-buzz velocity
(`pre_buzz_vertical_velocity_m_s` or `pre_buzz_vertical_speed_mps`) and a
before direction of ±1. Require a current after direction of ±1. The target
is 1 if current before and after differ, 0 otherwise. Previous after labels
never enter the model. Structural checks found 3,413 DSWP and 212 CETI
pairs before outcome screening. Both collections are spent. No crosswalk,
independent tag dates or guarantee against recurring animals.

## Fit, timing control and decision

Baseline uses ln(1+k), prior ramp fraction (ramp duration / duration), and
at both k−1 and k: before direction, signed and absolute pre-buzz velocity
and natural logs of duration, count, median and peak rate. Add current ramp
fraction. Hold out one DSWP individual or one CETI tag at a time within
its collection. Fit linear ridge minimizing weighted mean square plus
0.01 times squared standardized slopes, free intercept. Training groups
get equal weight and rows share their group's weight equally. Use
weighted training means and population SDs, replacing zero SD by one.
Clip predictions to [0,1]. Compare training prevalence and always-persist.

Measure baseline minus added-cue group-mean Brier loss, weighting groups
equally. Report pooled and per-group scores, case errors, every group
omission on fixed predictions and largest weighted help/harm (tie by
source row). Use 10,000 paired bootstrap resamples of lexically sorted
groups, NumPy PCG64 seed 5326, linear 2.5/97.5 percentiles. Rotate current
ramp fractions forward among eligible rows in order within each lexically
sorted dive key, offsets uniform on 0..n−1, 1,999 draws, fresh PCG64 seed
5327, leaving fits and other predictors fixed. Report movable cases and
add-one upper tail, ties within 1e−12 count against the cue. This also
breaks cue–covariate associations.

Refit with current mean within-buzz vertical speed in both models on
complete finite rows, using DSWP `avg_vertical_speed_m_s` and CETI
`vertical_speed_mps` in separate fits. Audit DSWP click counts, strictly
increasing times and consecutive indices starting at one, and plateau
start minus buzz start against ramp duration within 1 µs. The audit does
not alter eligibility. CETI has no per-click marks.

Each collection needs ≥150 cases, ≥8 groups and both outcomes. A
promising result needs ≥1% relative Brier gain, positive lower bootstrap
bound and positive gain after each group omission, lower loss than both simple rivals,
positive gain under the stronger motion control, positive ramp slope in
a majority of fits and rotation tail ≤.05. Nonpositive gain or failure of
the slope direction fails the prediction with adequate support. Small,
fragile or unsupported gains are inconclusive.

[T-600](../../theories/failed/tempo-step.md) used ramp in its baseline
while testing across-buzz median-rate change. [T-601](../../theories/failed/early-bend.md)
tested order of the first ten gaps. [T-682](../../theories/failed/layer-gap.md)
tested the depth step to another buzz and [T-590](../../theories/current/tempo-pause.md)
the post-buzz pause. The source studied pursuit tactics. Our observation
is whether current ramp placement distinguishes cases at the same
measured pace, prior ramp and motion.

Use single-threaded NumPy.
`python -I -X utf8 experiments/ramp-direction/score.py --data DATA`
and independent `python -I -X utf8 experiments/ramp-direction/check.py --data DATA`.
DATA is the release data directory. Publish code and small permitted aggregates.
