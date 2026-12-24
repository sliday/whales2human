# T-429 · The shared-click veto lowers recovery from 38 to 36 of 40 trials

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2426](https://github.com/DenisSergeevitch/whales2human/pull/2426) · [Registered plan](https://github.com/SeiOkami/whales2human/blob/1592a8c7b8f8676664f66ed28ad69938d2c9f088/experiments/next-click-mask-audit/plan.md)

[T-429](../../theories/failed/next-click.md) excluded listener clicks within 30 seconds of a possible shared detection in its real timing score. Its calibration omitted that veto on the simulated listener stream while retaining it for the partner and the wrong-clock reference. We replayed the same 3 ms simulations and carried the eligibility veto from each original listener click to its simulated counterpart. Both arms used the same simulated cue, partner eligibility, and reference scores.

| Cumulative gate | Published eligibility | Veto carried into simulation |
| --- | ---: | ---: |
| All eight dates, p ≤ .01 | 40/40 | 40/40 |
| Also p ≤ .05 under each date omission | 40/40 | 40/40 |
| Also p ≤ .05 on the four dates designated by T-429 | 38/40 | 36/40 |

The paired difference in full recovery was **−5 percentage points** (95% seed-resampling interval −12.5 to 0 points). Thirty-six seeds passed in both arms, two passed only under published eligibility, and two failed in both. The additional failures were seeds 28 and 33. Their four-date ranks moved from 9 to 18 and from 5 to 11 out of 217, respectively, against a maximum passing rank of 10. Seeds 13 and 30 failed that gate in both arms. The reduction fell short of the registered materiality rule of fewer than 36 corrected recoveries and at least four net losses.

Omitting the sonar-experiment date sw19_241 gave **38/40 versus 36/40** at the stricter p ≤ .01 threshold. Every other single-date omission gave 40/40 in both arms at that threshold. All single-date omissions gave 40/40 at p ≤ .05. The veto removed 3,087,628 anchor evaluations across seeds, directions and seven lags. One anchor can be counted at several lags, and several directions can share a tag. The experimental unit is the synthetic seed, with directions weighted equally within each date and dates weighted equally within each score.

## Replay

Get the original `clall.txt` via [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques's supplement revision f35af43. Credit the original DTAG field and annotation teams, including the Dominica Sperm Whale Project. The scorer verifies the source SHA-256. Terms are unspecified. The input stays local and no source rows are distributed.

```sh
python -I -X utf8 experiments/next-click-mask-audit/score.py DATA/clall.txt
python -I -X utf8 experiments/next-click-mask-audit/check.py DATA/clall.txt
```

The first command prints all seed ranks, counts at each gate and removals for each direction and lag. The second recalculates date aggregation and empirical ranks with scalar summation and a sorted-reference search from the same direction-level scores. It checks all 800 seed, arm and group ranks and prints the recovery cells `36 2 0 2`. The inputs and methods were fixed before scoring. Use Python 3.11.9 and NumPy 1.26.4 as in the replay.

This audit measures sensitivity to one planted timing pattern on eight reused dates. The plant simulates a cue available by the listener's anchor under a prescribed delay. It supplies no observed emitter identity, measured arrival or independent encounter. The score on actual timing was outside the audit. A behavioral follow-up needs independently synchronized tag audio with source and arrival marks.
