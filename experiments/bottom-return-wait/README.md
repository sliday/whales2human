# A sperm whale sometimes clicks before its marked bottom echo returns

23 December 2026 · @SeiOkami with OpenAI Codex · [T-1793 follow-up #2279](https://github.com/DenisSergeevitch/whales2human/pull/2279) · [Parent theory](../../theories/current/click-stroke.md) · [Frozen plan](plan.md)

On one previously studied Azores deployment, **197 of 4,523** annotated bottom returns arrived more than 10 ms after the next clean click on the tag clock. This occurred in 20 dives of the same whale. If the clicks and echo credits are correct, strict waiting for the credited return fails in these cycles. The weaker question, whether the returned echo affects the following interval more than the preceding one, remains unresolved.

## Timing order

We linked each original bottom-track knot to one emission in both cleaned click lists, then checked the neighboring clicks agreed within 1 ms. The two lists are views of the same deployment. Both adjacent gaps had to fall within 0.20–2.50 s. No trace was interpolated.

| Echo arrival after the next click | Returns / 4,523 | Dives represented | Count after deleting one dive |
| --- | ---: | ---: | ---: |
| Any positive margin | 202 | 21 | 159–202 |
| More than 10 ms | 197 | 20 | 155–197 |
| More than 25 ms | 194 | 20 | 153–194 |

The largest reversal is at dive 23, clean click 69, bottom track 1, knot 2. The marked return delay is 851.3 ms and the next gap is 441.9 ms. The return comes 409.4 ms after the next click. Deleting dive 23 leaves a maximum reversal of 370.4 ms. Dive 19 contributes the largest count, 42 of the 197. The replay gives each dive's count and deletion results.

There were 4,826 bottom knots. The join collapsed nine identical marks and excluded five emissions carrying ten distinct conflicting marks. Of the remaining 4,807 emissions, two fell outside the dive limits and 282 failed the regular-gap screen, yielding 4,523. Dives 17 and 18 supplied no bottom tracks. These counts describe the screened marked returns. A different earlier return could have governed the click, and the archive's labels do not establish the source of the reflection independently of their annotation.

## Adjacent gap comparison

The 300 ms landmark admitted 2,263 comparisons in 207 two-minute cells across 20 dives. From 4,523 chronology events, 2,024 failed the landmark, 141 lacked the specified earlier history, 61 failed sensor length in dive 27, and 34 failed the cell or dive count. The central 90% of marked delays spanned 200.27 ms. After accounting for two-minute cells, earlier pace, depth and pitch, the remaining delay RMS was **3.24 ms**, below the planned **10 ms** minimum.

| Weighting and adjustment | Following gap | Preceding gap | Following minus preceding |
| --- | ---: | ---: | ---: |
| Pooled, unadjusted | −10.93 | −24.33 | +13.41 |
| Equal dives, adjusted | −17.04 | +1.75 | −18.79 |

Slopes are ms of click interval per 100 ms of return delay. The adjusted directional slope has a descriptive dive-block interval of −119.66 to +93.83 and residual-rotation fraction 0.624. Its sign turns positive when omitting dive 12 or evaluating pitch 2 s earlier. The context-model squared error on the following gap changes from 0.006175685 to 0.006175380 s² when adding delay, on the same rows used to fit it. The conditional comparison does not establish that a shared periodic process explains the timing. Track visibility, later selection of echo marks, and the single encounter limit interpretation.

**Next test.** Obtain new animal-borne recordings with waveform-verified emitted clicks and credited bottom and prey returns, synchronized pitch, and enough differences in return delay within the same local movement and search conditions. That would test whether the next interval changes with return timing and whether other echoes explain cases where the bottom return arrives later.

## Replay and credit

Use the three pinned sw17_196a MAT files from the CC0 1.0 [Dryad v1 release](https://doi.org/10.5061/dryad.tqjq2bvwg) or [Zenodo mirror](https://zenodo.org/records/3981161). Credit Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen and their [2020 article](https://doi.org/10.1098/rsbl.2020.0134). [Source use](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure). Python 3.11, NumPy 1.26 and SciPy 1.16. Use an existing private directory for the case output.

```sh
python -I experiments/bottom-return-wait/score.py INPUT_DIR --cases PRIVATE_TSV
python -I experiments/bottom-return-wait/check.py INPUT_DIR
```

The separate script scans the source click lists directly and fits the weighted contrast with a different least-squares formulation. It reproduces the main chronology counts, the strongest counterexample and the directional slope. The first scorer attempt stopped on a non-scalar original dive label. Comparing the complete source labels resolved the error before the first score, as the plan required. No eligibility or decision rule changed. The final replay computes the planned descriptive bootstrap and rotation even though the variation gate fails.
