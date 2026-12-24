# Which recorder got the click first?

**None of six apparent matches verifies an A-to-B cue.** In five cases a single constant clock correction can put A first on every matched click. Another correction puts B first on every one. In the sixth, one mark maps to two alternatives. These data cannot say whether hearing A changed B's dive.

[T-2608](../../theories/failed/paired-arrival.md) · [#2608](https://github.com/DenisSergeevitch/whales2human/pull/2608) · split from · [#2126](https://github.com/DenisSergeevitch/whales2human/pull/2126) · @Waland2 with OpenAI Codex · 23–24 December 2026 · [Initial plan](https://github.com/Waland2/whales2human/blob/05ea36dec9b3a42acbaadbd864691104b1392735/experiments/paired-descent-pace/arrival-plan.md) · [Pre-score rules](https://github.com/Waland2/whales2human/commit/8328c90483e3aa4013b9adcc7877fcd93582e049) · [Dated changes](arrival-plan.md) · [Replay](../README.md#paired-arrival-audit)

## What could B have received?

The [depth forecast](https://github.com/Waland2/whales2human/blob/82903a528aaad6de991e9294e414d4365144002f/experiments/paired-descent-pace/movement-result.md) used B's first three minutes of search to predict depth in minutes 10–20. B was already descending. We checked whether a sequence supplying A's information also appears on B's recorder. The forecast scores and exclusions stay fixed. These are **reused encounters**, with other views and recurrent animals as in the [original](https://github.com/Waland2/whales2human/blob/82903a528aaad6de991e9294e414d4365144002f/experiments/paired-descent-pace/plan.md) and [extra](https://github.com/Waland2/whales2human/blob/82903a528aaad6de991e9294e414d4365144002f/experiments/paired-descent-pace/movement-plan.md) sets.

In Marques and the field and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), we reproduced five matches in 89 original and none in 52 extra opening comparisons before the copy veto. **All five were excluded** from the main forecast. In the depth histories actually used there was one in 52 extra and none in 61 original directions. Moving A's search 60 s earlier or later gave zero in both checks. Replacing data after each fixed decision preserved the six cases and their reference sets. The initial matching still used retrospective offsets. [The full screen](https://github.com/Waland2/whales2human/blob/82903a528aaad6de991e9294e414d4365144002f/experiments/paired-descent-pace/arrival_check.py) establishes the denominators. This standalone replay starts from the six published cases below. No recordings were reserved.

We then hid the entire A episode and cut B's earlier record 300 s before its first match. We sought unique eight-mark patterns across the earlier lists **without using a clock offset**. For each earlier match we allowed up to one second of differential travel, 20 ms residual error and 50 ppm relative drift. The possible arrival times overlapped for all 23 runs, also after removing each reference bout and with 2.5 s travel. Four issues lacked earlier references altogether. Only 091 had two bouts. There the first run's B minus A envelope went from −1.432 to +1.345 s. Neither order is forced, even on leaving any one date out.

The last column gives [post-score examples](arrival-plan.md#two-failure-checks-after-seeing-the-scores). For each row add the **first** number to B's forecast clock for A first, or the **second** for B first. Both fit the same earlier references and every mark in all the row's runs together, with zero drift, zero residual error and travel between the vertical separation divided by 1,600 m/s and one second. No horizontal track is inferred.

| Date and A → B opening numbers | Six-mark starts | Runs | Mark pairs | Earlier starts / bouts | Changes to B, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 · 061b 2 → c 2 | 22 | 5 | 47 | 0 / 0 | One A mark has two mates |
| 2015-03-02 · 061c 6 → b 7 | 11 | 4 | 33 | 56 / 1 | +100 / −100 |
| 2015-03-31 · 090a 2 → b 3 | 28 | 5 | 61 | 0 / 0 | +100 / −100 |
| 2015-04-01 · 091b 3 → a 5 | 21 | 4 | 43 | 21 / 2 | +100 / −100 |
| 2018-05-20 · 140a 8 → b 7 | 16 | 4 | 38 | 0 / 0 | +100 / −100 |
| 2003-09-10 · 253b 2 → c 2, history | 3 | 1 | 8 | 0 / 0 | +100 / −600 |

On the point clocks, 13 runs put A first, nine B first and one straddled zero. Seven failed both direct-path tests. Eleven of the 22 opening runs contained a gap used for A's beat. On B's own clock **every opening match ended at least 48 minutes before B's qualifying opening**, the history match nearly 14 minutes before. That opening need not mark first movement. [Attachment limits](https://github.com/Waland2/whales2human/blob/82903a528aaad6de991e9294e414d4365144002f/theories/failed/paired-descent-pace.md#where-interpretation-stops) still apply, particularly to 061b's seventh target. Echoes, missed direct peaks, other whales, the distance between mouth and tag and unknown clock accuracy remain possible.

**One whale can produce an apparent leader.** On 5 September 2019 the [3S report](../../SOURCES.md#s164f-double-deployments) puts both 248 devices on one whale. The point clock put b first in 783/783 runs (3,950 starts, 9,968 paired marks). Even before the shorter attachment cutoff, b led in 701/701, with 390 fitting a one-second direct-path cap and all 701 fitting 2.5 s. The eight-mark control joined starts 1–7 indices apart along the same diagonal. Under the other reading of “merged as above”, join starts only 1–5 apart as for the six-mark queries, keeping all eight marks. That gives b first in 824/824 runs and 737/737 before the cutoff (411 fitting the one-second cap, all 737 fitting 2.5 s). Both readings contain the same 9,968 distinct pairs. A lead alone cannot distinguish two wearers. See also [T-1338](../../theories/current/click-maker.md).

## Did the audio contain the same sequence?

**March.** On 061b the [WhAM and DSWP stereo excerpts](../../SOURCES.md#s07-wham-clips) cover one distinct mark of 46 in the first case, none of 33 in the second. No complete sequence fits at the mapped times. In clip 1357 each channel has one unclipped detection within 2 ms of the predicted time, none at either 100 ms shift. All nine annotated pulses in that clip are detected too. The nearest listed coda click is 239.794 ms away, also searching all 1,270 sw061b rows of [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) with 13 tail positions unavailable. This is a possible sound on **one recorder**. The inferred 218-file map leaves 1390 unplaced. It assumes common elapsed times. [Details and chronology](arrival-plan.md#partial-audio-in-the-2-march-2015-case).

**May.** We searched all 21 [S04](../../SOURCES.md#s04-may-recordings) clips on 20 May using [T-749](../../theories/current/two-tag-labels.md) onsets. The 16 starts in the four 140a/b runs gave **no paired placement**. On a there were zero hits, on b three. Reversing the gaps gave zero and four. Using peaks gave zero and two, reversed zero and five. None of the 13 starts per tag with earlier context produced an answer with that context. A miss could reflect clip coverage, detection or ambiguity.

On known codas, hiding the absolute time of the first six clicks recovered that position among the candidates in 177/239 own-clip checks (207 with peaks). Reversing the gaps gave 1 and 2. With the other recorder, 24 sequences projected inside a known overlap, two outside. Within 40 ms of the expected relative position, onsets found 13/19 in a15/b19 and 0/5 in a16/b21. Peaks found 16/19 and 1/5. Neither reversed search found any in time. Wrong opposite-tag clips gave hits anywhere in 49/1,151 searches with onsets, 72 with peaks. These are repeated views on one date. Coda recovery cannot establish hunting-click sensitivity.

## Automatic verification failed on 23 May

**The frozen rule-out condition was met.** Even one wrong time with the correct file present [ruled out automatic verification](arrival-plan.md#can-the-missing-clip-check-transfer-to-another-day). With context, **three of five** onset times and **one of three** peak times were wrong. Correct file selection did not guarantee a correct timestamp. The later veto was chosen after seeing both dates and withheld every 23 May answer, including the correct ones.

We [then required an earlier sequence](https://github.com/Waland2/whales2human/commit/2143bf1e1af3a595859ee6329572b059b41e20ae) and [froze that test for 23 May](https://github.com/Waland2/whales2human/commit/784388a0260cb9bc9a51be3245ca28705da48aed). Search all clips of that tag. Issue only a single unflagged position. Context requires a separate earlier six-pulse pattern to put the query in the same file at the same offset within 4 ms. Score the first pulse against the hidden annotation within 2 ms. Then **remove the correct file** and count false answers. All May data are reused. May 23 has only one tag.

Of 675 and 172 rows, 436 and 143 lacked six marks. Of the remaining 239 and 29, 23 and seven lacked an earlier query. The comparison below uses the same 216 and 22 eligible queries, without using caller labels. This timing check includes three extra overlapping views (sw140b clips 19, 21 and 26), the blank-role sheets and the two source-uncertain clips sw140b 27 and sw143a 8 omitted by [#33](https://github.com/DenisSergeevitch/whales2human/pull/33). Overlapping views give no extra encounters.

| Date and detector time | Single sequence, correct / issued | With context, correct / issued | False answers with file absent, single → context | Correct-count gain omitting each source clip |
| --- | ---: | ---: | ---: | ---: |
| May 20 onset | 11/20 | 36/47 | 51 → 0 | +19 to +26 |
| May 20 peak | 7/13 | 55/60 | 52 → 0 | +36 to +48 |
| May 23 onset | 1/4 | 2/5 | 1 → 0 | −1 to +2 |
| May 23 peak | 1/1 | 2/3 | 3 → 0 | −1 to +2 |

All context answers landed in the right file when present. The gain on 23 May reversed without clip 7. With no context requirement, allowing all 239 and 29 queries, onsets gave 12/21 and 1/4 correctly placed, with 54 and two answers after removal. Peaks gave 8/14 and 1/1, with 59 and four after removal. Counts describe this inventory. There are too few dates to estimate error on new deployments.

**A concrete failure.** On 23 May the three wrong onset placements were 8.600, 6.933 and 6.283 ms late (clip 4 row 3, clip 7 rows 41 and 51). In every case the original candidates included the annotated position, and the detector found all six pulses there. The context restriction selected a later set. Within ±5 ms the raw maxima at the annotations ranged from 0.978 to 1.000 of full scale, versus 0.102 to 0.396 at the returned times. Four of the six in row 41 clipped near the annotations. None clipped near the selected times. A secondary pulse or reflection could explain this. We cannot identify the direct arrival.

**After seeing both dates**, we [vetoed an answer](arrival-plan.md#retain-competing-positions-and-check-the-numerical-boundary) if any alternative originally existed in that file. On 20 May that left 21 correct of 23 onset answers (errors +5.550 and −3.047 ms) and 18/18 peak answers. On 23 May **nothing survived**, including the correct answers. This repair has no test on unseen data. It can only flag cases for waveform review.

## Verification

**24 December split.** [The standalone reader](marks.py) finds the same 101 six-mark starts in the six fixed cases and none at either ±60 s shift. Rebuilding prefixes at B's decision leaves the openings, matches and calibration unchanged. The reported run bounds, the point-clock results under both travel caps with the original grouping, stereo and 20 May checks agree with the full replay. The 23 May output is unchanged. A first draft of the alternative grouping counted 3,814 runs by checking the last five marks of each eight-mark window, which missed nearby starts. Comparing successive start indices directly gives 824. [Synthetic tests](test_arrival.py) cover the 1, 5, 6, 7 and 8 index boundaries and inclusive matching.

Codex wrote separate local checks from source locators. A sorted first-gap search reproduced the 101 starts, 23 runs, 230 mark pairs, reference counts, clock examples and one-body control. A second nearest-neighbor implementation using the same T-749 detections reproduced the control and transfer counts. The original floating-point version counted 339/3,603 wrong same-tag clip checks with a peak hit on 20 May. Including the exact 2 ms boundary gives 340. Onsets stay at 318. [Endpoint tests](arrival-plan.md#exact-boundaries-in-the-reusable-tool) also caught a clock rounding error. The correction left all displayed real clock bounds and decisions unchanged. Both implementations used the same analyst and recordings.

**Next test.** Use two independently synchronized, attached recorders with separately identified emitters, direct arrivals and measured local prey profiles on new encounters. Check that motion had not already begun at reception. Compare B's movement history and the shared layer with and without the verified A cue.

## Timing calculations for manual review

**Untested on new deployments.** The [timing code](arrival.py) takes matched pulse times in seconds on the local recorder clocks. Keep the original recordings and any personal data outside the repository. For a first check save this synthetic example as `pair.json` and run `python -I experiments/paired-arrival/arrival.py pair.json` from the repository root with NumPy installed.

```json
{
  "run": [[20.0, 10.08, 0.04], [20.5, 10.58, 0.04]],
  "clock": [9.998, 10.002],
  "cap": 1.0, "error": 0.020, "ppm": 50,
  "arrival_at_B": [10.06, 10.10],
  "action_at_B": [10.35, 10.40]
}
```

- Each `run` row gives a time on A, a time on B and the minimum direct travel time. Supply strictly increasing times on each side. A lower bound from depths assumes the source is at the emitter's tag. Use zero if there is no defensible lower bound.
- `clock` is an independent interval to **add to B** at the first queried B time. Omit it for an unbounded clock. Optional `earlier` is a list of [A time, B time] pairs from earlier, disjoint reference sounds. Do not calibrate on any part of the target episode. A wrong reference can invalidate the bounds. Remove suspect bouts in turn.
- `cap` bounds differential travel for references and direct travel for the target. `error` bounds total residual delay error, including picking and filter delays. `ppm` bounds relative clock drift. The example shows the defaults. Choose independently justified bounds. Drifting errors are relaxed separately at each mark, so surviving paths can still be infeasible. A conflict means no clock fits the supplied references and prior.
- The optional arrival and action intervals must both use **B's clock**, already widened for uncertainty and competing peaks. They are compared directly and do not affect calibration. Touching or overlapping intervals leave order unresolved.

Expect A first, B minus A from 0.057975 to 0.102025 s, and arrival before action. Remove `clock` from this example and either recorder can lead. The local event order remains. It cannot establish that A made the sound or that B responded.

For detector outputs, [`locate`](arrival.py) searches all relative pulse positions within 2 ms using sorted detection times and clipping flags. Supply each returned time and flag with its clip identifier to `corroborate` for both target and disjoint preceding sequence, plus their start spacing. Keep every candidate. The default veto can reject the whole collection. [Tests and examples](test_arrival.py) run without archive data.
