# T-2683 · Does spectral class predict the wearer's next coda timing?

**Evidence gap.** The 16 pairs on four dates fall below all three coverage requirements. These records cannot resolve the timing question.

## Question

Does the tag wearer's own manual *a/i* class predict the time to that same wearer's next annotated coda, after matching on current click count and coda type, coda duration, and recent same-wearer pace? This is a caller-state timing question. It does not test a message or identify a listener.

## Sample under the frozen rules

The pinned S19A/S58B join yielded 1,142 focal labelled rows before timing and overlap screens. After requiring a valid coda end, a completed same-wearer predecessor within 30 seconds, and no overlap with an annotated other-role coda, 527 triggers remained (365 *a*, 162 *i*). Their next same-wearer coda was annotated within ten seconds for 266 triggers (185 *a*, 81 *i*); 186 were censored by an intervening other-role coda, 73 had no next mark, and two had ambiguous timing.

Matching within date, tag, recording, click count and coda type, with duration and prior-pace ratios within 1.2, produced 16 non-reusing pairs across four dates. No pair shared a next wearer coda. Pair counts were 1 (2014-04-16), 3 (2014-04-29), 4 (2015-03-26), and 8 (2015-03-31).

The frozen requirements were at least 30 pairs, six dates, and five pairs on each scored date. This sample meets none of those conditions. The revised scorer stops before computing pair contrasts. See the [implementation note](../../experiments/spectral-self-timing/README.md#review-on-24-december-2026) for the earlier order of operations.

### Trigger counts by date and manual label

Each split cell gives *a* / *i*. The four outcome columns sum to the eligible count for each label. Pairs are matched within a date and count once. All 14 S19A dates are shown, including the date with no joined label.

| Date | Joined | Eligible | Observed | Censored | Unobserved | Ambiguous | Pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 36 / 6 | 21 / 4 | 12 / 4 | 5 / 0 | 4 / 0 | 0 / 0 | 1 |
| 2014-04-24 | 28 / 0 | 15 / 0 | 8 / 0 | 4 / 0 | 3 / 0 | 0 / 0 | 0 |
| 2014-04-29 | 45 / 8 | 38 / 6 | 32 / 4 | 2 / 0 | 4 / 2 | 0 / 0 | 3 |
| 2015-03-02 | 208 / 151 | 84 / 44 | 39 / 12 | 34 / 27 | 11 / 4 | 0 / 1 | 0 |
| 2015-03-19 | 49 / 39 | 24 / 14 | 12 / 6 | 8 / 6 | 4 / 2 | 0 / 0 | 0 |
| 2015-03-26 | 129 / 64 | 46 / 28 | 18 / 20 | 19 / 5 | 9 / 3 | 0 / 0 | 4 |
| 2015-03-31 | 99 / 72 | 57 / 37 | 35 / 28 | 10 / 5 | 12 / 4 | 0 / 0 | 8 |
| 2015-04-01 | 75 / 26 | 47 / 11 | 18 / 0 | 25 / 9 | 4 / 2 | 0 / 0 | 0 |
| 2015-04-07 | 15 / 0 | 6 / 0 | 1 / 0 | 5 / 0 | 0 / 0 | 0 / 0 | 0 |
| 2015-04-10 | 24 / 17 | 15 / 9 | 7 / 2 | 6 / 6 | 2 / 0 | 0 / 1 | 0 |
| 2016-04-12 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |
| 2016-04-24 | 7 / 0 | 4 / 0 | 0 / 0 | 4 / 0 | 0 / 0 | 0 / 0 | 0 |
| 2016-05-12 | 20 / 8 | 5 / 6 | 2 / 5 | 1 / 0 | 2 / 1 | 0 / 0 | 0 |
| 2016-05-13 | 10 / 6 | 3 / 3 | 1 / 0 | 2 / 3 | 0 / 0 | 0 / 0 | 0 |
| **Total** | 745 / 397 | 365 / 162 | 185 / 81 | 125 / 61 | 55 / 18 | 0 / 2 | 16 |

A non-wearer start within the ten-second window counts as censoring if it precedes the wearer target or no wearer target appears. A start within 2 ms of the target or a tied wearer target takes priority as ambiguous. Unobserved means neither role has a qualifying start. These are annotation counts.

## Interpretation and next step

This reuses dates and labels used in T-58, T-445, T-189, and T-2662; it is not independent biological replication. The next step is more labelled encounters with same-wearer histories and adequate annotated coverage, followed by a new power calculation before scoring. The same-wearer result would help distinguish a persistent caller-state association from the separate other-role latency question in [T-2662](https://github.com/DenisSergeevitch/whales2human/pull/2662), but neither result would establish a social signal.

## Reproduction and limits

The [scorer and independent check](../../experiments/spectral-self-timing/README.md) use only pinned source tables and emit aggregate counts. The next same-wearer coda is an annotation, not necessarily a complete account of emitted calls. An absent mark is not silence. Separate source-table terms remain unclear; this PR includes no source rows, spectra, recordings, or local paths.
