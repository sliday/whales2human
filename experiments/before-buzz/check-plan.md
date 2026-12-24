# Follow-up after the first scores · 23 December 2026

The [fixed scorer](https://github.com/Waland2/whales2human/commit/9f475b9cd50f89204e2c0cc248d0e282515023b5) reproduced 187 and −2.54 m. The 83 with earlier matches gave −5.81 m relative to the original rotations. The second forecast saved 0.88 and 0.41 m in 10 and 68 cases but failed the Norwegian earlier and rotated controls. The 1 s earlier b clock also gave a negative deletion in Dominica. **Retire the update.** The checks here cannot reverse that decision.

Recount the nominal subsets and losses directly from the two pinned files with scalar time lookups, exhaustive time-near gap search, independent grids and linear fits. Compare to the original methods in [the plan](plan.md). Explicitly rotate the triggers to check the analytic mean.

Three post hoc diagnostics, no refitting of the rule.

1. The baseline's Norwegian error exceeded 54 m. Check holding B at the last depth and repeating B's last minute instead, on the same 78 opportunities, with and without the 5 m adjustment.
2. Rotations can move a cue between different dives. Repeat nonzero rotations within each direction and same B block (≥480 s gap as in the forecast). Drop blocks with only one scorable opportunity from both sides of this diagnostic. Compute the weighted mean across retained triggers. Also keep just the first trigger of each B block to check concentration.
3. A few matching clicks might qualify many buzzes by accident. Repeat the pre-buzz support check with eight matching gaps at the six wrong clocks on the 187. Report the fixed forecast gain among its own nominal cases passing eight gaps, by encounter. No support threshold or new hypothesis for this subset.

### After the independent recount

The 5 m update made repeating B's last minute worse on both dates. To see how much the particular 5 m choice matters, bound the gain of **any** constant nonnegative away adjustment to that simple forecast. With absolute loss, use the nonnegative part of the median of (repeat forecast minus actual) times the sign of A's relative depth. Compute separately within each encounter, with the outcomes visible. This is an optimistic bound on the nominal scored examples, never a validation score.
