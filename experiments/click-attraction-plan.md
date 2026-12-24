# Plan · Does click attraction transfer to May 2018?

T-1792 · Owner @siriusfreak · exploratory transfer on previously examined recordings
Parent: [T-451](../theories/current/click-avoidance.md) · [T-22](../theories/failed/click-separation.md)

## Strange hypothesis and lead

When another whale's next click is projected to land close to the tag wearer's next click, the wearer might **move toward it**, synchronising clicks rather than avoiding acoustic jamming. T-451 preregistered avoidance and found the opposite sign in every training fold. Its post hoc attraction tail was p = .032, with a raw coefficient near −5 ms per unit of the avoidance-coded cue. That is a lead, not a finding.

This plan freezes attraction **before fitting or scoring any May case with the T-451 model**. May 2018 supplied 12 scores to T-22's simpler fixed 5 ms rule: toward was 1.67 ms better than keep before local-pace calibration, but the calibration removed that advantage. Those outcomes are already known. This is therefore not blind biological replication; it is a new-model transfer on two recording dates not used to formulate the attraction lead. No progress-bar check moves.

## Competing explanations

1. **Attraction / phase capture:** the signed side of the projected other click improves a forecast of the wearer's next click in the negative (`x`) direction, beyond own rhythm and unsigned proximity.
2. **Own rhythm:** last gap, last change of gap and click position explain the outcome; the signed other-click projection adds nothing.
3. **Shared detections or annotation blending:** the same click is credited to both roles, or close clicks are placed together by annotation. Any apparent attraction then comes from measurement, not behaviour.
4. **General overlap slowdown:** an unsigned effect near collision. It is present in the baseline and cannot count as attraction.

## Prediction and units

Reproduce T-451 exactly unless a difference is stated here.

- Recipient: a `Focal = 1` coda on its own tag; caller: a `Focal = 0` coda on that tag. Role labels do not identify individuals.
- Decision: wearer click `k`, with clicks before and after it. Features use marks at or before `t0`, except target existence and the retrospective duplicate/echo quality flags inherited from T-451.
- Forecast: repeat the wearer's last gap. Outcome: actual minus forecast, clipped to ±40 ms.
- Other projection: repeat the latest observed gap of a qualifying non-wearer row. Choose the projection nearest the wearer forecast. `W = 25 ms`; `x = −sign(Δ) × max(0, 1−|Δ|/W)`.
- **Attraction predicts a negative coefficient on `x`:** `x > 0` should have negative residual and `x < 0` positive residual.

## Frozen training and quality screen

Train only on S19A using T-451's exact loader, eligibility, duplicate/echo screens, seven columns and ridge λ = 1. Use all training dates once; no May fitting and no May threshold selection.

Before fitting, remove the measurement cases identified by T-451 review, now applied as a fixed quality rule to both datasets:

- a near case whose selected cue shares at least two observed clicks within 1 ms with the wearer row at or before `t0`;
- any case whose wearer row or selected cue row has a stored gap ≤ 1 ms.

Fit M0 = own rhythm + other + unsigned near, and M1 = M0 + signed `x`. Standardise on training only and convert to raw coefficients. **The frozen transfer uses these two fitted models unchanged.** Attraction is not eligible for support if the fitted S19A `x` coefficient is nonnegative.

## May 2018 evaluation

Use the 27 pinned S04 first worksheets. Exclude sheets with no roles and the previously disputed `sw140b_Coda_27` and `sw143a_Coda_8`. Score focal rows on sw140b (20 May) and sw143a (23 May). Use sw140a and all other same-day sheets only for duplicate screening. Each worksheet is a separate recording stream; times are integer nanoseconds reconstructed from its stored click arrivals. No cross-clip history.

Apply the same 10 s history, projection, echo and quality screens. Cross-view duplicates require equal click count and every gap within 2 ms on different recorder views; both sides are excluded. A missing annotation never establishes silence.

Score every retained opportunity with frozen M0 and M1. Average squared errors within each May date, then equally across the two dates. Print all near cases with recording, worksheet row, click index, side, projected separation, outcome and both predictions.

## Gates, all required for `attraction supported`

- **Coverage:** at least 30 near opportunities total, at least 10 on each date, from at least five wearer codas on each date. Otherwise the transfer is **inconclusive**, regardless of sign.
- **G1 sign:** mean residual contrast `mean(y | x<0) − mean(y | x>0) > 0` overall and separately on both dates.
- **G2 fixed forecast:** M1 has lower squared error than M0 overall and on each date. No refitting, coefficient rescaling or intercept correction on May.
- **G3 alignment null:** using fixed M0 residuals, compute `S = Σ residual × x`. The attraction tail is `P(S* ≤ S)`, with 10,000 independent signs shared by all opportunities of one wearer coda, seed 20261223. Require p ≤ .05.
- **G4 local pace:** repeat G2 after adding May's available pre-decision local change estimate to both forecasts equally, using T-22's rule (median change at the same click position in earlier same-role examples with a preceding gap within 20%, at least three examples, no future examples). M1 must still win overall. This changes only the common own-rhythm forecast and cannot alter the sign of the attraction adjustment.

With coverage, a nonpositive overall sign contrast or M1 gain is a **failed transfer**. Without all support gates but no failed-transfer condition, the verdict is **inconclusive**. Two dates cannot establish a population-level behaviour even if every gate passes.

## Sensitivity, not gates

Report W = 15 and 40 ms, steady-rhythm cases, and removal of outcomes within 5 ms of an annotated other click. Also report the uncleaned sample beside the fixed quality screen. These do not rescue a failed primary.

## Reproduction and independent check

A small standard-library/xlrd scorer will import the unchanged T-451 implementation for its training calculations, use a separate May loader and print row manifests and input SHA-256. A second implementation will reconstruct the frozen May predictions and sign-null directly from the plan. Agreement checks arithmetic on the same annotations, not biological replication.

Strongest limitation: two heavily studied May dates, local focal labels, unknown direct sound paths and possible unannotated clicks. Even a positive transfer would be a reproducible timing pattern, not proof that a whale heard or intentionally synchronised with another.
