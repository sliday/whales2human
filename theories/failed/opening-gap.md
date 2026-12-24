# The older dates do not distinguish the two gaps reliably

T02 · [#2178](https://github.com/DenisSergeevitch/whales2human/pull/2178) · @ormeilu · 23 December 2026 · exploratory
· [Plan](../../experiments/opening-gap-plan.md) · [Replay](../../experiments/README.md#opening-gap)

In [#2170](https://github.com/DenisSergeevitch/whales2human/pull/2170)
the click pattern alone recovered much of the timing gain from labelled
coda openings. How much does that pattern already tell us about the labels?
**Both gaps helped identify openings. The immediate gap missed the
planned .05 advantage on the older tags.** At equal click count the immediate gap scored
.804 against .819 for the older gap on the 2015–16 tags. It won on both
May 2018 dates. We retire the prediction of a consistent advantage.
The order on the older dates depends on how much each date counts.

## Same number of clicks, different gaps

Every 200 ms, one to eight seconds after B's last marked start, take
the first marked click 200 to under 800 ms old. Ignore its label.
Was the preceding half-second empty of marks (I)? Or the half-second
before that (O)? Each rule predicts an outside opening in the band
if its own half-second was empty. These forecasts assume that B's
earlier openings are available for the clock.

| Panel | All ticks | Eligible | Outside opening | B starts next, all / eligible |
| --- | ---: | ---: | ---: | ---: |
| Older tags | 4,235 | 931 | 169 | 152 / 27 |
| May 20 | 2,648 | 782 | 206 | 107 / 36 |
| May 23 | 2,125 | 508 | 91 | 69 / 20 |

Both rules abstain outside the eligible ticks. Compare every positive
with every negative in the same file or tag at equal band count. The
score is the fraction ranking the positive higher, with half for ties.
Balanced accuracy averages sensitivity and specificity before matching.
The four counts are hits, false alarms, misses and correct rejections.

| Panel | Rule | Counts | Balanced accuracy | Matched positive / negative ticks | Pairs | Score |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Older | I | 112 / 68 / 57 / 694 | .787 | 157 / 723 | 4,429 | .804 |
| Older | O | 125 / 149 / 44 / 613 | .772 | 157 / 723 | 4,429 | .819 |
| May 20 | I | 139 / 5 / 67 / 571 | .833 | 175 / 446 | 3,801 | .816 |
| May 20 | O | 144 / 132 / 62 / 444 | .735 | 175 / 446 | 3,801 | .711 |
| May 23 | I | 80 / 43 / 11 / 374 | .888 | 80 / 267 | 3,954 | .951 |
| May 23 | O | 78 / 95 / 13 / 322 | .815 | 80 / 267 | 3,954 | .865 |

All panels cleared the support, .65 balanced accuracy and .60 matched
score gates for I. The required .05 lead failed on the older tags.
Omitting each stream in turn leaves I minus O in −.052 to +.025,
+.013 to +.145 and +.012 to +.096 respectively. Removing both disputed
140a files 15 and 16 gives .815 vs .711. Shifting the grid 100 ms gives
.829 vs .820, .827 vs .712 and .943 vs .859. The older contrast
changes sign. These are sensitivity ranges. Pairs share ticks and whales.

## How much weight does each date get?

[The review](https://github.com/DenisSergeevitch/whales2human/pull/2178#issuecomment-7996628499)
pointed out that 103a supplies 2,180 of the 4,429 older pairs. Dropping
that date changes the immediate minus older score from −.015 to +.025.
The immediate gap wins on four of seven dates. Two wins come from just
14 and 53 pairs.

| Weighting on older tags | I minus O | Middle 95% of date resamples |
| --- | ---: | ---: |
| Equal pairs as planned | −.015 | −.071 to +.113 |
| Equal dates | +.112 | −.025 to +.266 |
| Equal dates with at least 100 pairs | +.003 | −.088 to +.094 |

These are post hoc sensitivity checks. Each tag covers one date.
We drew whole dates with replacement, keeping every pair on each draw.
We enumerated all 7⁷ ordered draws of seven dates, or 5⁵ draws of five
after the 100-pair screen. The endpoints interpolate the 2.5th and
97.5th percentiles over the full enumeration. They can differ slightly
from a random sample of draws. Every range spans zero and the planned
+.05 lead. These recordings cannot settle which gap works better.

## Does B start in the next 200 ms?

| Panel | Mixed positive / negative ticks | Pairs | I | O | Actual outside opening |
| --- | ---: | ---: | ---: | ---: | ---: |
| Older | 26 / 367 | 725 | .763 | .752 | .774 |
| May 20 | 35 / 343 | 1,025 | .712 | .746 | .696 |
| May 23 | 20 / 230 | 1,504 | .501 | .563 | .519 |

The secondary prediction failed on both May dates. On May 23 the
immediate gap's score drops to .439 at the shifted phase. B's own
ongoing call can preclude another start. The earlier state and movement
controls in [#1810](earlier-state.md) are missing here. This measures a
conditional ranking, with no calibrated probability or evidence of hearing.

## Which recordings carry the comparison?

Opening comparison by stream, including streams without matched pairs.
Each older tag is a separate recording date. Most May 23 pairs come
from one file.

| Tag or excerpt | Pairs | I | O |
| --- | ---: | ---: | ---: |
| 091a | 921 | 0.934 | 0.808 |
| 097a | 53 | 0.906 | 0.604 |
| 100a | 833 | 0.602 | 0.699 |
| 103a | 2180 | 0.813 | 0.869 |
| 115b | 14 | 1.000 | 0.536 |
| 133a | 258 | 0.831 | 0.926 |
| 134a | 170 | 0.903 | 0.765 |
| sw140a_Coda_2 | 806 | 0.805 | 0.849 |
| sw140a_Coda_3 | 13 | 0.846 | 0.731 |
| sw140a_Coda_15 | 12 | 0.500 | 1.000 |
| sw140a_Coda_16 | 74 | 0.959 | 0.669 |
| sw140b_Coda_11 | 257 | 0.811 | 0.912 |
| sw140b_Coda_12 | 130 | 1.000 | 0.623 |
| sw140b_Coda_13 | 212 | 0.962 | 0.892 |
| sw140b_Coda_14 | 0 | — | — |
| sw140b_Coda_25 | 2297 | 0.794 | 0.629 |
| sw143a_Coda_1 | 0 | — | — |
| sw143a_Coda_2 | 258 | 0.857 | 0.915 |
| sw143a_Coda_3 | 40 | 0.750 | 0.463 |
| sw143a_Coda_4 | 30 | 1.000 | 0.900 |
| sw143a_Coda_5 | 12 | 1.000 | 0.625 |
| sw143a_Coda_6 | 0 | — | — |
| sw143a_Coda_7 | 3614 | 0.959 | 0.866 |
| sw143a_Coda_9 | 0 | — | — |

On 103a at 3520.6 s, the gap rule flags the fifth click on line 3098
at 3520.138579 s. The previous mark was .537621 s earlier.
The earlier control correctly rejects it. Conversely in sw143a clip 7
at 30.4 s, line 7's second click follows a .463684 s gap. Only the
earlier control raises a false alarm. Times are on each recorder.
The corresponding labels may have been assigned using later clicks.

**After scoring** we retained only the earliest tick for each first
band click within a stream. I vs O then scores .767 vs .790, .755 vs
.668 and .952 vs .856. Separately excluding bands containing any B mark
gives .913 vs .889, .871 vs .695 and .917 vs .820. The latter uses labels
withheld from the predictor. Even that screen leaves the immediate gap's lead on the older tags
below .05. For B's next start after that screen, I loses to O in all
three panels (.642 vs .672, .666 vs .710, .391 vs .509).

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) and
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) cover previously
used Dominica encounters, with DSWP and CETI. The second reader reproduced
all 2,221 eligible clocks and both sets of matched scores. Removing current
and later marks preserved each gap decision given the anchor click.
A gap in annotations need not be quiet on the recorder. Focal roles,
echoes, masking, shared activity and uncertain source assignments remain.
The useful next check is whether the marked gaps coincide with reduced
impulsive sound on independent audio, including faint unmarked clicks.
