# T01 · Can an opening predict the vertical gap 20 seconds later?

2026-12-21 · @sliday with Codex · exploratory

We expect a smaller forecast error if we use the spacing of the call to update the recipient's depth.
Shared movement or a change by the caller alone could explain a smaller gap.
We know the [137 paired openings](../theories/failed/paired-motion.md), their signed depth changes
and the [surface problem](../theories/failed/speed-correction.md). We have not scored this comparison.

[#49](https://github.com/DenisSergeevitch/whales2human/pull/49) tested a five-second reduction in the gap after a fast opening.
One ascent by the possible caller dominated the gain.
[#112](https://github.com/DenisSergeevitch/whales2human/pull/112) moved a forecast toward the caller's depth.
[#798](https://github.com/DenisSergeevitch/whales2human/pull/798) used even gaps and the caller's earlier depth.
Here we forecast both endpoints and score their absolute difference.

## At click five on B

Reuse the [selection and clocks](paired-motion-plan.md#one-observation-per-shared-opening) without new acoustic exclusions.
The [S01](../SOURCES.md#s01-dominica-dialogues) and [S22](../SOURCES.md#s22-retagged-dominica-codas)
annotations credit A. B is a possible recipient. Count each shared opening once.
Use [S06](../SOURCES.md#s06-depth-and-posture) on both tags.
Transfer B's decision time to A with the fixed offset. Do not wait for A's local fifth click.
Use the trailing median at the last sample strictly before that time and the sample 200 steps later on each tag.
Report missing coverage. Keep measured depths unchanged.

1. Compare no movement with projecting each wearer's last two seconds of vertical speed forward 20 seconds.
   Limit all predicted final depths to at least zero, including these references.
2. Fit separate corrections to the two limited speed forecasts. Predict measured final depth minus projected depth.
   Use the [paired model](paired_motion.py) inputs, including both motion histories, activity and log opening duration.
   Add A's depth and pitch changes since onset through the aligned decision and both unbounded speed projections of **change**.
   Use the same ridge fit, with training standardization, free intercept and penalty five. Hold out each date.
   Limit the corrected depths at zero again.
3. Keep A's forecast fixed. Refit B's correction with h, the first two gaps' share of the first four on B.
   Also test updating only A with h. Compare individual depth errors as well as errors in the absolute gap.
   Either animal can change the gap. A gain in gap accuracy alone cannot identify which one moved.

## Decision

Average squared errors within dates and give dates equal weight. The primary saving equals the gap error
from step two minus the gap error after updating only B. Require 80 openings on four dates with five per date.
With that support retire the update for nonpositive saving. For a candidate require at least 5% lower error,
a win over both simple rules and the A-only update, and lower error on B itself.

Require positive savings after each date omission and on full matches and first openings per run.
Refit each time with the [original definitions](paired-motion-plan.md#tests-and-limits).
Omitting 1 April also checks sensitivity to the [clock dispute](https://github.com/DenisSergeevitch/whales2human/pull/488).
Use the original 999 rotations of h within date and caller direction. Require a corrected upper fraction ≤.05.
Otherwise call the comparison inconclusive. Report date scores and the largest benefit and cost with source rows.

For interpretation, hold one endpoint at its limited speed projection while replacing the other with its observation.
Average each wearer's reduction in the gap over both replacement orders. This splits excess closure even across depth crossings.
These reused observations cannot establish horizontal approach, hearing or intent.

Run `python3 -I experiments/vertical_gap.py "$D" --details` with the [paired inputs](README.md#paired-motion).
