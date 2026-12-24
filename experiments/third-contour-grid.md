# How often does the same pair of opening contours recur?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/current/third-contour.md) · [Plan](third-contour-plan.md) · after the acoustic support check

A separate post hoc check asks what would survive if each of the three position pairs AB, AC and BC could have its own arbitrary function of the two relative timings. Omit tempo. No movement or future marks enter. Keep the two rival odd positions A and B. Use the same weight for each date and for each row within a date.

With the exact ratios of gap two to gap one, **no pair recurs in the same position** across the 664 reserved triples. The [continuous check](third-contour-bounds.md) verifies this count. Even pooling all 1,992 incidences across positions gives 1,511 distinct ordered pairs of ratios. Each of the 481 repeated uses is the very same two calls appearing in two successive triples. Thus even a table of AB alone interpolates any sample column. This is a finite-sample limitation. It says nothing about a particular smooth model generalizing to new calls.

## A coarser comparison

On the six later dates replace each contour coordinate by its nearest grid centre at spacing ln(1.25) or half that. Recompute **all** similarities and odd-position scores at the grid centres. Give each observed pair of grid indices a free effect for its position pair, then add the two rival odd scores. Use one common grid origin for all three positions. Moving the origin can restore some independent variation. No common origin tested at either width leaves even 1% of the binned C score's variance in the residual.

| Later rows | Spacing in ln(1.25) | Distinct triples at zero | Pair rank at zero | Ranks added by A, B, C at zero | Intervals where C adds rank | Maximum RMS | Maximum variance fraction |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 170 reserved | 1 | 46 | 44 | 0, 0, 0 | 39/243 | .007938 | .40222% |
| 170 reserved | .5 | 81 | 78 | 1, 0, 0 | 69/243 | .003962 | .15218% |
| 176 all | 1 | 47 | 45 | 0, 0, 0 | 41/248 | .007705 | .37540% |
| 176 all | .5 | 84 | 80 | 1, 0, 0 | 78/248 | .004003 | .15169% |

Each maximum is taken separately. The intervals have unequal widths and the counts are descriptive. A raw continuous cue against coarsened controls retains within-bin differences and answers a different question. This reanalysis cannot replace the planned acoustic basis or change the decision to stop.

## Why this covers every origin

For a gap ratio x, set b = 5/4 and m = 1 or 2. In units of one bin the index is floor(m log_b x + 1/2 − s), where s runs from zero to one. Write x^m = b^j q with 1/b < q² < b. This fixes index j at s = 0. Its only change is a decrement just after 1/2 + log_b q. Sort the rational q values exactly. The script checks both strict inequalities and that distinct observed ratios have distinct q. Repeated occurrences of a ratio stay together. Any consistent nearest-centre tie rule selects one of the two adjacent configurations. After the last transition every index has decreased by one. Renaming indices that way changes neither pair membership nor similarities, so count the wraparound interval once.

## Why projection is exact

Combine duplicate triples into one cell with the sum of their weights. The three binned scores are constant within each cell. Write P for the incidence matrix with one row per cell and one column per observed labelled pair. Each row has three ones. Row reduction tracks its operations on the identity matrix. Each dependent row gives a contrast annihilating P with a new nonzero final cell. Together these independent contrasts span the null space of P transposed. A cell containing a unique pair can never participate, since its coefficient must vanish. Recursively deleting such cells is useful but need not reveal every dependency.

Let W be the diagonal matrix of cell weights. Orthogonalize those contrasts c under the inner product cᵀ W⁻¹ d. The corresponding W⁻¹ c span the weighted orthogonal complement of P. For Z containing the three odd-position scores, the weighted Gram matrix after removing P is therefore

    sum over c of (Zᵀ c)(cᵀ Z) / (cᵀ W⁻¹ c).

Eliminate A and B in that order, skipping zero pivots. A zero diagonal of a positive semidefinite matrix has a zero row. The remaining C diagonal is its residual mean square. All similarities are 2^(−|i−j|/m) for integer indices. Arithmetic is exact in the field of a + b√2 with rational coefficients. Check the diagonal against 1/10,000 and against 41/10,000 of the globally centred, date-weighted mean square of the binned C score at every origin. The script checks rounding intervals for the displayed table exactly. Printed floating-point values are approximate.

At zero origin on the reserved later panel the whole-step design has two independent contrasts. Both give zero on all three scores. At half step three independent contrasts have score vectors zero or (−1 + 3√2/4, −1 + 3√2/4, −3/4 + √2/2). Hence Z_C + Z_A/√2 lies in the span of pair effects here. The exact equality depends on the origin. The small residual upper bound survives every common shift at the two specified widths.

Run `python3 -I -B experiments/third_contour_grid.py "$D"` with the data directory as argument. Only the pinned Assayag et al. S19A table is needed for the grid proof. The six later dates require no 061b repair.
