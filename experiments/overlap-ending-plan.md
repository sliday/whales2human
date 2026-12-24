# Plan · Does another voice's entry predict an early annotated ending?

Committed before computing the overlap-ending outcomes. Owner: `@siriusfreak`.

## Question and competing explanations

At the first click of a different local role during an ongoing coda, does the current role's coda end within two further clicks more often than at comparable moments without such an entry?

The behavioral candidate is that an incoming voice predicts the current voice yielding the floor. The stronger null is that entries occur during ordinary endings: at the same click number, elapsed time, previous pace and elapsed part of the current gap, the coda would have ended anyway. A further rival is annotation: local role labels, recorder-specific boundaries and overlapping views need not identify animals or biological cessation.

This is the inverse endpoint of PR #11, which tested a rhythm break inside a continuing train, and a different endpoint from PR #35, which tested which role spoke after an overlap. It is not a reproduction of either test. PR #20 tested whether a completed coda's final gap predicted the next speaker; here the forecast is made before the focal coda has ended.

## Previously examined material

The launch findings, W01, W03, F01–F04, the plans and aggregate PR descriptions for #11, #20, #21 and #35, source schemas and checksums were examined. No overlap-ending counts, matched pairs or outcomes for this test have been computed. The six S01 dates after 2015-03-31 remain excluded because the project marks them spent. Any result on the seven development dates is a new analysis of previously used recordings, not independent biological replication.

## Inputs and units

- S01, Sharma et al. (2024), `sperm-whale-dialogues.csv` at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Use `REC`, `Whale`, `TsTo`, `nClicks` and `ICI1` onward. No source rows are redistributed.
- Primary analysis uses one recorder per development date, selected alphabetically before scoring: `sw106a` (2014-04-16), `sw114a` (2014-04-24), `sw119a` (2014-04-29), `sw061b` (2015-03-02), `sw078a` (2015-03-19), `sw085a` (2015-03-26), and `sw090a` (2015-03-31). `REC[:6]` identifies the recorder. This prevents multiple tag views of an exchange from becoming independent observations.
- S05, Aluma et al. and the Haifa annotation team, `Haifa_annotations.csv`, SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`. After the primary rule is frozen, score one transfer check using `Recording`, `SegmentWhale`, `TfS` and the positive internal ICIs. All segments belong to one 2023-07-08 encounter; this cannot supply independent encounters or change a failed primary result into a success.

A unit is one eligible inter-click gap in one focal annotated coda. The prediction time is the first onset of a different-role coda inside that gap, or the corresponding pseudo-cue time in a control gap. Roles are local to a recording, not animal identities.

## Frozen eligibility and forecast

1. Reconstruct click times from the onset and internal ICIs. Require at least four clicks and strictly positive internal gaps. Use gaps after click `k`, where `k >= 3` and click `k+1` exists. Previous pace is the median of gaps `1` through `k-1`; elapsed time is from focal click one through click `k`.
2. An entering coda has at least three clicks, positive internal gaps and a different local role. An exposed gap contains the first such onset strictly between focal clicks `k` and `k+1`. Use only the first exposed gap in a focal coda. The cue offset is the entering onset minus focal click `k`.
3. The outcome is **early annotated ending**: focal `nClicks - k <= 2`. Thus zero further completed gaps after the current one, or one further gap, can remain; equivalently at most two clicks after click `k`. This is fixed before scoring and does not use W01's 100 ms rule.
4. A potential control is a gap after the same click number `k`, in the same recording and same focal role, with no different-role entering coda anywhere inside that gap. Its elapsed time must differ by at most 100 ms and previous pace by at most 10 ms from the exposed gap. Its full gap must last at least the exposed cue offset, so the same pseudo-cue can occur while the control coda is still ongoing. A control coda cannot have an earlier exposed gap.
5. Rank controls by `abs(elapsed difference) + 4 * abs(pace difference)`, then source row number. Take the nearest three. An exposed gap without a control abstains. Its expected ending fraction is the mean outcome of its matched controls. The primary score is the exposed early-ending fraction minus the mean of these expectations.

The all-eligible unmatched contrast is secondary. Matching is a retrospective comparison, not a claim that full future gap duration was available at prediction time. The pseudo-cue offset and all predictor-side matching quantities are fixed by the exposed cue.

## Decision, uncertainty and misses

Before seeing outcomes, a candidate association requires all of the following:

- at least 30 matched exposed gaps from at least three dates;
- an observed-minus-expected advantage of at least 0.10;
- a positive advantage after deleting each contributing date in turn;
- a one-sided exact whole-date sign-flip `p < 0.05`, using each contributing date's observed-minus-expected sum and all `2^dates` sign assignments.

If the advantage is at most zero, retain the ordinary-ending explanation and report a failed prediction. If it is positive but any candidate condition fails, call the result inconclusive rather than retuning thresholds. Report raw and matched denominators, exclusions, abstentions, per-date observed and expected values, every exposed miss, control locators and the largest-date influence. The S05 transfer is reported separately with identical rules and no threshold changes.

## Guards and independent check

- Keep all segments of an S05 recording together and never treat its 17 segments as independent encounters.
- Do not use later S01 dates, fit learned parameters or select thresholds from outcomes.
- Do not infer silence from unannotated intervals, hearing from recorder arrival, identity from a role number, or a biological stop from an annotated coda boundary.
- Check for internal zero gaps and list all exclusions. A second implementation will independently construct the exposed and matched-control sets and compare every focal source row, outcome and expectation, not merely the final aggregate.
- Run `python3 -I experiments/overlap_ending.py --dominica "$D/S01/sperm-whale-dialogues.csv" --details` for S01, then the same frozen script with `--birth "$D/S05/Haifa_annotations.csv"` for the one-encounter transfer. Exact expected output will be recorded after the first run.

## Stopping rule

Stop after the frozen primary score, the planned date and control challenges, the S05 transfer and the independent row-by-row check. A failed or underpowered test is a complete result. Do not search alternative click numbers, windows, pace tolerances or role subsets to rescue the hypothesis. Any additional analysis will be labelled post hoc and cannot promote the claim.

Post-scoring source correction: the independent check found that the plan commit had accidentally truncated the S05 checksum to 62 characters. The full 64-character value above matches `experiments/inputs.sha256`, the source ledger and the downloaded file. No eligibility, matching or decision rule changed.
