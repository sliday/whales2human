# Can pairs of openings reproduce the three-opening score?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/current/third-contour.md) · [Plan](third-contour-plan.md) · after the acoustic support check


This is a post hoc acoustic check after the support gate failed. The movement traces stayed closed. On all **664 reserved triples together**, the three-opening score can be reproduced exactly by adding three continuous functions, each given only two openings. The functions are shared across dates. Each one can change by less than .8 units of score per unit of total absolute change in its two log contours. For comparison, a single native similarity has maximum slope ln 2 / ln 1.25 ≈ 3.10628 under the same distance.

This is a hindsight interpolation. It does not show that these functions are simple, that they predict new calls or that the wearer used any of these cues. In particular, limiting slope still allows many changes of direction. It does explain why a residual against a **finite** pairwise basis cannot, by itself, demonstrate dependence on three openings.

Write u for the log ratio of the first two gaps as defined in the plan. Find the smallest L permitting

    Z_C = f_AB(u_A,u_B) + f_AC(u_A,u_C) + f_BC(u_B,u_C) + a Z_A + b Z_B

on every reserved row. Each f has Lipschitz constant at most L in L1 distance. The roles of its two arguments are fixed. No date, identity, duration or motion enters these functions.

| Allowed predictors | Lower bound | Upper bound |
| --- | ---: | ---: |
| Three pair functions alone | .790770172 | .790770173 |
| Also allow the two rival odd positions | .737350641 | .737350642 |

The second fit allows any real a,b. It uses approximately −.30178 and −.19954 respectively. These rival columns themselves use three openings. The first row alone makes the pair-only comparison. For scale, one third of the reference slope suffices in both rows and one quarter suffices only in the second. The reference is a property of the score formula, with no known biological cutoff.

## How to check the bounds

Run `python3 -I -B experiments/third_contour_bounds.py "$D"` with the same data root. The script runs synthetic tests first, then rebuilds the reserved roster and solves both programs. It prints bounds rounded outwards in billionths. It needs no saved solver files. It checks the input hashes through the original reader. Only the two acoustic tables are used.

**Search.** Give each pair function a height at every observed input. For every pair of rows require the absolute difference in heights to be at most L times the L1 distance. We can initially keep only 19,210 undirected links over the three planes. If a third point lies inside the coordinate rectangle, the distance via that point is the direct distance, so adding the two shorter inequalities suffices. Sorting by the first coordinate and scanning record neighbors in each forward quadrant implements this reduction. The search uses numerical linear programming. Neither certificate relies on the solver reporting the right optimum or on the reduced edge set being complete.

**Input precision.** The claims use the exact decimal gaps in the table. At precision 45, enclose each division, logarithm, product, difference and exponential by the adjacent decimal numbers on either side of the correctly rounded result. Use monotonicity on positive arguments, and include zero if the difference spans zero before taking its absolute value. Multiply the bounded factors for Z using rational arithmetic. The script verifies that each true contour and each true odd-position value differs from its stored binary value by less than ε = 10⁻¹⁵. Thus every pair distance is within 4ε. This bounds numerical error only. Annotation and timing errors could be much larger.

**Upper bound.** For the proposed numerical heights let S be the greatest slope on the stored coordinates and m the smallest distance. Check all 660,348 undirected distances over the three planes with exact integers. Here m > 4ε. Let R be the largest absolute interpolation error on the stored numbers plus ε(1+|a|+|b|). At the true inputs add the exact remaining discrepancy to the third height of each row. This changes every height difference by at most 2R. For stored distance d the resulting slope is at most (Sd+2R)/(d−4ε), maximized at d=m. The minimum over all corrected heights plus this slope bound times distance from their respective inputs extends each function to the plane. It agrees at the observations by the very inequalities checked.

These extensions can have corners. If differentiability is desired, any **strictly** larger bound, including .8 here, allows smooth interpolation. Convolve each extension with a nonnegative smooth kernel of integral one supported in a ball of radius tending to zero. This preserves the Lipschitz bound and makes the height errors tend uniformly to zero. Use fixed disjoint smooth bumps of height one at the finitely many distinct inputs to correct the remaining errors. Their additional slope tends to zero with those errors.

**Lower bound.** The upper bounds are less than one, so only L ≤ 1 needs consideration. When the rival terms are allowed, subtract one row from two others. The script chooses a row minimizing the sum of the two rival values and rows maximizing each rival. The determinant in these two equations exceeds 1/2 in absolute value after subtracting 8ε for possible error. Each difference of rival values has magnitude at most one. Since |u| < 5, each plane has diameter at most 20. Each right-hand side after removing the pair contributions is bounded by 1+3×20 = 61. Cramer's rule gives |a|+|b| ≤ 488. Call this bound B and use B = 0 without rivals.

Take signed weights w from the candidate dual solution and subtract their sum from the first weight to make the total exactly zero. On each plane, send signed amounts along the proposed edges. Charge absolute amount times stored distance plus 4ε per unit. Remaining discrepancies between required and achieved net outflow sum to zero. Their positive mass can travel directly to the deficits at cost at most 20 per unit. Let C be total cost over all planes. Then the absolute weighted sum of the three functions is at most LC, by summing the edge inequalities. With dots on stored values and e = ε Σ|w|, this gives the checked lower bound

    L ≥ (|w·Z_C| − e − B (max(|w·Z_A|, |w·Z_B|) + e)) / C.

Any weights and flows with positive C give a valid inequality after the stated repairs. The code converts the floating-point proposals to exact scaled integers before checking either side.

**Synthetic controls.** Use every triple of contours from {0, ln 1.25}. With the two adjacent levels, K is one or a half. The optimum is 1/(8 ln 1.25) both ways. Without rivals the binary identity in the plan gives three pair tables of range 1/8. For the lower bound, average any representation with its simultaneous binary complement. Each pair table now depends only on equality. For any values a,b the required changes in the AC and BC tables are (a−b−1)/8 and (b−a−1)/8 in some order. At least one magnitude reaches 1/8. Adding the third level 2 ln 1.25 and keeping all 27 triples makes interpolation impossible even with both rivals, by the mixed differences in the plan. The solver must recover these contrasting outcomes before reading either acoustic table.
