# T-1539 · Conditional error modes in the Hawaii coda finder

@SeiOkami with OpenAI Codex · [#1965](https://github.com/DenisSergeevitch/whales2human/pull/1965) · 23 December 2026 · [Plan](../../experiments/hawaii-codas-error-mode-plan.md), frozen in `4809a788791404b455240894680ddab21d5309b6` · [replay](../../experiments/README.md#conditional-hawaii-coda-error-modes)

**The planned conditional error-mode prediction failed.** Among detected but non-whole insertions in the 75 common encounter × crowding × insertion-level strata, made insertions did not have higher matched odds of being found only as `other_run`, rather than left as a coda with other clicks (`changed`), than real transplanted codas did. The stratified odds ratio was **0.959** (made relative to real); it was above 1 in **3 of 5** encounter summaries, below the frozen 4 of 5 requirement. This is a failure of the directional prediction, not proof that the two insertion types have identical error distributions.

| Encounter | Common strata | Made: changed / other_run | Real: changed / other_run | Matched OR (made vs real) |
| --- | ---: | ---: | ---: | ---: |
| 2017-07-16 | 15 | 78 / 34 | 68 / 65 | 0.459 |
| 2017-07-19 | 15 | 66 / 28 | 184 / 54 | 1.040 |
| 2017-07-31 | 15 | 61 / 23 | 109 / 90 | 0.560 |
| 2017-09-18 | 15 | 119 / 90 | 142 / 88 | 1.191 |
| 2017-10-28 | 15 | 162 / 98 | 240 / 97 | 1.304 |

The table reports `changed / other_run` counts. Across the matched strata, made insertions had 486 `changed` and 273 `other_run` outcomes (759 non-whole detections); real insertions had 743 `changed` and 394 `other_run` outcomes (1,137 non-whole detections). Their crude `other_run` shares were 36.0% and 34.7%. The frozen Mantel–Haenszel comparison controls the three matched stratum labels and reverses that small crude ordering: numerator 85.366058, denominator 89.056325, OR 0.958563.

The matched-cell totals were 3,255 made insertions: 2,306 whole, 486 changed, 273 other_run and 190 lost; and 2,650 real insertions: 1,216 whole, 743 changed, 394 other_run and 297 lost. Fifteen single-condition strata (605 insertions) were excluded because they have no matched counterpart. The full 75-cell counts are printed by the replay command. Whole recoveries and lost insertions were excluded from the conditional error-mode denominator, as fixed in the plan.

## Limits and next test

The published table aggregates away clip, minute and insertion IDs, so the original planted trials cannot be paired or resampled. These are five reused development encounters, not independent replication; the per-encounter values are descriptive. `changed` and `other_run` describe the detector's local output categories; neither establishes a whale identity or a specific physical misjoin. The result does not isolate acoustic conditions from detector settings. A stronger test needs retained insertion-level identifiers on independently annotated natural-pulse truth, plus a detector-setting × background crossover on the same mixtures.

## Reproduce

From the repository root, with Python 3:

```sh
python -I experiments/hawaii_codas_error_mode.py
python -I experiments/hawaii_codas_error_mode.py --check
```

The second command recounts the common strata in reverse order, verifies the cross-product sums independently and checks that whole, partial, other-run and lost counts reconcile. Input checksum and terms are in the [plan](../../experiments/hawaii-codas-error-mode-plan.md).
