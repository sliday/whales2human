# Decision record, 23 December 2026

The [plan](plan.md) preceded the scores. We replayed the six original
commits on main to separate this work from a different experiment.
The plan moved from local dbe6f386d to 9c706852f with identical content.
The first score (local b35072628, now 50e2961ee) gave
86.50% against 39.46%, falling to 51.48% without 5562. For 5562 as A
on 11 February, 244 of 253 possible contrasts switched candidates under at
least one deletion. Formatting and literal dictionary cleanups gave identical JSON.

## Post hoc challenge, recorded before computing these diagnostics

The 253 contrasts need not resemble consecutive calls. For **each single**
supported deletion separately, connect each pair of A calls unless their
relative preference strictly reverses. Include ties as edges. If this graph
has k connected components, any ordering of the retained calls must cross
components at least k−1 times. That many adjacent contrasts must flip under
the same deletion, even allowing adversarial order. For m separate nonempty
chunks covering the same calls, the bound is max(0,k−m). This does not
assume one exchange and is silent on unrecorded intermediates. Report the
strongest bound with its date, and all deletions in the replay. No biological
frequency estimate. Verify the graph count by a second method.

Can we identify a hazard from history alone? For each pair-day ask whether
every deletion retains three examples per ID and the original and revised
profile differences have strictly positive dot product (>1e-12).
Abstain on missing support or an orthogonal/reversed axis. This diagnostic
uses no target sounds to make its decision but was designed **after**
examining their scores. Report retained pair-days, the unchanged calibration
metrics there and remaining flips on the third-voice contrasts. A positive
dot product cannot guarantee agreement for every possible change.
No replacement of the original result, no further tuning.

Each single deletion gave a zero component bound. The history check kept
four pair-days including the case with 244 reversals. It fails as a guard.
A separate post hoc deduction uses the union of flips over all four deletions
for that case. There are only nine non-flipping edges for 22 adjacencies.
At least 13 would change under some deletion if all 23 calls formed one list.
Apply the same component count to the union for a possibly tighter bound.
This changes the quantifier. Different edges can flip under different deletions.
Also reconstruct these counts using dot products and disjoint sets.
