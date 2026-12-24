# T-1765 follow-up · Does first-50-second yield predict later accepted codas?

@SeiOkami with Codex · exploratory reanalysis of published outcomes · corrected plan, 23 December 2026

## Question and scope

Across all 40 selected one-hour files, does the count of machine-found coda/run candidates in the first 50 seconds predict the rate of later two-judge-accepted table codas? This tests whether the reported localized concentration can be predicted by the screen that selected hours for full review, using later intervals with equal recording time. The earlier proposed contrast of the three already-reported high hours against selected controls is withdrawn: because those hours were named from the accepted-call outcomes, they cannot be a non-circular primary comparison. This analysis is exploratory because all outcomes were previously published. It applies only to the 40 selected hours and does not estimate a rate for the other 3,024 hours or establish biological replication.

## Records and provenance

Use only checked-in derived CSVs from T-1765 and its second look: `gulf-codas-hours.csv` (selected hour and encounter), `gulf-codas-minutes.csv` (first-50-second screen counts), `gulf-codas.csv` (machine-call rows), and `gulf-codas-second.csv` (existing second-look card labels). SHA-256 at plan time: hours `d29ba21d5b6f6b3b6d1149b8a6410cffc5d43ebfd46f610082bfba98ccf81ceb`; minutes `612fe3855668568b975c173121de5dbf33269713aaf9cedfc81974548482db72`; calls `de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d`; cards `dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e`. The underlying source is SRHGOM (BOEM, Cornell and WHOI via NOAA/NCEI); its ledger entry records NCEI citation, distribution and liability terms. No audio or location data will be copied or used.

## Frozen variables and comparison

Use all selected hours, with no hour-level exclusions. For each hour, exposure is the common 3,550 seconds from elapsed second 50 inclusive to second 3,600 exclusive. Screen yield is `coda + run` in `gulf-codas-minutes.csv` for that hour (first 50 seconds only). The outcome is the count of later accepted codas: second-look cards with `what` in `{loud,both,run}` and `yes == 2`, matched to a `gulf-codas.csv` row by exact hour, start rounded to four decimals and click count, with matched row `kind == coda` and start at least 50 and below 3,600. Use the established `gulf_codas_second.py` matching key. Exclude ambiguous, singly accepted, hidden and sham cards.

The independent unit is the T-1765 encounter, not the file or card. Sum later accepted codas across an encounter's files and divide by its number of selected hours to obtain its later accepted-coda rate per 3,550-second hour. Average the first-50-second coda/run screen counts across the same encounter's files for its screen-yield predictor. The CSVs contain 40 files in 36 encounters; four encounters have two selected hours. Thus screen and later outcomes never use the same seconds, and each encounter contributes one predictor and one response. Days-apart encounters may still involve the same whales.

For each of 36 leave-one-encounter-out folds, fit ordinary least squares with intercept to the other 35 encounter rates, predicting rate from the mean screen yield per hour. Also predict the held encounter with the mean rate of the other 35 encounters. Clamp either predicted rate below zero to zero. Calculate mean squared prediction error across the 36 held encounters for each model, weighting each encounter equally. Report all 36 encounter-level screen yields, observed rates and predictions, plus both MSEs and their difference `MSE_screen - MSE_mean`.

## Decision rule and limits

The screen-yield model predicts later accepted-coda rates better on this selected sample only if its leave-one-encounter-out MSE is strictly below the leave-one-out mean-rate MSE. A tie or larger MSE fails this predictive-control criterion. This is a descriptive comparison without a significance claim. A lower MSE would show that initial candidate yield predicts some later accepted-call concentration; it would not show that all local bursts are a sampling artifact. A higher MSE would not show that concentration is biological. Human labels cover a loud, threshold-selected subset, candidate quality may vary, and dates may share animals. The first-50-second screen selected the files; no full-hour labels exist for unselected files.

Exact replay command after implementing the independent counter: `python -I experiments/gulf_coda_screen_control.py`.

**Pre-score input correction, 23 December 2026.** The second-look card CSV SHA-256 was transcribed incorrectly above. The verified digest is `dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e`; the other three digests are unchanged. The first run stopped at this hash check before reading outcomes.
