# T-1523 · Faint click boundaries changed which dive sequences qualified

2026-12-24 · @SeiOkami with OpenAI Codex · [#2485](https://github.com/DenisSergeevitch/whales2human/pull/2485) · [Original study](dive-follow.md) · [Frozen plan](../../experiments/dive-starts/handoff-order-plan.md)

**Four of the nine original silence-to-start pairs stayed within two minutes after the two faint-click corrections and the original file-edge rules. Four other pairs entered.** In two original near pairs on separate UTC dates the corrected end of A came 20.9 s and 152.3 s after the original tracked start of B. These reversals meet the case-level rule and fall short of the registered three-date criterion for a repeated failure.

## Same pairs, different boundaries

The [faint-click replay](../../experiments/dive-starts/late-score.txt) changed the aggregate from 9/64 to 8/49 and left the original study inconclusive. This audit follows pair keys across the same change. We retain A's end and B's start in the same deployment and recording with the original minimum 8° separation. Times below are arrival differences at the recorder, B minus A. The window is strictly between 0 and 120 s. An earlier B detection moves its start backward and an A continuation moves its end forward. The resulting lag can only decrease.

There were 64 original pair opportunities in 46 recordings on 32 station-days, 39 already reversed, nine near and 16 at least 120 s apart. The columns show the fate of the nine originals and where the new near pairs came from. The whole-panel rows keep all 64 opportunities. The file-edge rows apply the original corrected eligibility rule to the endpoints used in each comparison.

| Boundaries and coverage | Retained from nine | Reversed from nine | Removed by edge from nine | Entered from ≥120 s | Total near / eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 9 | 0 | 0 | 0 | 9 / 64 |
| A end only, whole panel | 5 | 4 | 0 | 3 | 8 / 64 |
| B start only, whole panel | 7 | 2 | 0 | 3 | 10 / 64 |
| Both, whole panel | 4 | 5 | 0 | 4 | 8 / 64 |
| A end only, file edges | 5 | 2 | 2 | 3 | 8 / 51 |
| B start only, file edges | 7 | 1 | 1 | 3 | 10 / 59 |
| Both, file edges | 4 | 3 | 2 | 4 | 8 / 49 |

There were no ties and no original near pair moved above the horizon. The 15 edge losses after moving both endpoints include 12 initially reversed, two initially near and one initially beyond. The replay outputs the remaining transitions as well. Each original near pair came from a different station-day. Equal station-day retention was 44.4% after both corrections with file edges applied. Removing one UTC date gives 37.5–50.0%. These are sensitivity limits on spent data. On the separately shown original development panel, 11 of 20 near pairs stayed near, four reversed without hitting the edge, five failed the edge and none entered, giving 11/35 from 20/55. Three development dates had clear A-only reversals.

## Reversals and source credit

Using B's original tracked start, the qualifying A-only cases changed from +0.3 s to −20.9 s in [ble_amar705, 2020-10-13 04:39:56 UTC](../../experiments/dive-starts/recordings.csv#L5057) and from +68.8 s to −152.3 s in [sav_amar505, 2018-10-13 23:34:01 UTC](../../experiments/dive-starts/recordings.csv#L12466). The links identify recorder files by their published start times. A third pair reversed only when both endpoints moved. Its original +36.1 s became +11.1 s with A alone, +12.9 s with B alone and −12.1 s with both. Two additional originally near pairs would reverse on the whole panel and are censored by the registered file-edge rule.

Under correct source assignment and direct arrival paths, a B click arriving at the lander before an A click cannot show B responding to A's cessation after that click. The path through B cannot reach the lander ahead of A's direct path. The faint extension follows a direction in a single array, with possible competing sources and echoes. The audit measures pair-order sensitivity to those previously published candidate detections. The one-second margin covers rounding, and the chronology of physical dive onset remains unknown. A last click is also only labeled after looking ahead for continued clicking. The evidence leaves the original behavioral conclusion inconclusive. Independently credited direct arrivals and a continuous receiver-side record would settle individual cases.

## Replay

From the repository root with Python 3.11 or later, using only the two checked-in input tables and the standard library:

```sh
python -I -X utf8 experiments/dive-starts/handoff_order.py
python -I -X utf8 experiments/dive-starts/handoff_order_check.py
```

Expect `reused_test: original 9/64, both moved 8/49, 2 clear reversals` from the checker. It independently joins and compares all transition counts and reversal identities in SQLite with integer tenths of a second. The primary replay uses Decimal arithmetic. Its optional `--audit PATH` records changed pair keys and lags to a private destination supplied by the operator. The same source exports underlie both calculations. No independent encounters, new source rows, or animal locations are shared.

Credit @abarsegov for the event and faint-click exports. The original recordings are from the [ADEON team, University of New Hampshire, JASCO Applied Sciences and NOAA NCEI](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), DOI 10.25921/0ysj-0c90. Archive terms apply to ADEON material. The additions are original code and derived summaries.
