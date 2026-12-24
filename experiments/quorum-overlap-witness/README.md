# T-1416 · Overlapping coda rows and their sources

2026-12-23 · @SeiOkami with Codex · [#2270](https://github.com/DenisSergeevitch/whales2human/pull/2270) · [frozen plan](plan.md)

**The original overlap flag can include pairs compatible with a delayed copy.** In the shallow cohort, two of 45 contributing pairs passed the full stable-delay screen, compared with zero with reversed gaps. Allowing one missing mark added zero. After setting aside all pairs with a stable delay or shared marks, each of the 19 positive shallow anchors still had at least one contributing pair. Separate focal credits substantiated zero of the 19. An overlap flag describes the recorded annotations, and the number of emitters remains unresolved.

## What was compared

We rebuilt the original [T-1416](../../theories/current/quorum-descent.md) flag at the end of each tabulated coda using a 300 s history. All 189 anchors on 21 contributing tags across 14 reused dates matched their recorded window counts and overlap flags. The 22 eligible tags included one without any tabulated anchor. Dive outcomes from the parent were never used. The first run stopped on an overly precise locator assertion. The original scorer rounded anchor times to milliseconds, and we committed the reconciliation before measuring witness counts. Exact windows use the unrounded clock throughout.

| Cohort | Published positive / all anchors | Unique contributing pairs | Whole delayed shape / reversed | Additional one-mark fits / reversed | Positive anchors retaining a pair | Double focal support |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shallow | 19/92 | 45 | 2/0 | 0/0 | 19 | 0 |
| All depths | 38/189 | 71 | 2/0 | 0/0 | 38 | 0 |
| Shallow, prior movement screen | 17/71 | 45 | 2/0 | 0/0 | 17 | 0 |
| Shallow, clock-skip exclusions | 19/89 | 45 | 2/0 | 0/0 | 19 | 0 |

All pairs shared a recording identifier. Three shallow pairs (four all-depth) shared at least two marks within 1 ms, and no anchor included a conflict with two marks of a completed wearer coda. The two full delayed-shape fits also pass the whole-rhythm screen from [#416](../../theories/current/chorus-join.md). They occur in one anchor history on the dominant shallow date, which supplied 9 of 19 positive anchors. Other shallow positive dates supplied 5, 2 and 3. Removing one date at a time leaves the fraction of positive anchors retaining a contributing pair at 100%. The shallow fraction of delay-compatible pairs ranges from 0% to 6.9%. These are sensitivities in reused observations.

| S19A source-row pair | Reason to withhold a second-source interpretation | Shallow anchor source rows |
| --- | --- | --- |
| 460, 461 | Shared marks | 497 |
| 594, 596 | Shared marks | — |
| 901, 902 | Whole delayed shape, median delay about 5.94 ms | 914 |
| 903, 904 | Whole delayed shape, median delay about 7.63 ms | 914 |
| 1128, 1129 | Shared marks | 1147 |
| 2460, 2461 | Shared marks | 2482, 2505 |

A stable delay is consistent with copying, short-path multipath, or two calls that happen to match. Both compatible pairs occur in the same shallow window and are no basis for a frequency estimate. A total of 38/45 shallow pairs lacked recordings on two other tags on their date. Each of the other seven lacked a unique reciprocal click-pattern match for one or both trains before the relative-clock check. The partial-copy prediction failed. The other plausible pairs carry the annotation-level flag, while donor independence remains unverified. The next test requires synchronized, continuous recordings with independent direct-path localization of both emitters and recipient motion in a new encounter.

## Replay

Use Python 3.11 and the pinned [S19A retag.csv](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. The original CSV and the pre-existing derived anchor table are integrity checked. S19A has no identified separate dataset license. This contribution shares methods, counts and source row locators.

```sh
python -I experiments/quorum-overlap-witness/audit.py --s19a /path/to/retag.csv --check-input /private/witnesses.json
python -I experiments/quorum-overlap-witness/check.py --s19a /path/to/retag.csv --locators /private/witnesses.json
```

The checker reconstructs using decimal arithmetic and tests ordered subsets exhaustively. It reproduced all 189 anchor counts, 71 pair dispositions and both donor-eligibility bottlenecks with zero disagreements. The analysis leaves the published discovery table and progress measures unchanged.
