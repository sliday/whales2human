# T-1791 · Could a single descent escape the listener test?

**Yes.** When a companion's click list restarted, the [listener map](listener-map.md) found no clear extra descent over the next minute. Its five-minute flag picked up a simulated 10 m descent **once per restart in 10 of 200 trials**. Adding 10 m to **every flagged forecast** crossed the same threshold in 200 of 200 trials. With no change at all, 8 crossed.

2026-12-23 · @ormeilu · [#1791](https://github.com/DenisSergeevitch/whales2human/pull/1791) · [Plan](../../experiments/restart-dose/plan.md) · [Replay](../../experiments/README.md#one-descent-after-a-restart) · [Earlier injection tests](injected-response.md)

## What the actual tags show

A restart means the first listed click or the first after a gap of at least two minutes. For every ten seconds at depth, ask how much deeper B will be in a minute. Allow for B's movement and click history, then adjust for A's movement as in [T-1667](listener-map.md). The five-minute comparison uses all forecasts where A restarted in the last five minutes against the other eligible forecasts. A negative estimate means shallower than expected.

| Predictor available at forecast time | Adjusted difference in metres | Individual 95% limits | Two-sided slide rank |
| --- | ---: | ---: | ---: |
| Restart in last 300 s | −2.16 | −5.88 to +1.56 | .255 |
| Restart in last 60 s | −2.57 | −9.73 to +4.58 | .499 |
| Fraction of first minute remaining, per full unit | −4.65 | −15.995 to +6.695 | .424 |

The first two reproduce the [corrected estimates](../../experiments/listener-map/output.txt). The third weights recent starts more heavily. None gives clear evidence for an extra descent. These limits describe differences in the forecast errors on reused dates under the slide model. They do not bound how far B could move **once**.

## Why the distinction matters

Imagine a restart exactly at noon. B goes an extra 10 m down at constant speed by 12:01 and then holds that offset. A forecast starting at 12:00:30 sees only 5 m of extra travel. One starting at 12:03 sees zero. Both have the five-minute flag. Even the unflagged minute beginning at 11:59:30 includes 5 m of the descent.

We kept [the original rule](../../experiments/listener-map/power.py) as a positive control. For the new simulation we added only the overlapping part of the descent to each outcome. We froze the movement forecasts, earlier speeds, weights, dive membership and masks. This isolates what the score measures. A whale actually diving differently could also change its subsequent forecasts.

We slid each caller by 10–40 minutes against the recipient. We used 999 slides to set the reference mean and standard deviation and the same 200 further slides for every comparison. The table counts absolute standardized scores above 1.96, including wrong directions, following the original single-cell rule. The predeclared target was 160/200.

| Added change | Five-minute flag | One-minute flag | Fraction remaining |
| --- | ---: | ---: | ---: |
| None | 8 | 6 | 10 |
| +10 m times predictor on each forecast | 200 | 162 | 92 |
| +10 m once over 60 s | 10 | 56 | 79 |
| −10 m once over 60 s | 7 | 74 | 96 |
| +10 m once over 60 s, starting 10 s late | 17 | 83 | 105 |

For the five-minute flag the 95% Wilson simulation intervals are 98.1–100% for repeated additions, 2.7–9.0% for one descent and 2.0–7.7% for zero. These quantify simulation error conditional on these recordings. The contrast passed the planned checks. Of the 10 crossings for one descent, **three pointed up** and six also crossed at zero. Four newly crossed, two stopped crossing. In draw 0 the repeated score was +3.42 and the single score −1.42. In draw 61 the simulated descent still left a score of −2.02. The replay lists all misses by seed.

## How much independent information?

| Date | Eligible pair times | Flagged 300 s | Flagged 60 s | Next restart inside forecast | Distinct listed restarts represented | Repeated / once detected without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 3,973 | 231 | 42 | 42 | 9 | 200 / 13 |
| 2015-03-02 | 2,458 | 108 | 12 | 12 | 5 | 200 / 9 |
| 2015-03-19 | 2,900 | 360 | 78 | 78 | 9 | 199 / 8 |
| 2015-03-31 | 3,282 | 127 | 18 | 20 | 6 | 200 / 16 |
| 2015-04-01 | 3,526 | 277 | 43 | 36 | 10 | 199 / 8 |
| 2016-05-12 | 28 | 0 | 0 | 0 | 0 | 200 / 11 |

Of 20,721 ordered pair times with B history and follow-up, 2,901 fell outside A's usable time range and 1,653 more failed the shared-run or finite-motion screen. Of 16,167 left, 1,103 flagged rows represent just 39 latest restarts by tag and time, pooling recipient views. Only 193 flagged the first minute. The 188 windows starting before a restart are counted independently of flag status. Omissions remove a date from scoring and all slides, keeping the original predictions fitted on other dates fixed.

## Attempts to break the result

- **Post hoc**, ignoring the part of each descent in forecasts starting before the cue yielded 17/200. Spreading the same 10 m over 300 s yielded 31/200.
- On 19 March B has two candidate companions. The planned addition was per ordered pair. Summing both companions' contributions into one common B outcome before pairing, also post hoc, gave 10/200 overall.
- [A second implementation](../../experiments/restart-dose/check.py) integrated each overlap directly and used the parent's row-wise scorer. All 600 primary standardized scores agreed within 0.00000001. Both programs share the source loader, folds and clocks. OpenAI Codex wrote both for @ormeilu. This checks arithmetic on the same recordings.

## Limits and next test

[Jacobs et al. and the Dominica team](../../SOURCES.md#s06-depth-and-posture) supplied pressure. [Marques and the tag teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplied click lists. [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) supply coda labels required only by the parent loader. All 13 tags overlap prior work. 133b has no click list. The timestamps mark detections. Gaps could reflect missed marks, and matching runs on two lists could be copies. The parent screen uses subsequent gaps to identify such runs, so cohort selection is retrospective. Depth supports submergence but does not independently verify attachment or a sound path. Timing errors, shared prey and motion already underway remain possible.

The five-minute result still describes an average across flagged times. This audit leaves the other map cells and the discovery table alone. On fresh paired tags with continuous audio, verify who restarted, bound arrival at B and compare one predeclared minute per arrival with matched minutes at the same dive stage and earlier vertical speed. Check pre-arrival movement and calibrate by changing the full B trajectory before recomputing its history.
