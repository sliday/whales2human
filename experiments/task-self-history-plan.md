# T-1533 Map Task self-history rival (exploratory plan)

Owner: @SeiOkami, with OpenAI Codex. This is a planned exploratory reanalysis of the already-used human positive control in [T-1533](../theories/failed/content-test.md), not a new confirmation or whale test.

## Question and distinction

Does the last symbol spoken by A improve prediction of B's next symbol after B's own eight most recent runs are known? T-1533's frozen model accounts for B's last two symbols, one earlier A symbol, pauses and date/side, then removes copying and B's usual next-symbol direction. A longer self-history could still make A's symbol appear predictive. The self-history rival predicts no out-of-participant-group gain from A once B's own run history is included; uptake predicts a positive gain that remains across held-out participant groups.

The closest result is [#1533](https://github.com/DenisSergeevitch/whales2human/pull/1533): among 897-pair samples from held-out Map Task groups the frozen test found people in 97% and strangers in 3%, while reused whale comparisons were S19A *p* = .222 and S04 *p* = .114. #1533's groups and outcomes are spent. #1989's recurrence baseline, #2010's task-role direction check and #2045's map/split comparison are related, but none compares A's cue against a participant-disjoint model of B's eight-run history. The present analysis is about the specificity of the human positive-control statistic only.

## Data and scope

Use only the private read-only HCRC Map Task NXT annotations v2.2 archive listed as S1533M in [SOURCES.md](../SOURCES.md#s1533m-map-task-dialogues), SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`, CC BY-SA 4.0. It contains 128 dialogues grouped by participant group. All groups were already used by #1533 and the related reanalyses; this is not independent human replication. Do not publish or print raw text, words, transcript rows, speaker names, source files or audio. Publish aggregate counts and scores only.

A run is a same-speaker word sequence separated from the prior word by at least 0.5 s, using the #1533 parsing rules. Its symbol is its first word, treated only as a category label. A directed opportunity is B's run when it starts within 30 s of B's preceding run ending and at least one A run ended strictly between those two B runs; the cue is the latest such A run. Include both directions. Group all dialogues from a participant group in one fold.

## Frozen comparison

Use 16 leave-one-participant-group-out folds. For each fold, choose the nine most frequent first-word labels in the other 15 groups; ties go by Unicode codepoint order, and every other label maps to a tenth `other` category. Fit models on all eligible events in those 15 groups and evaluate once on eligible events in the omitted group. Use one-hot target labels and unscaled one-hot categorical features; append the same two log-gap covariates `log(gap_seconds + 0.05)` and a one-hot speaker-side indicator in all models. Ridge penalty is exactly 1; solve `(X'X + I)^−1 X'Y`; do not tune or select features from held-out outcomes.

Compare three nested models on identical test events:

1. **Short self-history:** one-hot B symbols at lags 1 and 2, the latest A symbol that ended before B's preceding run, both log gaps, and speaker side.
2. **Long self-history:** replace B lags 1–2 with one-hot B symbols at lags 1–8; retain all other short-model features.
3. **Long self-history + cue:** add the one-hot category of the latest A run heard between B's preceding and target runs to model 2.

Score each target using mean squared error across the ten predicted category coordinates. For each held-out group report event count and group-mean loss for each model. The primary estimate is the equal-weight mean across groups of `loss(long self-history) - loss(long self-history + cue)`; positive values favor incremental partner-cue information. Also report `loss(short self-history) - loss(long self-history)` to show the value of the added self-history. Do not report pair-level uncertainty as if events were independent.

Uncertainty: compute a two-sided exact sign-flip test of the 16 group-level primary differences (all 65,536 sign assignments) and a 95% percentile cluster bootstrap interval from 100,000 resamples of the 16 groups with replacement, RNG seed 1533084. A positive incremental cue result requires an equal-weight mean above zero, exact *p* ≤ .05 and bootstrap lower bound above zero. Otherwise the cue increment does not survive this rival. Report the complete 16 group differences and never discard a group or change the rule after seeing results. This is exploratory because the archive and groups are spent.

## Reproduction and independent recount

After coordinator clearance of a real Draft, implement the frozen comparison in `experiments/task_self_history.py` and a separate checker in `experiments/task_self_history_check.py`. Command: `python -I experiments/task_self_history.py --archive "$MAPTASK_ZIP" --folds 16 --bootstrap 100000 --seed 1533084`; independent command: `python -I experiments/task_self_history_check.py --scores experiments/task-self-history-fold-scores.csv --archive "$MAPTASK_ZIP"`. The checker must independently recount group and eligible-event totals from source locators without displaying text, verify one-fold-per-group and feature-lag availability, then recompute all fold loss summaries, exact sign-flip *p* and bootstrap interval from the aggregate fold-score file. Keep the score file aggregate-only; no model predictions or word labels. Report any disagreement and stop without interpretation until reconciled.

Failure or ambiguity includes a nonpositive or group-unstable cue increment, fewer than 16 nonempty folds, any fold lacking enough training categories to form all ten output classes, or any inability to make the independent recount without exposing source text. No claim about whale meaning, listener response, causal uptake or biological replication follows from this human-only reanalysis.

## Dated result note

**2026-12-23, after verified Draft #2064.** Frozen score completed once: 16 participant-group folds, 14,003 opportunities. Equal-group mean squared error was 0.076132 for B's last two labels, 0.075842 for B's last eight, and 0.075397 for the last eight plus A's latest heard label. The incremental cue gain was 0.000445, positive in 14/16 groups; exact sign-flip *p* = 0.000519; 95% group-bootstrap interval [0.000262, 0.000628]. The checker independently recounted all 16 groups, 128 dialogues, eligible opportunities, eight-run-history availability and earlier-A availability, then refit all three ridge models by augmented least squares; the largest fold-loss difference from the primary normal-equation solve was 2.78 × 10⁻¹⁷. It also matched the aggregate exact *p* and interval. This reanalysis does not identify semantic uptake, rule out shared task phase or the role asymmetry reported in #2010, and does not alter the whale result or its next step. Reproduce with the two commands above using `$MAPTASK_ZIP` set to the pinned archive.

### Recount clarification in review

- **Coverage.** The parser retains files with at least 20 runs. Of 256 speaker-side files from 128 dialogues, 255 pass. The one remaining follower file has 18 runs. A dialogue supplies directed opportunities only when both sides pass, so 127 dialogues supply events. The passing side of the incomplete dialogue can still contribute first-word counts to the training vocabulary. Lifting the file cutoff adds 27 opportunities from that dialogue, all in zero-based fold 15 (652 to 679), taking the total from 14,003 to 14,030. This recount changed only the cutoff and kept the scoring rules fixed.
- **Time boundaries.** Write `s` for the target B run's start and `e` for the preceding B run's end. The scorer requires `0 < s − e ≤ 30` seconds and selects the latest A end strictly in `(e, s)` as the current cue. Older A is the latest A run ending **at or before** `e`. The two gaps are `s − e` and `s − current_A.end`. Missing history is an all-zero category block.
- **Loss.** Fit ridge with penalty 1 on the sum of squared training residuals across all ten target coordinates, without a separate intercept. For each held-out event, average the squared residuals over all ten raw, unclipped prediction coordinates, then average those event losses within the held-out group. The reported loss weights the 16 group losses equally. The primary cue gain subtracts the long-plus-cue loss from the long-history loss on identical events.
- **Boundary sensitivity.** Rerunning with older A required to end strictly before the **start** of B's preceding run gives 14,003 events and mean losses 0.076128602, 0.075836052 and 0.075391183. The cue gain is 0.000444869 (14/16 positive, exact *p* = 0.000488281). The primary's mean short-model loss is 0.076132042, a difference of about 3.4 × 10⁻⁶ from this alternate boundary. Replaying the primary and independent refit under the same end boundary agrees within 7 × 10⁻¹⁷ on the review rerun.
