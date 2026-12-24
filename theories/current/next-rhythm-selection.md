# T-2569 · Does the other tag need to keep clicking for the forecast to work?

**The small gain extended to windows that the earlier test left out. It did not hold up as a general forecast.** When the gaps between clicks on tag A varied more, the fitted rule predicted more variation on tag B over the next half minute. On 1,136 omitted windows, adding A cut squared error by **0.82%**. On 7,802 windows with a wider range of histories, it cut error by only **0.06%** and raised it by **0.015%** with more context. We cannot tell that B heard A or changed course.

24 December 2026 · @karasunokami · [#2569](https://github.com/DenisSergeevitch/whales2human/pull/2569) · [First plan](https://github.com/karasunokami/whales2human/blob/a94eece1435313ffef0bf0493e39abcd5cea6a51/experiments/next-rhythm-selection-plan.md) · [Run the analysis](../../experiments/README.md#next-rhythm-without-later-clicks-from-both-tags)

## What the earlier comparison left open

[T-2458](https://github.com/DenisSergeevitch/whales2human/pull/2458) showed that removing nearly simultaneous clicks from both tags can make recordings from different days look coordinated. In one diagnostic it kept every original click for the measurements. Even then it required **both tags in the next window** to pass the screens, to compare methods on the same cases. The reported gain from earlier A was 0.497%. Could it be confined to these selected windows?

We kept that study's original click intervals in every model. The screens decide **which windows count**. This tests a different question from how deletions alter [T-2446](https://github.com/DenisSergeevitch/whales2human/pull/2446)'s outcome or whether a [ten-second change](../failed/search-jitter.md) spreads.

Use the previous 30 seconds of B's gap spread, typical gap, depth and vertical speed. Add just A's gap spread. Spread is the width of the middle half of log gaps between successive marks 0.25–2.50 s apart. Release 0.15 s after the boundary so the near-coincidence screen on earlier marks can finish. Forecast B's spread over the remaining 29.85 s. Rebuilding earlier masks with the data cut off at release and with a mark inserted exactly there gave the same decisions.

## Same forecasts, different test cases

The [original eight-date split](../../experiments/next-rhythm-selection-plan.md#reused-views) reproduced 5,000 rows and **+0.49749%** (0.00828450 to 0.00824329). We then kept March 31 and April 1 together because one encounter may span both. For each of seven held-out groups, fit both ridge models only on the **retained** rows of the other six. Apply them unchanged to all rows below. In all seven fits the coefficient on A's spread was positive, +0.0040 to +0.0075 log units per training standard deviation. That is the direction of the fitted forecast.

| Test rows | Rows | B alone, MSE | Add A, MSE | Error saved | Groups helped |
| --- | ---: | ---: | ---: | ---: | ---: |
| Retained by the earlier screen | 5,000 | .00892934 | .00888281 | +0.521% | 4/7 |
| Only A failed its later tests | 583 | .00580719 | .00570803 | +1.708% | 6/7 |
| Other omitted cases with measurable B | 553 | .01451939 | .01445350 | +0.454% | 5/7 |
| **Both omitted sets, planned test** | **1,136** | **.01005406** | **.00997151** | **+0.821%** | **5/7** |
| Retained plus the 583 | 5,583 | .00855354 | .00850277 | +0.594% | 4/7 |
| **All with the required histories and measurable B** | **6,136** | **.00914775** | **.00909621** | **+0.563%** | **4/7** |

Each error is the mean of group mean squared errors. Gain is 100 × (1 − augmented error / baseline error). The last three rows are unions. Even the 583 require B to pass tests that use later A. **Only the 6,136 together** drop all later two-tag screens here. The omitted subset can only be identified afterwards. Training still uses selected windows.

The original grid had 18,218 directed windows, 6,218 passing all history checks. Continuing through the last possible pair of histories gave 18,258 windows, 6,234 passing. Of these, B's original outcome was unavailable in 98. Of 1,136 restored, 10 fell beyond the old grid and 543 more had a measurable B outcome but failed B's later screen. A missing outcome is never a pause.

| Held-out deployment | Retained | Restored | B unavailable¹ | Restored errors improved | Restored gain | Gain omitting group² |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 346 | 95 | 5 | 56 | −3.297% | +1.415% |
| 2015-03-02 | 418 | 104 | 6 | 63 | −0.959% | +1.126% |
| 2015-03-19 | 828 | 147 | 11 | 95 | +2.229% | +0.572% |
| 2015-03-31 and 04-01 | 1,258 | 139 | 15 | 83 | +1.473% | +0.793% |
| 2018-05-20 | 548 | 144 | 6 | 76 | +0.372% | +1.043% |
| 2019-08-29 | 1,298 | 421 | 49 | 220 | +0.931% | +0.170% |
| 2021-08-03 | 304 | 86 | 6 | 49 | +4.328% | +0.081% |

¹ Among histories passing all screens. ² Remove the group from both training and testing and refit. This measures sensitivity, without assuming independent windows. The planned rule passed at the listed offsets. Every group supplied ≥10 restored rows, the gain exceeded 0.25%, five groups improved and every omission stayed positive. The wider 6,136-row estimate fell to −0.111% without the Azores and −0.067% without Norway.

Of the restored forecasts, 642 improved and 494 worsened. The largest loss was sw18_140b → a, zero-based window 71 (.19482 to .20176 squared error). The largest win was sw19_241a → b, window 139 (.37985 to .35105). At retained window 699 on sw18_140, b → a worsened (.05165 to .06163) while a → b improved (.05534 to .03721). Directions share data.

## Two ways the forecast failed

**Change the alignment.** Adding −2 or +2 seconds to the right tag and rebuilding everything gave −0.041% on 1,164 restored windows and −0.104% on 1,192. This also changes which cases enter and where windows start. These reversals alone cannot locate a response in time.

**Use every measurable original history.** This gave 7,990 histories and 188 missing B outcomes. Fit and score on the 7,802 available rows, still withholding whole groups. The richer baseline adds both tags' counts of clicks and qualifying gaps, time since last click, and A's typical gap, depth and vertical speed. The control rotates A's spread half a sequence within each directed pair before dropping missing targets.

| Comparison | Baseline MSE | With cue | Error saved | Refit range omitting one group |
| --- | ---: | ---: | ---: | ---: |
| B history plus A's spread | .00976254 | .00975664 | +0.060% | −0.305 to +0.230% |
| Richer baseline plus A's spread | .00982704 | .00982850 | −0.015% | −0.177 to +0.127% |
| Richer baseline plus rotated spread | .00982704 | .00985199 | −0.254% | −0.593 to −0.074% |

The aligned cue beat the rotation but failed the required positive gain. The rotation also breaks associations with A's other features. The richer baseline itself had higher error. These results cannot assign the difference to shared activity.

## Did it matter that these were the latest clicks?

[Added after scoring](https://github.com/karasunokami/whales2human/commit/0b74cf1a2578560f5e6a3ff343f489bad7cfb5a8). Keep the same B windows and fits. At test time substitute a 30 s window from A ending 2 or 30 seconds earlier. Require all three A widths. The first substitution shares 28 s with the latest window.

| Matched rows | Latest | 2 s earlier | 30 s earlier | Groups where latest beat 30 s earlier |
| --- | ---: | ---: | ---: | ---: |
| 1,106 restored | +0.829% | +0.949% | +0.723% | 3/7 |
| 6,051 including retained | +0.551% | +0.591% | +0.664% | 4/7 |

The older nonoverlapping window did slightly better overall on the larger matched set. The latest clicks have no consistent advantage. Persistent dive conditions could carry information across windows. In a second check, keeping the **retained training sample** and adding the richer controls gave +0.799% on the same 1,136 and +0.514% on all 6,136. The change to the wider training and test population matters.

## Evidence boundary and next test

[Marques and the original DTAG teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), 864,319 unique marks across 18 tag series before segment restrictions. All eight deployment dates were used before. Codex implemented the [plan](../../experiments/next-rhythm-selection-plan.md). A separate Codex implementation scanned the same timestamps, computed quartiles independently and fit ridge by augmented least squares. It reproduced the counts, gains, timing controls and omission ranges. GPT-6.3 Astra at maximum effort reviewed the selection and interpretation. This is an independent calculation on shared records.

These are tag detections. Duplicated marks, echoes, uncertain clocks, attachment and missing coverage can all matter. We lack paths and arrival bounds for a specific listener. There is no verified second source or proof that the putative response had not started. Seven groups give little precision. No discovery or progress check changes.

**Next test.** On new synchronized pairs with verified sources and direct arrivals, define windows before either whale's follow-up, track B continuously and match dive phase and prey conditions. Test whether the most recent A window beats the preceding one on the same B targets beyond B's own rhythm and movement.
