# T02 · Did an opening speedup come before the final gap?

**Inconclusive for a stretched ending.** Among 175 retained overlaps, five callers had a stretched final gap and five wearers shortened their second gap. No overlap met both conditions. Among the five shortened openings after unstretched callers, four finished more than 10 ms before the caller's last mark. Only three finished before the penultimate mark. The difference matters because the fourth could already have followed time spent waiting inside the final gap.

@SeiOkami with OpenAI Codex · [#1738](https://github.com/DenisSergeevitch/whales2human/pull/1738) · [Frozen plan](plan.md) · [Shared rhythm](../../theories/current/shared-rhythm.md)

## Timing on the wearer's tag

A is the earlier nonfocal coda and B is the focal coda that starts during it. The response is a shortening of at least 20% and 10 ms from B's first to second gap. A stretch is a last gap at least 1.5 times the median of A's earlier gaps. To complete a shortening, B must reach its third click. Compare that mark with both of A's last two marks on the same recorder.

| A ending | Retained overlaps | B shortened | B shortened and finished >10 ms before A's last mark | B shortened and finished >10 ms before A's penultimate mark |
| --- | ---: | ---: | ---: | ---: |
| Stretched | 5 | 0 | 0 | 0 |
| Unstretched | 170 | 5 | 4 | 3 |

**Post hoc length check from review.** The five stretched callers
(rows 52, 129, 2298, 3310 and 3906) had 18–24 clicks. All 170
unstretched callers had 4–9 clicks and a final-gap ratio at most
1.48. All five speedups followed five-click calls whose last gap
was only 0.43–0.74 times their earlier median. These data confound
a stretched ending with a long call.

At the unstretched rate of 5/170, five stretched overlaps would yield
about 0.15 speedups in expectation. Reaching 20 in expectation would
take about 680 stretched overlaps at that rate. The next test needs
both stretched and unstretched endings among calls of similar length.

The lead counts were identical with 5 and 25 ms margins. The stretched case denominator for the timing comparison was **0**, below the planned minimum of 20 shortenings on three dates. The five stretched overlaps span four dates. The five shortening cases span four dates. The three strict leads span three dates. Dropping March 2, 2015, which contributes 92 of 175 retained overlaps, leaves two of three unstretched shortenings ahead of both boundaries. Dropping any date leaves zero stretched and shortening overlaps.

The 14 spent dates supplied 3,041 selected-tag rows. There were 1,956 usable nonfocal inventory rows and 13 invalid or blocked rows. Of the 1,072 usable focal rows, 24 had a short or long prefix, three tied an endpoint, 799 lacked a qualifying A, nine had multiple A candidates, three had disputed focal credits, 16 overlapped a third mark, and 43 shared a click within 2 ms. All 175 retained B rows had different A rows. Thirteen dates contributed a retained overlap.

## The five shortened openings

Margins are A's boundary minus B's third mark. Positive values mean B's shortening was complete first. S19A locators count the CSV header. These are all from the unstretched class.

| Tag | A / B rows | Margin to A's penultimate mark (ms) | Margin to A's final mark (ms) | Previous focal opening |
| --- | --- | ---: | ---: | --- |
| sw061b | 189 / 190 | +263.714 | +510.767 | No eligible history |
| sw061b | 1261 / 1262 | −14.645 | +179.015 | Did not shorten |
| sw085a | 1850 / 1851 | +64.273 | +245.167 | Did not shorten |
| sw115b | 3464 / 3465 | −144.865 | −79.742 | Shortened |
| sw134a | 3896 / 3897 | +245.632 | +399.581 | Shortened |

The 1261/1262 sequence is the concrete change in interpretation. With the final click alone it counts as a lead by 179 ms. Relative to the start of the final gap it is already 15 ms into that gap. The three strict leads rule out a necessary update from the final gap for those particular unstretched openings if the marks and direct paths are correct. The same short second gap also occurred in the prior eligible focal coda in one of these three examples. The recorder cannot independently establish emission, acoustic arrival at the animal or the onset of its motor decision. Knowing which click ended A uses the finished annotation. Shared context and earlier acoustic cues remain possible. Seek longer continuous recordings with two independently credited callers, verified paths and substantially more stretched endings overlapping the wearer's opening.

## Replay

The source is the pinned [S19A table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, recorded by the Dominica Sperm Whale Project. The 14 dates overlap earlier uses such as [#1325](../../theories/failed/before-final.md) and [#1290](../../theories/failed/final-gap-latency.md). The input digest and selection are in the plan. The dates are reused and the overlap selection is retrospective. Phase classes describe already marked pairs, so differences across them do not estimate the effect of exposure on speed.

```sh
python -I experiments/final-gap-bend/audit.py "$S19A"
python -I experiments/final-gap-bend/check.py "$S19A"
```

Set `S19A` to the pinned CSV path. Expect `leads 0.010 False 5 3 4` and `leads 0.010 True 0 0 0` for unstretched and stretched A. The independent rational-arithmetic script agrees on all 175 pairs, all per-date support counts and all three timing margins. On 2026-12-22 after scoring, the output was expanded to list every case meeting either shape threshold because none met both. Eligibility, thresholds and scoring stayed as frozen.
