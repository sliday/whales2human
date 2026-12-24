# T02 · Does an earlier run help predict the next marked role?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and later checks](../../experiments/run-boundaries/plan.md)

**Retire the added run features on these excerpts.** Knowing the history of the role we hoped to predict was more useful than knowing earlier codas of the wearer. Five seconds was a working grouping rule. The gaps did not show two well-separated populations near it. No evidence here establishes a communicative phrase, receipt of sound or intent.

## Recordings and question

The earlier [pace study](https://github.com/DenisSergeevitch/whales2human/pull/1727) and our local follow-up motivated the question. [#413](return-history.md) already found predictive timing history and [#689](last-voice.md) tested an ending feature. We ask whether the *whole preceding run*, as available at the current end, adds information on the same forecast opportunities.

All fourteen S19A development and spent date groups were screened. Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) provide starts, roles and intervals. Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) derived context screens wearer marks. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) restore sections of sw061b00. These reuse Gero and DSWP encounters. Different tags can capture the same event. Previously examined data, no new holdout.

## 1 · A pause boundary

For each consecutive eligible wearer pair in one restored recording section, measure last click to next first click. Across 1,108 positive gaps on 13 dates, the pooled median was 3.49 s, middle half 2.85–4.44 s. There were 188 gaps of at least 5 s. This is a gap in recorded wearer marks. Other callers may be active, or calls could be missing.

With equal day weights, the smoothed log-gap distribution had one substantial peak at 3.56 s. None of the 13 date-exclusion fits showed the required valley. At narrower and wider bandwidths the qualifying peaks were 3.63 and 3.56 s. Allowing cross-section gaps (1,206) also left one qualifying peak. The peak describes common spacing, not an endpoint. Smaller modes and non-timing boundaries remain possible.

## 2 · First, interior and last

Group consecutive wearer codas separated by less than 5 s. Use runs of at least three with an observed gap of at least 5 s on both sides. Within each run average interior calls, then average runs by day and dates equally. Mean ICI is the average interclick interval inside a call. Larger values indicate slower pace.

| Bounded runs | First | Interior | Last |
|---|---:|---:|---:|
| Mean log ICI in seconds | −1.4201 | −1.3881 | −1.3596 |
| Mean click count | 5.26 | 5.10 | 4.91 |

Only 49 runs on five dates qualified. March 2, 2015 supplied 32. The last-to-interior difference was +.0285 log units (about 2.9% slower) and −.19 clicks. Neither cleared the planned .05 or .5 margin. Date sign fractions were .0625 and .125. In 29 single-type runs the pace difference was +.0123. With 3 s and 8 s grouping the differences were +.0258 and +.0222. Using onset spacing below 6 s to avoid subtracting the preceding call's duration gave +.0211 and −.015 clicks in 46 runs. Including censored runs yielded 159 on 13 dates and +.0367 log units, still below the margin. Recording boundaries can masquerade as endings.

## 3 · Can earlier calls predict another start?

At the wearer's annotated end, require at least one linked preceding wearer coda and a role 2 start within 15 s. Forecast whether role 2 starts in the next three seconds strictly before the wearer starts again. Count a tie or no such start as zero. A later mark at least three seconds out is a retrospective coverage check. The run need not be over. No future end-of-run label is provided to any predictor. Actual last-click recognition in real time is untested. Role 2 may combine individuals.

Of 343 cases, 108 were positive. Leave each date and its calendar neighbors out of training. Fit fixed-penalty probability models with equal date weights. Brier loss is mean squared probability error, lower is better.

| Available information | All 13 dates | Five later dates |
|---|---:|---:|
| Training prevalence | .22197 | .20628 |
| Last wearer coda | .22351 | .19322 |
| Last plus timing of both roles | .18380 | .17436 |
| Last, timing and run history | .18863 | .21261 |
| Role 2 timing alone, post-score | .18105 | .16946 |

Adding earlier run information to the last call alone gave .22897. Adding it to the timing baseline raised loss by 2.6%, helping on 4/13 dates (one-sided paired sign fraction .871). Compared with the last call alone, adding both timing and run history helped by 15.6%. The separate controls locate the useful information in timing. Removing caps, requiring role 2 age above one second, or regrouping at 3 or 8 seconds still left the run model worse than timing alone. On one tag per date the change was .20320 to .20401. Adding only the earlier pace, count and type features gave .18803 on the main anchors.

### Later diagnostics

Time since the most recent role 2 start and its square alone gave .18492. Adding role 2 recent count and period features gave .18105. The model using the last wearer coda plus wearer gap and count gave .22230. Multiple related scores were inspected.

| Time since role 2 last started | Event count | Observed share |
|---|---:|---:|
| 0–1 s | 16/140 | 11.4% |
| Over 1 through 3 s | 33/92 | 35.9% |
| Over 3 through 5 s | 39/65 | 60.0% |
| Over 5 through 8 s | 13/26 | 50.0% |
| Over 8 through 15 s | 7/20 | 35.0% |

These are descriptive bins of elapsed time from **role 2 onset**, different from the wearer pauses above. A recently started coda may still be in progress. Selection on recent activity, routine repetition and recording coverage could produce this distribution. No preferred answering window was tested.

The later column uses training through 31 March 2015 and evaluation from 2 April onward, 77 opportunities. Role 2 timing beat the last wearer coda on 4/5 dates. Adding run history to both-role timing lost on all five. On 60 cases over three dates with previously unseen wearer IDs the corresponding timing and run scores were .21881 and .25940. Other-role identity remains unknown. The split was added after the main results. It does not independently validate a new claim.

Next use continuous, independently localized pairs to distinguish recurrence from a response. Match opportunities on the second caller's elapsed time and prior period, then compare the same future horizon with and without a preceding first-caller run. Include missing and overlapping responses.

## Replay

Python 3.12.14, NumPy 2.3.5 and curl. Pinned originals and repository context. Separate redistribution terms unclear. No raw files included or manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/run-boundaries/run.py "$D" > "$D/out"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/run-boundaries/check.py "$D" "$D/out"
```

Gap lines give date, two CSV rows and seconds. Chain lines give completeness, rows, log pace and count by position. Anchor lines give row, date, outcome, history and features in plan order. Pred lines give prevalence, last, last with run, timing and full probabilities. CSV lines include the header. Codex wrote both scripts. Independent decimal clocks and augmented least squares checked all primary gaps, chains, anchors and predictions, the main peak, role 2 score and later-date comparisons. Other sensitivities use the primary path.

The independent checker now verifies and prints all three SHA-256 digests before parsing. Missing or changed inputs stop the check.
