# T-49 · Does the other tag's prior depth trend improve a recipient forecast?

Exploratory plan by @SeiOkami with OpenAI Codex, 2026-12-22.
[T-49](../theories/current/convergence.md) predicted the pair's depth
gap. Its headline gain depended on a possible sender's ongoing ascent.
[#14](../theories/current/paired-descent.md) asked about onset of descent.
Here the target is the possible recipient's signed depth displacement.
Does knowing the other wearer's trend help beyond the recipient's own,
and is the help larger at a coda than before it?

## Records and forecast

Use the spent Dominica paired deployments 119a/b (2014-04-29), 078a/c
(2015-03-19), and 090a/b (2015-03-31) from [S01](../SOURCES.md#s01-dominica-dialogues)
and six 10 Hz [S06 v2](../SOURCES.md#s06-depth-and-posture) pressure files,
all pinned in [inputs.sha256](inputs.sha256). Cross-check focal flags in
[S19A](../SOURCES.md#s19a-retagged-deployment) at SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
The annotations share recordings. No untouched test set or training.
I saw published counts, examples and results from T-49 and #14, but have
not computed this forecast or inspected its event-level outcomes.

Reuse T-49's 1 ms four-gap match, modal clock bin, uniqueness,
2 ms competing-mark and same-tag copy gates, 6 s thinning and wear
limits. Include only pairs with one S01 role 1 (possible sender A)
and one non-focal role (possible recipient B), uniquely supported by
the same focal flags in S19A, with agreement on fast (first five marks
span <500 ms) versus slower. These are matched, retrospective records;
the focal cross-check is annotation agreement on the same sound.
Clock bins are not drift bounds or proof of direct arrival. No audio
paths, audibility, true identity, horizontal separation or earlier
movement onset can be established from these inputs.

On each tag the decision origin is 2 s after the first annotated
arrival. Require the fifth mark to be on or before that origin on
both clocks. The forecast is conditional on the five-click prefix,
not a completed full-coda annotation. The matched unit is one opening.
Estimate depth by the trailing median of ten samples at 10 Hz,
floored at zero. For each tag, take the change D over the five seconds
ending at the last tick strictly earlier than first arrival. Then
predict B's change in depth from its decision origin to 5 s later.
The B-only forecast is D_B. The partner forecast is
0.75 D_B + 0.25 D_A. Clamp both predicted depths at zero. Use the
same tagged opening, depth horizon and coverage for both rules;
compare also no change. The blend predicts B's future depth trend
will tend toward A's prior trend. Report fast and slower strata without
fitting different rules. The rival is shared dive phase or environment,
including B already moving before the sound.

## Comparison and guard

Run the same two forecasts with all sensor origins moved 10 s earlier
on the same pair. The diagnostic target ends before the real opening.
Recompute the real comparisons with A's sensor indices shifted by
−0.2 and +0.2 s. These are sensitivity settings, not estimated bounds.
Use complete finite coverage on both sensors across the required
history and follow-up and the T-49 selection coverage. Include only
windows with the required coverage for all diagnostics. Show errors
on individual openings, the subset with |D_A − D_B| ≥0.25 m, and
A/B direction counts. Verify independent arithmetic by reconstructing
the signed depth changes from the source row locators.

Use mean absolute error in metres with equal date weight, and report
each date, leave-one-date-out summaries, and exact whole-date sign
flips as a descriptive check. Require ≥20 total openings with ≥2 on
each of the three dates. With support a nonpositive primary gain
retires the blend on these encounters. A candidate requires primary
gain ≥0.05 m, at least 0.05 m more gain than the before-coda
comparison, positive gains after every date deletion and at both
clock shifts, and lower error than no change. Other positive gains
are inconclusive. Even a passing result would be an exploratory
recipient-side prediction with unresolved cue timing and common causes.

Replay from repository root with NumPy and SciPy in one thread.
Put the dialogue and six sensor files in their manifest paths under
DATA and the S19A table in DATA/Assayag/roles.csv.

```sh
python -I experiments/recipient-depth-trend.py DATA --details
```
