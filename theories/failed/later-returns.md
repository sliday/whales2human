# T-1898 · On later dates the other opening failed to beat a recent-history forecast

[#1898](https://github.com/DenisSergeevitch/whales2human/pull/1898) · [First plan commit](https://github.com/weals-theater/whales2human/blob/23a163fce8ff4a4c4bbb1d0a58a452ef853e128a/experiments/later-returns/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [fixed plan](../../experiments/later-returns/plan.md) · [original #1887](https://github.com/DenisSergeevitch/whales2human/pull/1887)

**The forecast missed its transfer criterion.** Giving one quarter of the weight to a different role helped against a simple average. Giving that weight to the returning role's own latest opening did slightly better. The extra error was tiny, but the plan required a reduction of at least 5% against **both** rivals. We retire this prediction on the later sample. The earlier measurements stand.

## Prediction and results

For gaps x and y between the first three clicks, predict unevenness, the absolute gap difference divided by the sum. The history H is the mean unevenness in the last two openings by B. After an intervening A, U replaces one quarter of H with A's unevenness and R replaces the same quarter with the latest B value. Predict only the first listed B within five seconds after A click three. All three forecasts see the same starts. Lower mean absolute error is better. Average within date then across dates with a score.

| Date and recorder | Rows | Issued | Scored | History H | With A, U | Recent B, R | Shifted cues |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 sw091b | 130 | 10 | 9 | .032672 | .029698 | .032777 | .029402 |
| 2015-04-07 sw097a | 44 | 1 | 0 | — | — | — | — |
| 2015-04-10 sw100b | 173 | 11 | 10 | .026622 | .028418 | .026284 | .033204 |
| 2016-04-24 sw115b | 45 | 4 | 3 | .034237 | .029568 | .031118 | .046516 |
| 2016-05-12 sw133b | 158 | 6 | 5 | .062018 | .047475 | .047634 | .049599 |
| 2016-05-13 sw134a | 42 | 4 | 3 | .014780 | .019268 | .016383 | .019426 |
| **S01 primary** | **592** | **36** | **30** | **.034066** | **.030885** | **.030839** | **.035629** |

Five forecasts lacked a listed return in time and one had a tied start or invalid prefix. None was replaced. U lost 9 of 30 to H and 13 of 30 to R. Deleting one scored date at a time yielded reductions of 1.25% to 13.11% against H and −2.73% to 1.93% against R. U beat the mean loss over all within-date cue rotations by .004744, positive on every date deletion. This control allows generic smoothing. It does not establish that the cue adds information beyond recent history. Rotation may break local context.

## Recorder choice and nearby dates

Suffixes select one recorder each for 1 April, 10 April and 12 May, in that order. The other three dates are fixed. Positive values favor U.

| Views | Returns | Gain over H | Gain over R |
| --- | ---: | ---: | ---: |
| aaa | 17 | −7.10% | −11.66% |
| aab | 20 | −11.48% | −28.35% |
| aba | 26 | −2.09% | −4.31% |
| abb | 29 | −5.32% | −17.04% |
| baa | 18 | 6.91% | 3.58% |
| bab | 21 | 4.69% | −9.06% |
| bba | 27 | 10.77% | 9.39% |
| bbb, primary | 30 | 9.34% | −0.15% |

Only the preselected panel reached 30. Excluding 1 April, adjacent to the original sample, leaves 21 returns and gains of 9.39% and −2.73%. Combining the remaining nearby dates into three groups as planned gives 7.96% and −2.18%. Different tags may capture different excerpts, animals or propagation paths. The views cannot be counted as replications.

## Two separate releases

* On [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a, 12 April 2016, 134 rows gave seven forecasts and four returns. H, U and R errors were .018635, .014073 and .027029. Adding that date to S01 gives **10.83% and 7.02%** over 34 returns on six contributing dates. Removing this one date restores the primary loss to R, so the combined sensitivity also fails the deletion rule.
* On [S04](../../SOURCES.md#s04-may-recordings) only the focal role could return in the main screen. On 20 May 2018 five of eight forecasts scored and on 23 May three of three. With only these two dates, H, U and R errors were .025051, .042665 and .025481. Restoring both disputed sheets gave 13 of 17 and errors .027588, .040358 and .026965. Allowing the pooled outside role to return on screened cuts gave 21 of 26 and errors .042433, .053942 and .040497. No May calculation met the sample minimum. Several cuts can share a recording.

## Limits and reproduction

The [S01](../../SOURCES.md#s01-dominica-dialogues) dates follow those in #1887. Other project analyses already used these recordings. Adjacent days and related dates can share whales. Identity, a direct acoustic path and reception by B are unknown. Roles and events come from retrospective annotations. Absence can reflect missing marks, especially near the surface. [The Hawaii check](https://github.com/DenisSergeevitch/whales2human/pull/1905) uses a separate direction proxy. A useful next test needs new, localized encounters with enough returns per date to separate the two controls.

Sharma et al. (2024), Assayag et al. (2026), Gubnitsky et al. (2025), Dominica Sperm Whale Project and Project CETI. Input versions and permissions in the plan. No source data copied into the repository. The [plan](../../experiments/later-returns/plan.md) lists file paths, credits and digests. The second implementation uses rational timestamps, indexes occurrences of each role and enumerates rotations. With `--cases`, both programs recovered identical sorted row references across 87 scored instances including repeated sensitivity cases. No data-dependent change was made. Run with Python 3 and xlrd from the repository root.

```sh
python3 -I experiments/later-returns/run.py "$D"
python3 -I experiments/later-returns/check.py "$D"
```
