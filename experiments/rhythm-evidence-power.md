# How well could any test detect this change in start odds?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/current/rhythm-evidence.md) · [Plan](rhythm-evidence-plan.md)

At 5% false alarms, even an ideal test on the five fixed later outside schedules has power **at most 21.12%** for the proposed change. For the evidence left after accounting for timing to click five, the ceiling is **15.08%**. No wearer starts enter this calculation.

| Minimum donors | Update | Episodes with a change | Changed bins | Attainable in ideal experiment | Ceiling |
|---:|---|---:|---:|---:|---:|
| 1 | Full | 153 | 1,652 | 21.0755% | 21.1193% |
| 1 | Beyond timing | 145 | 1,508 | 15.0419% | 15.0744% |
| 7 | Full | 152 | 1,638 | 20.6162% | 20.9061% |
| 7 | Beyond timing | 145 | 1,506 | 14.9494% | 15.2318% |

These are outward bounds on the **best possible power in the specified experiment**. The lower endpoint grants the freedom to design the entire hazard policy. A particular fitted forecast could do much worse.

## What is assumed

Condition on the complete outside schedule of 269 episodes and 10,052 bins in chronological order. Each possible wearer start belongs to at most one bin. An outside competitor ends the episode and wins ties. At each surviving bin give the null any conditional probability p of a wearer start first. Under the alternative use q = rp/(1−p+rp) with r = 2^z for that bin. Repeat for the component beyond timing. The initial information has the same law. So do all auxiliary observations given the past and the current event bit, including finer onset times and activity after an event and between episodes. A hazard policy can use the entire past but cannot see which law generated it. A non-anticipating policy is allowed to be designed for this fixed schedule.

A start exits the episode. Survival permits another tick if one remains. On each realized history the likelihood ratio acquires factor q/p or (1−q)/(1−p), with deterministic bits carrying no information. These factors have conditional null mean one. Risks may depend on the entire history. No independence of bins or episodes is required. The result requires 5% size on this schedule. Feedback changing outside calls, informative selection or a change in recording quality can violate the assumptions.

## Upper bound

Let V(s) be the largest s × power − (1−s) × size over tests and hazard policies for prior probability s of the alternative. V is convex as a supremum of affine functions. Its terminal value is max(2s−1,0). For branch probabilities a,b under the two laws, write

    D = (1−s)a + sb,
    T(a,b,F) = D F(sb/D), or zero if D=0.

This is the branch mass times the continuation value at the updated probability. Let E be the value for all later episodes and S the value after surviving this bin. Working backwards, initialize S=E at the episode end. Replace S at each tick by the maximum over p of

    T(p,q,E) + T(1−p,1−q,S).

Each branch can use its own continuation. Skipping a tick with p=0 preserves S, which already offers E by skipping all remaining ticks. Thus zero shifts add nothing. At the start every test of size at most 1/20 has power ≤ [V(s)+(1−s)/20]/s for every s>0.

The [checker](rhythm_evidence_power.py) bounds this recursion using linear interpolation of upper values on a uniform grid in s. Convexity ensures that each chord is an upper bound. For fixed s the expression being maximized is also convex in (p,q), since each branch is a supremum of linear forms. Enclose the odds curve between its diagonal chord and tangents at equally spaced p values. A convex function on this polygon is bounded by its largest vertex value. Besides the endpoints, adjacent tangents at a,b give vertices

    (a+b+2(r−1)ab, r(a+b)) / [2+(r−1)(a+b)].

Rounding r away from one enlarges the enclosure. Above the diagonal, round each vertex left and up. The original point lies between the diagonal and the segment joining the new vertex to (1,1). Below the diagonal reverse the rounding and use (0,0).

## Numerical safeguards and attainable bound

Use G=2048 posterior intervals and 32 probability subdivisions, or G=512 and 16 for seven donors. Taylor terms 0–15 for exp(x) and a geometric remainder from term 16 with ratio x/17 verify 0.693147180 < ln 2 < 0.693147181 and enclose 2^z for |z|≤2 by reciprocation as needed. Store values in units of 1/U, U=2²⁹, rounding up. Use denominator M=2⁶²/(GU) for vertex coordinates. The two weighted interpolation numerators together are at most GMU=2⁶². The code checks that rounding and posterior indexing also fit signed 64-bit arithmetic. Minimize the final bound over positive grid points.

For the other direction, try null risks at the subdivision points. Each branch selects a feasible child policy near its posterior. Store size rounded up and power rounded down using the adverse endpoint of the interval for q. An observed random choice, independent of the hypothesis, between two policies whose upper sizes bracket 5% achieves at least the interpolated lower power. This only witnesses what is possible under the generous mathematical assumptions.


## Why the sign matters even with two ticks

As an independent synthetic test take two ticks in a single episode, both with z=1 or both with z=−1. For a test of size x, the two optimal powers are

    plus     1 − [sqrt(1−x) / (2−sqrt(1−x))]²
    minus    4x / (1+sqrt(x))².

At x=.05 these are .096341644609 and .133581474681. The checker has to enclose both. Reversing the sign changes which paths survive to another informative decision.

To see this, condition on the auxiliary random seeds. Let u and v be the two null survival probabilities on the no-event path. For a doubled odds alternative the first-event likelihood ratios are 2/(2−u) and 2/[(2−u)(2−v)], followed by 1/[(2−u)(2−v)] for no event. The most informative rejection regions at the vertices use an event by a particular tick. To reject either event at size x take uv=1−x. The alternative survival uv/[(2−u)(2−v)] is smallest for u=v. A single tick is covered by v=1.

For halved odds the ordering reverses. Rejecting survival through both ticks has null size uv=x and alternative probability 4uv/[(1+u)(1+v)], again maximized at equality. The other nontrivial vertex uses survival of the first tick. Both displayed curves are concave by differentiation. Randomized tests and mixing with common random seeds cannot exceed them.
