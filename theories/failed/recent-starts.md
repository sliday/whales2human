# Does a second start help predict the wearer's next coda?

T02 · [#1807](https://github.com/DenisSergeevitch/whales2human/pull/1807) · @ormeilu · 23 December 2026 · [Plan](../../experiments/recent-starts/plan.md) · [Replay](../../experiments/README.md#count-or-presence)

**One bit did better than the count.** Knowing whether any other coda had begun in the previous second gained 0.05314 nats per marked wearer start. Knowing the count instead gained 0.05017, reproducing [#1797](https://github.com/DenisSergeevitch/whales2human/pull/1797). Only ten of 959 starts followed two marks. All ten came from one tag on one day. Retire the predicted gain from counting extra starts here. The data cannot settle whether a chorus changes behavior.

## What was predicted

B is the local wearer label and A pools the other labels. Just before time t, which interval will end in a marked B start? Compare intervals on the same tag that have reached the same elapsed time since B's previous coda ended. The base model knows B's recent pace, whether B or an A is due on its projected rhythm, and activity in the preceding minute except for A's last second. Each date is scored by a model fitted on all other dates. Larger log probability for the observed interval is better.

In [t−1 s, t) let N be the number of A starts. Add either log(1+N) (C) or log(2) for any start and zero otherwise (P). These have identical scale and penalty at one. Both use the [#1336](../current/off-beat-join.md) risk sets with [#1797's strict cutoff](https://github.com/ormeilu/whales2human/blob/7d21501d775fae228bf1575de761730d83fe919f/experiments/off-beat-audit/plan.md). This isolates multiplicity in that score. [#737](../current/wearer-join.md) used a different presence model that admitted ties. [T-416](../current/chorus-join.md) waited for overlapping codas to end. [#1713](https://github.com/DenisSergeevitch/whales2human/pull/1713) compared completed sequences.

| Gain in nats per start | All 959 | Equal date weight | Refit without March 2, 581 |
| --- | ---: | ---: | ---: |
| C over base | +.050174 | +.056685 | +.040277 |
| P over base | +.053138 | +.058364 | +.041776 |
| **C minus P** | **−.002964** | **−.001679** | **−.001499** |
| C minus C capped at one without refitting | −.002867 | −.000776 | −.001494 |
| Separate second-start flag over P | −.001012 | −.000133 | +.000730 |
| Same flag over P plus age of latest start | −.000923 | −.000138 | +.000729 |
| Rotated flag over that same age model | +.000505 | +.000379 | +.000185 |
| C minus P after removing possible copies | −.002022 | −.001192 | −.000902 |

The rotation moves the extra flag by one among intervals with a recent A start in each comparison. It retains presence, elapsed time and the number of doubles. It cannot reproduce entire bouts. The real flag lost to that control. Dropping March 2 reverses the free flag's score but leaves **zero** doubles at actual B starts, so it can help by downweighting competitors.

## Why the count lost

C beat P on 431 events, lost on 518 and tied on ten. Refitting changes coefficients even on dates with no doubles. To see the direct effect, keep the fitted C weights and cap N at one only when scoring.

| Where did two A marks occur? | Risk sets | C minus P, total nats | C minus fixed cap, total nats |
| --- | ---: | ---: | ---: |
| At the actual B start | 10 | +4.372 | +4.497 |
| Only at competing times | 329 | −7.269 | −7.247 |
| Nowhere in the comparison | 620 | +0.055 | 0 |

All ten gains at fixed weights were outweighed by 329 losses. For example, at B line 3263 there was no recent A. The alternative interval from line 3319 had two, lines 3321 and 3322. Giving that interval more weight cost the observed start 0.0982 nats. These are repeated comparisons. **1,176 double entries among 100,565 risk members trace to only 43 distinct pairs of A lines.**

| Date | B with 0 / 1 / 2 A | Sets containing a double | Distinct pairs | C minus P | C minus fixed cap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 59 / 14 / 0 | 2 | 1 | −.006315 | −.002553 |
| 2014-04-24 | 23 / 0 / 0 | 0 | 0 | +.003025 | 0 |
| 2014-04-29 | 2 / 0 / 0 | 0 | 0 | +.000878 | 0 |
| 2015-03-02 | 244 / 124 / 10 | 312 | 38 | −.005425 | −.005327 |
| 2015-03-19 | 49 / 11 / 0 | 0 | 0 | +.003115 | 0 |
| 2015-03-26 | 148 / 36 / 0 | 25 | 4 | −.001628 | −.002984 |
| 2015-03-31 | 51 / 8 / 0 | 0 | 0 | +.004177 | 0 |
| 2015-04-01 | 10 / 11 / 0 | 0 | 0 | −.007092 | 0 |
| 2015-04-07 | 6 / 7 / 0 | 0 | 0 | −.004452 | 0 |
| 2015-04-10 | 53 / 14 / 0 | 0 | 0 | −.002090 | 0 |
| 2016-04-12 | 30 / 10 / 0 | 0 | 0 | −.002847 | 0 |
| 2016-04-24 | 5 / 1 / 0 | 0 | 0 | +.000549 | 0 |
| 2016-05-12 | 13 / 5 / 0 | 0 | 0 | +.000766 | 0 |
| 2016-05-13 | 8 / 7 / 0 | 0 | 0 | −.006165 | 0 |

C lost on all three informative dates. Even three independent fair signs all alike in a specified direction have probability 1/8. Only one date reached the planned five distinct pairs at events, two required. These reused dates share animals and fitted training sets. The sign calculation illustrates limited resolution.

## Do two marks mean two callers?

All 43 pairs have different local Whale labels. Replacing N by the number of labels gives the identical score at every event. There are **no** same-label doubles for comparison. Seven pairs share a click within 1 ms, one has tied starts, none match the whole gap vector within 2 ms at equal count. Excluding shared clicks with B and then collapsing possible copies within A leaves 34 pairs. Of these, 24 overlap with pulse intervals more than 0.10 ms apart. Seven of the 24 ever show three clicks each and an earlier train continuing past the later onset before a comparison time. None shows this at the actual B start.

Here are all ten events on sw061b, March 2. Numbers are [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV lines including the header. Each first A started at or after the previous marked B end. The pulse screen compares whole-coda medians retrospectively.

| A lines → B | What the screen found | A trains with third click before B |
| --- | --- | ---: |
| 421, 422 → 423 | 421 shares a click with B | 0 |
| 582, 583 → 584 | Both retained, pulse medians too close | 1 |
| 862, 863 → 864 | Shared A click | 0 |
| 955, 956 → 957 | Identical start time | 2 |
| 962, 963 → 964 | Overlap and separated pulses, one near B | 1 |
| 965, 966 → 967 | Overlap and separated pulses, one near B | 1 |
| 991, 992 → 993 | Shared A click | 1 |
| 1166, 1167 → 1168 | Overlap, both separated from each other and B | 1 |
| 1169, 1170 → 1171 | Overlap and separated pulses, one near B | 0 |
| 1173, 1174 → 1175 | Shared A click, both also share with B | 0 |

The B conflicts use clicks at or after t. Cleaning is a sensitivity analysis. Of 643 unique recent A rows, none had a cross-tag flag and 58 were removed in at least one comparison. At events the 701 / 248 / 10 distribution became 748 / 206 / 5. P and C then gained .027473 and .025451. Coincidences can be real. This screen can discard real overlaps as well as duplicate marks.

**Post hoc attribution.** Cleaning also changes single cues. Starting instead from fixed capped C, keep all single cues and restore the second start for just the 34 surviving pairs. This costs 3.385 total nats. Restoring the nine suspect pairs next adds 0.636. In reverse order the suspect pairs add 0.612 and the survivors cost 3.361. Both orders give the same total loss of 2.749 nats. Possible copies softened the loss.

## Limits and next check

The clock is TsTo on one tag at a time. Moving A 1 ms earlier changes five singles from absent to present. Moving it later changes none. Neither changes double counts. This checks boundaries only. Requiring a third click before t as a recognition delay stress ([#794](marked-grid.md)) leaves 885 / 73 / 1. The sole double is the tied start. The primary score assumes onset labels immediately available. Each event's features were reproduced after deleting present and future starts. Eligibility still uses retrospective annotation and coverage.

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) and [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) reuse Gero and the Dominica Sperm Whale Project's recordings. We screened 3,933 rows on 23 tags. Of 1,423 wearer rows, two lacked ends, 363 failed the duplicate screen, six were blocked and 50 lacked follow-up. Another 157 rows lacked focal labels. Of 1,002 intervals on 20 tags, 43 were censored (25 cluster ends, eight time limits, five blocked spans, five flags). Gaps in annotation cannot establish silence, especially [near the surface](../current/deaf-surface.md).

An earlier response or shared activity can precede both marks. Motion, attachment, direct arrivals, echoes, true clock errors and hearing are unresolved. [Pulse errors](../current/audio-ipi.md) can create apparent separation. [Stereo evidence](../current/stereo-caller-label.md) covers lines 2–219, outside all ten events. With the available table, audit lines 1166–1168 using only pulses before B and compare blind assignment against nearby same-label trains before trusting the full-coda separation. To test a collective effect, obtain synchronized independent locations of B and two callers. Compare two starts by one caller with two by different callers at matched latest onset, B pace, movement and coverage on new dates.

OpenAI Codex wrote the plan, scorer, report and separate CSV check for @ormeilu. The second program used [#737's alternate reader](../../experiments/wearer_join_check.py), rebuilt the risk comparisons and fitted by BFGS. It recovered the same ten events, five survivors, four separated overlaps and one separated from B. All 959 event log probabilities for base, P, C and fixed cap agreed to within 3 × 10⁻⁸ here. Same analyst and recordings. No biological replication.
