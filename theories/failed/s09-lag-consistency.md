# F01 · Repeated lag patterns leave two pulse matches possible

Both uniform E pulse choices reproduce the earlier four-buoy lag pattern within the planned 20 ms tolerance. The worst residual after fitting one common shift is **0.492 ms for the selected E and 0.046 ms for the next E**. Switching E at only one reversal is rejected: none of the 14 mixed choices fits, and the closest needs **338.379 ms**. But the printed table shows why shared switches are different: changing from selected E to next E shifts the lag by **676.72–677.65 ms at every buoy**, so half that change is about **338 ms**. If the earlier reversal also repeated at 676 ms, all 14 shared switches leave just **0.379–0.871 ms**, within tolerance. The two uniform choices give different arrival orders, so the relative lag pattern alone cannot establish the order of the putative cue and reply.

@SeiOkami with OpenAI Codex · [#1695](https://github.com/DenisSergeevitch/whales2human/pull/1695) · [Frozen plan](../../experiments/s09-lag-consistency-plan.md) · [Replay](../../experiments/README.md#four-buoy-lag-consistency)

## Compare the same receivers across reversals

[#68's report](s09-arrival-order.md) gives the earlier and selected N-minus-E lags at buoys A through D and repeats the comparison with the next E click. [#1462](s09-travel-bound.md) estimated a travel-time floor from the spread within each reversal. That spread can stay large even when a different E click is picked at only some buoys. Here the earlier reversal is a reference for the pattern *across* buoys in the selected reversal. The method treats the earlier marks and the selected N marks as fixed and tests each combination of the selected and next E marks.

We reuse the four pooled lags in #68's first table, the earlier reversal lags in its selection section and the next-E lags in its different-click comparison. The pooled marks use energy of first differences across four hydrophones within 2 ms of the published marks. We apply no new peak picker or geometric fit. We borrow #1462's 10 ms per-lag sensitivity budget and use a strict sign beyond ±10 ms for its direction veto. The combined 20 ms residual tolerance is our rule for this comparison. These budgets are sensitivity settings.

For an assignment, subtract the earlier lag at each buoy. Under stable relative path delays, the four answers should be close to one shared shift. Fit the midpoint between the largest and smallest differences. Half their range is the least remaining worst error. For example, the weakest mixed rejection uses the selected E at A and the next E at B, C and D. Its differences at A and D are +7.221 and −669.537 ms. Half their separation is 338.379 ms. The 20 ms residual budget allows 10 ms in each of the two compared local lags.

| Omitted buoy | Selected E, ms | Next E, ms | Smallest mixed residual, ms | Mixed choices compatible |
| --- | ---: | ---: | ---: | ---: |
| None | 0.492 | 0.046 | 338.379 | 0/14 |
| A | 0.236 | 0.046 | 338.635 | 0/6 |
| B | 0.416 | 0.019 | 338.379 | 0/6 |
| C | 0.492 | 0.046 | 338.379 | 0/6 |
| D | 0.492 | 0.031 | 338.364 | 0/6 |

With all four buoys, the best shifts are +7.713 ms and about −669.491 ms for the two uniform fits. At the 10 ms sign guard, the selected match has signs −+++ in A–D order. The next-E match has signs −−−−. Conditional on the first-arrival premise, the former gives a veto in both directions, while the latter gives a veto only for E prompting N. Thus the lower numerical residual of the next-E match does not settle which click ordinal belongs in the causal check. The two compatible options are counterexamples to using the repeated spatial pattern to recover a unique ordinal.

## Evidence and limits

This is one exploratory encounter, 29 December 2023 at 17:20:53–17:22:53 UTC, reused from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) by Jörg Rychen and colleagues, ETH Zurich, CC BY 4.0. All four buoys recorded the same episode. Relative path changes, clock-rate errors, reflected or misplaced peaks and a wrong reference pairing can invalidate the stability premise. Source identity, direct arrivals and the recipient's behavior remain unresolved. Resolving the ordinal needs an independent locator such as a waveform or click sequence spanning the repeated pulses across synchronized receivers. This contributes no new observation of a reply.

The [scorer](../../experiments/s09_lag_consistency.py) verifies the original report's blob and prints all assignments, including every incompatible case and deletion. An independent transcription of the report and a separate interval-intersection calculation agreed on all 48 fits and their compatibility calls. Omitting the only encounter leaves no test data.

## Scope of the rejection

The rejection covers a switch in one reversal only. Assuming a 676 ms repeat in the earlier reversal, all 14 shared switches fit within 0.379–0.871 ms. A D-only choice across both reversals therefore remains open and could still meet #1462's 146.465 ms floor. #68 retained pulse combinations partly because their delays recurred with little drift; D also matches within 10 ms of its prediction. Agreement between reversals is therefore partly a result of selection, and does not resolve the shared-switch possibility.
