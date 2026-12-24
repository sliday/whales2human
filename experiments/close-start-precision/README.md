# T-2041 · Close-start precision audit

Plan: [plan and dated clarification](plan.md) · [scorer](score.py) · [independent recount](check.py) · @SeiOkami with Codex · [PR #2041](https://github.com/DenisSergeevitch/whales2human/pull/2041)

The frozen primary applies the immediately previous-call rule: both previous calls must have ended by the earlier new start. The inventory yields 901 F2 opportunities across all 13 dates, including six previously scored dates. The contrast uses the seven already examined development dates only, with 714 pairs before duplicate-view removal and 689 afterward. The joint counts are 24/232 close versus 17/457 farther, with an equal-date mean of +3.943 pp. The prior latest-completed-call implementation yielded 907 opportunities overall, 695 development pairs after copy removal, 24/232 versus 17/463 and +3.962 pp. Those figures are retained as an implementation sensitivity.

At zero-origin q=0.1, 1, 2, 5 and 10 ms, the primary mean is +3.943, +3.943, +3.943, +3.747 and +4.861 pp. The 0.1 ms phase control is degenerate because all 999 phase controls produce the same rate difference. Lower-tail phase percentiles at 1, 2, 5 and 10 ms are 100, 100, 51.952 and 53.954. Start order cannot reverse under monotone rounding; at the 250 ms classification boundary, observed far-to-close crossings are 1, 1, 5 and 10 for q=1, 2, 5 and 10 ms, with no close-to-far crossings. All leave-one-date-out means stay positive through 10 ms. The 20 and 50 ms grids are stress-only. Timestamp text precision is not an actual timing-error estimate.

Replay the pinned input outside the checkout:

```sh
python -I experiments/close-start-precision/score.py "$D/S01/sperm-whale-dialogues.csv"
python -I experiments/close-start-precision/check.py "$D/S01/sperm-whale-dialogues.csv"
```
