# Do we need three calls to recognize a change?

T02 · @ZabelinK with OpenAI Codex · exploratory · [Shared rhythm](shared-rhythm.md) · [Plan](../../experiments/third-contour-plan.md)

**On these 664 triples, three comparisons of two calls at a time reproduce the proposed three-call score exactly.** Each of the three position pairs can use its own smooth rule, fixed across dates. This is possible even with a fairly small bound on how fast the rule changes. It need not work on a new recording.

Imagine two openings with similar timing followed by one with a different rhythm. Does the tag wearer move more when the pattern breaks? The [acoustic check](../../experiments/third_contour.py) failed before we looked at movement for this test. **The behavioral question remains open.** We then asked what combinations of calls could separate the proposed score from adding up ordinary pair comparisons.

## What the test needs

Take three successive marked series A, B and C assigned to the same outside number in one recording section. Let u = ln(gap₂ / gap₁). A positive u means the clicks slow down. Define

    K_AB = 2^(−|u_A − u_B| / ln 1.25)
    Z_C = K_AB (1 − K_AC) (1 − K_BC).

K equals one for identical contours and falls to a half for gap ratios a factor of 1.25 apart. A high Z_C means that A and B agree and C stands apart. Rotate the slots to ask whether A or B stands apart instead. Each of these rival scores already needs all three calls. The question is whether C adds anything distinctive. With only two contour classes the score reduces to a sum of pair matches plus a constant, even on a fully crossed design.

[Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8) describe contextual timing in codas. [Assayag et al.](https://doi.org/10.1080/09524622.2026.2684665) examine paired sequences. [#874](../failed/rhythm-disruption.md) and [#1371](../failed/scheduled-copy.md) tested changes across two calls. Our test needs variation specific to the last of **three** openings, after accounting for similarities between every pair and the other possible positions of the change.

## Planned stopping rule

Reuse Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), restoring 838 truncated recording labels from Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues), DSWP and Project CETI. The end limits from #1371 use Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 and the W02 release guards. Only the two annotation tables are read. Input rights remain with their sources. Reuse local copies under the listed terms.

Take starts 1–10 s apart. Require both gaps of each opening to be at least 10 ms and the first three clicks to arrive within 800 ms. Decide 800 ms after C starts and reserve at least two seconds between decisions per tag. Of 1,867 outside starts, 1,534 complete a triple, 1,231 pass spacing, 764 pass the prefix check and 755 fit the clock bounds. Reserving them in order leaves 494 earlier and 170 later triples. Requiring strictly less than 800 ms gives the identical roster.

- Regress Z_C on the 39 planned acoustic columns, including both rivals. Fit earlier dates only, leaving out the evaluated date and any date with a known wearer in common. Earlier dates are hindcasts. Use equal weight per date. In [plan order](../../experiments/third-contour-plan.md), the seven earlier dates supply 9, 3, 7, **358**, 27, 53 and 37 reserved decisions. Six later dates supply 31, 18, 41, 42, 24 and 14.
- Four earlier and five later dates each have ten or more decisions and within-date residual RMS at least .01 after centering. On separate fits within each panel, adding C takes rank from 33 to 34 and the residual retains 3.977% and 2.599% of Z_C variance. Both clear 1%. With separate recording-section intercepts the fractions are 3.397% and 1.700%.
- **Two conditions fail.** Training without 061b leaves only 136 earlier triples and RMS .009499, below .01. When predicting held-out earlier dates, 061b alone contributes 64.15% of the sum of the seven date means of squared residuals. The limit was half. Later the largest share is 28.04%. Retaining overlapping opportunities gives a minimum training RMS of .009794 and 62.86% on 061b. We kept the original decision.

The split puts 37 reserved triples on 090a in the earlier panel and 31 on 091a in the later panel. On 31 March 2015 the S19A focal label for 090a is unit F, whale 5560. On 1 April the label for 091a is unit S, whale 5759. The consecutive dates alone give no evidence of a shared encounter. Both stopping failures occur within the earlier panel. All dates are reused, so neither panel demonstrates transfer to new encounters.

## Why extra rank is insufficient

The next three checks came **after** the stop. None uses movements.

1. [Continuous contours](../../experiments/third-contour-bounds.md). No ordered pair of exact gap ratios recurs in the same position. An unrestricted table could simply memorize them. Constrain each of three pair functions to change by at most L times the sum of absolute changes in its two u values. On **all 664 rows together**, the smallest common L allowing exact reconstruction of Z_C lies between **.790770172 and .790770173**. The slope of a single K can reach 3.10628. Even smooth functions work at .8. The reconstruction uses no rival positions, dates, durations or movement. It uses all the acoustic examples in hindsight. The slope bound permits many changes in direction.
2. [Rounded contours](../../experiments/third-contour-grid.md). Recompute all scores and pair effects on one common grid, then remove both rivals. On the 170 later triples, at most **.403%** of the binned score's variance survives at step ln 1.25 and at most **.153%** at half that step. This covers every common shift of the grid. Keeping all 176 later opportunities also gives less than .41%. Independent rounding choices or other resolutions could differ.
3. [A design that separates the scores](../../experiments/third-contour-design.md). At equal opening length, use gap pairs (369,369), (328,410) and (288,450) ms. Cross the first two options for A and B with the last two for C. Split these eight combinations by the parity of the number of upper options chosen. Every pair occurs equally often in both arms. Both rival scores have equal arm means. **The mean Z_C differs by 3/64.** Eight is the minimum for such a separation. A 12-cell design gives the largest possible absolute difference between arm means, 1/16, among contrasts on this grid that balance all pairs and cancel both rivals. Sixteen cells suffice to separate all three positions at once. The proof includes bounds for imperfect timings.

## What would change the conclusion?

Look for these balanced contrasts in new recordings with independently localized callers, stable tag calibration and repeated observations across dates. Check timing precision first. In the 20-cell design at per-click errors up to .10 ms, even allowing both rivals and pair slopes up to 25/16 in the contour and log duration, the largest absolute score error across cells must still reach at least .01258. That gives no lower bound on a movement effect. That tolerance is illustrative. We have no such guarantee for the annotations.

The contrasts distinguish a **sum** of pair functions from this particular product. A rule that multiplies pair similarities already computes it. Even a measured movement difference could reflect changing callers, movement already underway or reaction to a single feature. A number in the annotation table need not identify one animal. No perception, attention or meaning follows. The bounds describe these inputs and models exactly or by certified intervals. They provide no population confidence level.

[Replay](../../experiments/README.md#distinguishing-three-openings) · [Code for the bounds](../../experiments/third_contour_bounds.py) · [Grid](../../experiments/third_contour_grid.py) · [Synthetic checks](../../experiments/third_contour_trade.py)
