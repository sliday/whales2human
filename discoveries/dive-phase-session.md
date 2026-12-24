# T-373 · Dive-cycle phase within baseline episodes

**The partner-phase forecast failed within continuous baseline episodes.** On the seven reused dates, the episode-core contained 106 ordered-pair cases from 78 distinct recipient cycles. After correcting the training weights to give each date equal total weight, mean skill across supported dates was −0.139732. Two of four dates with at least eight cycles improved. The observed mean was below the 95th percentile of 199 phase rotations within the same baseline episodes (−0.061075, add-one fraction 0.265).

The [frozen plan](../experiments/dive-phase-session-plan.md) applies the original [T-373](../theories/current/dive-phase.md) case rule and then requires B's cycle and own-clock history, and A's reference and period history, to remain in one supplied baseline episode per tag. S148M episodes use the released `Session` labels. S160W episodes use contiguous `fitBool_baseline` runs. The scoring unit is deployment date. Weight each date equally in training and split that date's weight equally among distinct B cycles and then among each cycle's retained caller comparisons.

The original 137 eligible ordered-pair cases (106 distinct B cycles) reduce to 106 core cases (78 cycles). Of the 31 cases outside the core, 16 cross an episode for both tags, nine for A only and six for B only. Core per-date skills were +0.0096 (2005-07-18), −0.5576 (2017-07-01), −0.6974 (2017-07-05), −0.1101 (2019-08-29), +0.0992 (2019-09-12), and +0.1384 (2019-09-16). The four supported dates were 2005-07-18, 2017-07-01, 2019-08-29 and 2019-09-12. Of 199 rotations, 52 matched or exceeded the observed mean over those dates.

Removing each supported date from both training and evaluation gave mean skills of −0.096452, +0.014252, −0.145676 and −0.250745 in the order listed above. Pooling the held-out errors by cycle across all six core dates gives +0.005931. This diagnostic includes both low-support dates and gives large dates more weight. The planned decision uses the four-date mean. Both programs now print each of the 199 rotation scores and the four deletion scores.

**2026-12-23 correction.** YevgeniyMovsesov recovered the same case and cycle counts and found the weighting discrepancy. The superseded scores from both original programs used the date's number of retained comparisons as the weight divisor and gave −0.109988 skill with 32 of 199 rotations at least as large (add-one fraction 0.165, 95th percentile −0.067533). Dividing by the number of distinct cycles reproduces the review's result and the same failed verdict. [Reproduction details](../experiments/dive-phase-session-plan.md#post-review-reproduction--2026-12-23) · [YevgeniyMovsesov’s review](https://github.com/DenisSergeevitch/whales2human/pull/1957#pullrequestreview-6479968520)

This is a sensitivity analysis of previously examined recordings. It adds no encounter or independent replication, verifies no sound reception, and does not change the original inconclusive T-373 result. The smaller and clustered sample leaves weak effects unresolved. See [PR #1957](https://github.com/DenisSergeevitch/whales2human/pull/1957).

## Replay

With the pinned S148M and S160W files staged outside the repository as `$D/mtab.Rd` and `$D/Supplementary_data.Rdata`:

```sh
python3 -I experiments/dive_phase_session.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata"
python3 -I experiments/dive_phase_session_check.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata"
```

Both programs verify SHA-256 before parsing. The scorer uses NumPy weighted least squares; the independent recount reconstructs rows and solves the weighted normal equations separately. No source rows are redistributed.
