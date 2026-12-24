# Which combinations of three click series can distinguish the last one?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/current/third-contour.md) · [Plan](third-contour-plan.md) · after the acoustic support check

Three successive calls A, B and C have opening gaps g₁,g₂. Write u = ln(g₂/g₁), v = ln(g₁+g₂), Kᵢⱼ = exp(−β|uᵢ−uⱼ|) and β = ln 2 / ln 1.25. The proposed cue Z_C = K_AB(1−K_AC)(1−K_BC) is large when A and B have similar shapes and C differs. Define Z_A and Z_B by rotation.

The comparison here allows a sum of arbitrary AB, AC and BC tables plus arbitrary constant multiples of Z_A and Z_B. Each table sees both calls in its ordered slots. **Eight deliberately chosen triples suffice to separate Z_C from that comparison.** A stronger separation takes 12. These synthetic calculations say nothing about what an animal perceives. A model that can multiply pair features already computes the cue exactly.

## A trap even with many different contours

Whenever uⱼ lies between uᵢ and uₖ, put x = Kᵢⱼ and y = Kⱼₖ. Then Kᵢₖ = xy. Expanding the products gives

    Zᵢ + Zₖ − Zⱼ = x + y − 3 Kᵢₖ + Kᵢₖ².

On any single choice of the middle slot, the cue is a linear combination of the two rivals, pair similarities and squared similarities. Either admissible middle works at a tie. Allowing coefficients to switch by middle slot reproduces the cue everywhere. Choosing that slot already uses joint order information.

## An exact calibration

Use gap pairs (369,369), (328,410), (288,450) ms, indexed 0,1,2. All finish at 738 ms and uⱼ = j ln 1.25, so Kᵢⱼ = 2^(−|i−j|) for levels i,j. A balanced contrast assigns signed weights to triples with sum zero at each fixed AB, AC and BC. This kills every additive pair table. If it also kills both rivals, any approximation to Z_C has maximum error at least |Σw Z_C|/Σ|w|.

**Eight cells.** Cross A,B in {0,1} with C in {1,2}. Give each corner sign (−1) raised to the number of upper levels. Alternating sums of (Z_A,Z_B,Z_C) are (0,0,−3/16). This forces error 3/128. Every nonzero contrast needs at least two A slices. In each, a nonzero B by C table with zero row and column sums needs at least four cells. Thus six cannot work. Equality requires the two slices to be opposite copies of one rectangle. The checker enumerates all 27 cubes and finds four isolating C. Each has the same absolute effect. The pair rank is seven, so subtracting the signed mean effect along the sole contrast leaves an exact pair fit. The lower bound is attained.

**Twelve cells.** Use unit signs on the triples below.

    + 002 220 010 100 212 122
    − 000 222 012 102 210 120

Pair margins cancel and signed sums are (0,0,3/8). The forced error is 1/32. This is optimal even over all 27 cells. An additive predictor P satisfies |Z_C−P| = 1/32 everywhere, where a,b,c denote the level indices and

    32P = h(|a−b|) + 4|a−c| + 4|b−c|,
    h(0), h(1), h(2) = 1, −5, −7.

Here h = (16K_AB²+12K_AB−25)/3, so even the finite similarity and absolute-difference basis attains the bound.

The 12 cells are necessary for this strength on this grid. Orient an optimal contrast so every occupied sign agrees with Z_C−P, as equality requires. Direct evaluation gives

    16(Z_A+Z_B) = H(|a−b|) − 3·1{021 or 201},
    H(0), H(1), H(2) = 0, 4, 9.

Both exceptional cells have positive residual, so cancellation of the rivals forces both weights to zero. Repeatedly deleting cells where a fixed pair has only one remaining sign leaves exactly the 12 above. Their pair rank is 11, hence the maximizing contrast is unique up to scale.

## Balancing and errors in the times

One contrast can be fragile. On the 8 or 12 cells alone even one rival with a tiny nonzero contrast spans the only remaining dimension. To separate **all three** odd positions after pair tables use these three cubes, with 01 meaning levels {0,1}.

    01 × 12 × 12      01 × 02 × 01      01 × 01 × 12

They isolate A,B,C respectively with absolute sums 3/16. Their union has 16 cells, the minimum for three independent contrasts. Indeed, ignore cells used by no contrast. With fewer than 16 cells at most three A slices remain. If two, opposite copies have at most seven cells each. A row and column balanced table on seven cells has at most two free directions, and one on five cells at most one. To see this, treat entries as edges between row and column vertices. With seven edges at most one connected component can contain a cycle, since each cycle needs four edges. Its dimension is edges minus vertices plus one, by eliminating a spanning tree. Four vertices allow at most four edges and five at most six. If three slices remain, the two smallest have at most five cells each since 4+6+6 = 16. They determine the third. Either way at most two directions survive.

Rotating the sharp 12-cell design through all slots uses 20 cells, precisely those with at most one level 1. Uniqueness forces all 20 to achieve the sharp bound separately for all slots. Exact least squares gives the following when each occupied cell receives equal weight.

| Cells | Pair rank | Rank with rivals | Mean squared residual for C |
|---:|---:|---:|---:|
| 8 | 7 | 7 | 9/16384 |
| 12 | 11 | 11 | 1/1024 |
| 16 | 13 | 15 | 9/32768 |
| 20 | 16 | 18 | 3/5120 |
| 27 | 19 | 21 | 1/1920 |

Balanced pair margins between arms still allow some levels to occur more often. Requiring all three levels equally often per slot within each arm is stricter. For disjoint arms with integer counts the smallest such C-isolating design needs 18 occurrences per arm including repeats. Its best normalized contrast is 1/64. For the exhaustive check let k be total absolute weight per level, even and at least four. Each fixed-C slice has zero row and column totals. Enumerate its four free entries in [−k/2,k/2], keep absolute sum k, and force the third slice from the first two. Test all remaining margins and rivals. At k = 4,6,8,10,12 the counts before testing rivals are 0,24,0,0,264. Only the last admits a nonzero isolated contrast. Without repeats k ≤ 9, so no such fully balanced design exists on this grid.

See [timing bounds](#timing-uncertainty) for a separate check allowing small independent changes to the three click times of each call. Run `python3 -I -B experiments/third_contour_trade.py` with Python 3.11 or later. All arithmetic used for the checks is rational.


## Timing uncertainty

Unrestricted pair tables can memorize distinct measured pairs. Even arbitrarily small jitter can make all pairs distinct. Here each additive pair function instead has Lipschitz constant at most L in the sum of absolute changes in its two calls' (u,v) coordinates. Both rival coefficients remain unrestricted and fixed across cells.

Let each of three click times move by at most q ms per occurrence and put δ = 2q. Write a,b for the nominal gaps. The mean value theorem gives the bounds

    |Δu| ≤ d = δ/(a−δ) + δ/(b−δ),
    |Δv| ≤ t = δ/(738−δ).

Since (5/4)^25 > 2^8 we have β < 25/8. For r = (25/8)(dᵢ+dⱼ) < 1 and nominal similarity K, the perturbed similarity lies in [K(1−r), min(1,K/(1−r))] by exp(−r) ≥ 1−r. Multiply nonnegative interval endpoints to enclose each perturbed Z. No assumption about independence of the errors is needed.

Choose three contrasts as above, each oriented to its positive odd slot and divided by its count n of occupied cells. Let Bᵢⱼ be the resulting signed mean contrast of Zⱼ on row i. From the interval bounds compute for each row its lower diagonal endpoint minus the sum of the off-diagonal absolute upper bounds. Let m be the smallest of these row differences. For a = (−θ_A,−θ_B,1), take the row corresponding to the largest |aᵢ|. If m > 0 then ‖Ba‖∞ ≥ m‖a‖∞ ≥ m. This handles even very large rival coefficients.

On each of the three pair margins match positive entries to negative entries with exactly the same nominal pair. The distance between their perturbed pair coordinates is at most 2(dᵢ+dⱼ+2t). Sum those bounds over all positive entries and all three pairs, divide by n and take the largest row total T. The additive functions contribute at most LT to each normalized contrast. Consequently the largest cell error is at least max(0,m−LT).

| Per-mark radius in ms | 16 cells, L=25/16 | 16 cells, L=25/8 | 20 cells, L=25/16 | 20 cells, L=25/8 |
|---:|---:|---:|---:|---:|
| 0 | 3/128 | 3/128 | 1/32 | 1/32 |
| 1/60 | .02031 | .01815 | .02814 | .02598 |
| .05 | .01405 | .00758 | .02192 | .01545 |
| .10 | .00465 | 0 | .01258 | 0 |
| .15 | 0 | 0 | .00321 | 0 |
| .25 | 0 | 0 | 0 | 0 |

All nonzero decimal bounds are rounded down. Zero is inconclusive. The two budgets are illustrative. Each u coordinate affects two pair functions, giving total slope at most 2L. Each partial slope of Z itself is at most β. For x = K_AB, y = K_AC, z = K_BC the A derivative in absolute value is bounded by βx(1−z)[(1−y)+y], the B bound follows by symmetry, and the C bound is βx[y(1−z)+z(1−y)]. Continuity extends these bounds across ties. The smaller budget therefore permits a total slope comparable to Z. Neither the budgets nor the error radii are estimated from recordings. These bounds concern the best worst-cell approximation with fixed nominal design membership. They do not calibrate outcome scores or reveal animal behavior.
