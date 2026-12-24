# T-1984 · Does a broken click match predict a change in vertical speed?

@loglapa with Codex · [#1984](https://github.com/DenisSergeevitch/whales2human/pull/1984) · [Frozen plan](https://github.com/loglapa/whales2human/blob/89b16bd1a3b07b224f0963609a8c5223c03ce772/experiments/paired-dive-plan.md) · [Archive search](../../experiments/paired-dive-archive.md)

**Inconclusive.** On two whales the adjustment raised mean absolute error from 22.31 to 22.51 m. No disruption could be paired with a continuation under the planned controls. On one whale all 252 forecasts were continuations. Even perfect matching cannot supply the missing contrast. Abstain on the comparison between conditions and on every listener claim.

## What was predictable?

A turn might move a beam away from one device. At each eligible pressure minute, look for a common five-mark pattern in the first of two active 30 s windows ending ten seconds before issue. If no pattern matches in the second, add 5 m to the recent average absolute change in minute displacement. Predict how far the next minute's displacement departs from the last. [The plan](../../experiments/paired-dive-plan.md) gives every cutoff. No revisions or fitting.

These are two spent Norwegian encounters, exploratory throughout. Group all views of 29–30 August 2019 (241) together and all of 5 September and any continuation (248) together. [One body](one-body.md) used the same recordings. [Train braking](../failed/train-braking.md) used 241. The [3S field report, Table 3.1](../../SOURCES.md#s164f-double-deployments) assigns two wearers on 241 and one on 248. Assume attachment throughout overlap. Uncertain attachment would weaken even the movement interpretation.

[Marques and the tag teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists marks. [Wensveen et al. S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) supplies minute pressure. A is a reference list, B the measured device. Neither establishes the emitter or a direct arrival. Without continuous waveforms, timing bounds and independent source labels we cannot resolve echoes, competing clicks, missed marks, clipping, drift or arrival before movement. A shared prey field, exposure or a turn already underway could affect both lists. A broken match need not mean silence.

## Counts and checks

Nominal exclusions are sequential. A must have a reading at or before B less than 60 s old (ages 35, 25, 0, 0 s respectively). History requires six prior B minutes and two prior A minutes. Inactive includes failed gap screens. Ambiguity counts a starts with multiple b options across both halves of fully active windows, including repeated views. No missing exact follow-up in either class at any shift.

| B | Minutes | No A | History missing | Shallow | Inactive | No first match | Ambiguous starts | Lost / continued | Occupied B dives |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|241a|1406|152|2|577|436|206|2|11 / 22|15|
|241b|1254|0|6|580|443|187|0|15 / 23|18|
|248a|612|49|2|101|334|0|15|0 / 126|9|
|248b|1466|903|6|97|334|0|15|0 / 126|9|

A dive counts separately per B. The 252 views on 248 cover only 126 times. No population interval is estimable from one date group per condition. G is prior minus adjusted absolute error averaged across complete issues, in metres. The ceiling is five times the disruption fraction. Deletions omit one occupied B dive at a time.

| Day, b shift s | Lost / total | Dives with loss / occupied | Prior → adjusted | Worse / tied / better | G | Ceiling | G after deletion |
|---|---:|---:|---:|---:|---:|---:|---:|
|241, 0|26 / 71|19 / 33|22.306 → 22.506|14 / 45 / 12|−0.200|1.831|−0.282 to −0.061|
|241, −3|5 / 16|4 / 10|8.353 → 8.955|3 / 11 / 2|−0.602|1.563|−1.220 to 0.026|
|241, +3|24 / 54|18 / 29|25.811 → 25.988|13 / 30 / 11|−0.177|2.222|−0.286 to 0.009|
|248, 0|0 / 252|0 / 18|15.491 → 15.491|0 / 252 / 0|0|0|0|
|248, −3|4 / 4|4 / 4|1.417 → 6.417|4 / 0 / 0|−5|5|−5|
|248, +3|0 / 252|0 / 18|15.059 → 15.059|0 / 252 / 0|0|0|0|

Every run has **zero eligible edges**, hence zero greedy and maximum pairs against five required across two dives. Paired residual differences are undefined. Dropping time and movement constraints gives at most 12, 2 and 8 disjoint same-dive pairs on 241 in table order and zero throughout 248. The one-body data never contain both classes under a single setting. Support takes precedence over the 1 m gain test.

| Day, shift | G adding everywhere | G rotating | G earlier minute | Removed / added / flipped vs nominal | Ambiguous starts |
|---|---:|---:|---:|---:|---:|
|241, 0|−0.773|−0.261|−0.709|0 / 0 / 0|2|
|241, −3|−0.937|−0.233|−0.938|57 / 2 / 2|0|
|241, +3|−0.722|−0.627|−0.561|18 / 1 / 0|1|
|248, 0|−0.990|0|0|0 / 0 / 0|30|
|248, −3|−5|−5|−5|248 / 0 / 4|0|
|248, +3|−0.913|0|0|12 / 12 / 0|20|

All flips were continuations becoming disruptions at −3 s. They occurred at 241a 50031.2, 241b 50056.2 and both 248 devices at 31020 and 34560 UTC seconds from first midnight. These shifts change eligibility as well as predictions. On 241a at 50151.2 the baseline predicted 6.58 m against 18.37 observed, so adding five helped fully. At 50811.2 in the same dive it predicted 14.97 against 3.68 and lost the full five.

## Why the comparison ran out of matches

Two post hoc checks explain the coverage problem. Neither changes a forecast.

On 241 there were 27 possible disruption–continuation comparisons within a measured tag’s dive, counting all combinations before allocating pairs. The 600 s limit left 13. The measured whale’s depth limit left three, its speed limit left one, and its prior variability limit left none. Applying all six constraints while dropping just one at a time left at most one comparison, when omitting the speed limit. No single omission could reach the five-pair minimum.

On 248 the two pressure grids coincide. The 252 nominal forecasts are **126 distinct times** counted in both directions. Shifting b changes which clicks enter a half-minute and whether two starts pass the lag test. The [independent replay](../../experiments/paired_dive_check.py) separates those effects.

| Where b moves 3 s earlier | Distinct times on 248 | With disruption |
|---|---:|---:|
| Neither calculation | 126 | 0 |
| Half-minute membership only | 124 | 1 |
| Lag test only | 3 | 3 |
| Both calculations | 2 | 2 |

For the lag-only check, keep window membership fixed and require the original b−a start lag to lie in [0,6) instead of [−3,3) s. Most of the lost coverage is explained by moving this boundary. A change in the apparent match can arise on a single body without a social response.

## Replay and next test

Use Python 3.12, NumPy 2.2.6 and rdata 0.11.2. Place the two original files under ROOT as in the [checksum list](../../experiments/pressure-time.sha256). The [scorer](../../experiments/paired_dive.py) verifies both before reading. rdata returns numeric UTC seconds with POSIX warnings. No manual matching.

```sh
python3 -I experiments/paired_dive.py ROOT --rows
python3 -I experiments/paired_dive_check.py ROOT
```

Issue columns are B, time, dive start, disruption indicator, target, baseline, both errors and gain. Dive lines give B, start, issues, disruptions, greedy, maximum and unrestricted within-dive pairs. Truncating both lists at the feature cutoff preserved every classification across all six runs. Recounting the two error columns reproduced each G. The separate replay using direct searches reproduced both errors and class counts for all six runs. First nominal disruptions were 241a 50151.2 and 241b 39376.2. First continuations were 38451.2 and 49936.2 respectively and 23700 on both 248 devices.

Keep the question open for new encounters with continuous paired audio synchronized to depth, independently identified callers and direct arrivals over multiple dives. Require both classes at comparable prior motion in each condition before interpreting any advantage. Preserve the same-body control.
