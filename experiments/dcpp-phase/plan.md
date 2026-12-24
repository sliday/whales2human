# Can a 75-second recorder cycle explain the loss on adding the louder train?

2026-12-23 · @zelibobi4 with OpenAI Codex · exploratory audit

Closest is @meowfield's [#1425](https://github.com/DenisSergeevitch/whales2human/pull/1425) on exactly the same three DCPP-C files (December 11, 12 and 14, 2012), where a loss confined to decisions touching [@antonakulov's reported burst phase](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739) and absent outside it would favor a local recorder artifact over a more general failure of the added predictor.

I read the parent results (37, 134, 13 decisions and −8.58% relative skill), code, input layout and issue before planning. The comment sampled December 9 and 11. Extending its phase to December 12 and 14 is a hypothesis. This is a new sensitivity test on spent dates. No reservation. The three dates share a deployment. Neither the independent site requirement nor the five-date requirement of #1425 is met.

## Observations and comparison

Use only @meowfield's [bins](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-bins.tsv), [rows](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-rows.tsv) and [line 32 sensitivity](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-posthoc-l32-rows.tsv) at 81557bd2533e356b49079a8c81505ce2ffdad3e1. No waveform scores. We checked access and a partial file transfer before this plan. No peak or phase results inspected. The data unit here is a decision in the published subset. Keep the three original dates fixed, EVAL DCPP-C segment 0 with echo_veto_6 = 0, A_to_B only. Exclude every other site, date, segment and direction. Keep the UTC files starting at 16:18:45, 00:26:15 and 07:46:15 respectively, 2,250 s each, single-channel 200 kHz. No inference about unobserved follow-up or other candidates.

Follow the parent [plan](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-plan.md) and [v2 implementation](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15_pace_coupling_v2.py). A is the louder amplitude class, B the quieter. These could be different paths from one whale. Use supplied r, the median natural log of consecutive same-class intervals of 0.25–2 s starting in a nonoverlapping ten-second bin, minimum three intervals. Bins start at segment start. Do not reassign any clicks. For k from 2 through the final full bin retain exactly finite A[k−2:k] and B[k−2:k+1] (upper limits exclusive). At nominal bin k start, predict B[k]−B[k−1] from B[k−1] and B[k−1]−B[k−2], adding A[k−1]−A[k−2]. The conditional target is a change in quiet-train spacing in the next ten seconds. An interval can end up to two seconds inside the next bin and the loudness split uses the full file. This is a retrospective score. No biological order or listener is assigned.

Fit ridge separately leaving each whole UTC date out. Weight training rows equally, center features and target on training rows, divide each feature by its population SD (replace values below 1e−12 by 1), unpenalized intercept and unit penalty on the sum of squared residuals. Define row gain as baseline squared error minus augmented squared error. Average within held date, then equally across dates. Divide gain by baseline MSE for relative skill. Stop on failure to match counts or published MSEs within 0.000001. Cross-check with a separate solver on published rows.

## Attempt to disprove the phase explanation

Freeze these original predictions. A row is exposed if its three-bin span [t−20,t+10) overlaps any [3.8+75j,5.0+75j) in file seconds, t = segment start + 10k, integer j. Require positive overlap. This conservative deletion removes entire bins around a putative burst. A true peak is not guaranteed. Compare the gain outside and inside the mask by date. Main statistic D is the equal-date mean of outside minus inside gain. The hypothesis that direct exposure accounts for the deficit requires all of

- outside gain at least zero overall,
- positive outside-minus-inside difference on at least two dates,
- D strictly greater than for every common offset 5,10,…,70 seconds added to the mask. These 15 phases exhaust distinct placements on the original bin grid.

Failure of any condition rejects this specific explanation. If any stratum is empty for the planned phase comparisons, show available contrasts and leave the rank test inconclusive. Report rank including ties, the full range over leaving out one date from D, and the fraction at least as large among 15³ independently offset date combinations. Phase ranks are diagnostics, not calibrated significance tests. A single cyclic mechanism or autocorrelation can link the dates.

## Challenges, never replacement gates

1. Refit after masking in both train and test for each phase. Show all counts including dates below the parent's ten-row minimum. Report the three-date diagnostic if all have at least one row. Also apply the ten-row rule before fitting, abstaining with fewer than two dates. Drop each date in turn and refit the other two for the unmasked and nominally masked comparison, allowing one row per date for this diagnostic.
2. Repeat fixed predictions and phase contrasts from the parent's alternative corrected line 32 A_to_B table using the absolute file time t_bin_s, including the 605 s segment offset on December 12. Do not pool the two readings. The annotation is uncertain.
3. Guard against the two-second interval overrun by leaving a full ten-second gap after the predictors. Predict B[k]−B[k−1] from B[k−2], B[k−2]−B[k−3] and optionally A[k−2]−A[k−3]. Require both original and delayed rows finite. Compare both on these same rows and again excluding all four-bin spans [t−30,t+10) touching the reported phase. Use the same three-date diagnostic. This cannot remove whole-file classification or physical echoes.

Report absolute score differences, a counterexample and missing data. A local mask cannot detect global changes to the amplitude threshold, missing peaks or propagation. A raw-signal reassignment and an independent path or tag would be needed to test an animal response.
