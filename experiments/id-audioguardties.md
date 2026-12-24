# Tied anchors can remove 223 broad hits at frozen cutoffs

The original 595 correct issues on 1,753 broad slots can fall to **372** or rise to **598** when each clip takes one consistent tied lag throughout evaluation. No broad slot admits an incorrect name under these fixed cuts. Only 368 issues are individually guaranteed. The 602 individually possible hits cannot occur together.

| Panel | Slots | Stable named offers | Stable refusals | Original hits | Joint hit range | Original errors | Joint error range |
|---|---:|---:|---:|---:|---:|---:|---:|
| Broad |1753|368|1151|595|372–598|0|0|
| Unmixed |34|15|16|11|11|6|4–7|
| Six-query roster within broad |348|245|103|245|245|0|0|

The separately calibrated unmixed panel has four mandatory outsider errors on clips 241, 243 and 244. Two more are possible on 235 and one more on 243. All 11 hits are fixed. Neither panel admits any wrong member assignments. The six-query roster reproduces every decision from audioguardalign d9fa58e71.

## Dependence and dates

Only six clips affect broad offers. January 23 references 22, 28 and 33 affect 23, 15 and three slots respectively. February 3 queries 235, 236 and 243 affect 82, 82 and 37. These counts overlap. February 3 permits 366–592 hits across 1,683 slots. February 7 permits 3–9 across 70. Date extrema need not be jointly attainable. Only 235 and 243 affect unmixed offers, all on February 3.

The [planned audit](id-audioguardties-plan.md) reconstructs x39 from every distinct tied center set of [markambiguity b5058e110](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) (save in `../inputs/`) and enumerates all three-role products per slot. Each raw offer is checked against audioguardreject 0d75c01c7. For joint bounds, shared clips take the same lag in every slot. Exact elimination of shared variables is checked against direct replay of all 64 effective broad assignments and four unmixed ones. Lag-equivalent choices have identical effects. Ranges are separate objectives over observed alternatives, without probability weights.

**Calibration remains frozen.** Earlier clips that also contributed to the historical medians could change those cuts under another alignment. The result only tests evaluation at original audiopeakcut e169736df thresholds. Catalogue labels, timing and reused clips limit inference.

[Code](id_audioguardties.py) · [Slot possibilities](id-audioguardties-slots.csv) · [Clip roles](id-audioguardties-clips.csv) · [Bounds by day and query](id-audioguardties-summary.csv) · [Direct replay](id-audioguardties-checks.csv). The duration panel is broad. A dash in the offer set means refusal.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardties.py ../inputs
```
