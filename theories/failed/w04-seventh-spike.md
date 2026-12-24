# W04 · Is there a special continuation at the seventh click?

@SeiOkami · [#1910](https://github.com/DenisSergeevitch/whales2human/pull/1910) · 2026-12-23 · [W04](../../discoveries/fourth-click.md)

**The date-equal contrast is negative, but the pooled contrast is slightly positive.** Across the five dates with both classes at risk at every stage, sharp-minus-mild continuation-rate differences were +0.001 at 4→5, +0.574 at 5→6, +0.117 at 6→7 and +0.244 at 7→8. The frozen date-equal localization contrast, `L=RD(6→7)−mean(RD(4→5),RD(5→6),RD(7→8))`, was **−0.156** and stayed negative after each date deletion (−0.302 to −0.025). The pooled-call localization contrast was **+0.035**. March 2 alone gives `L=+0.151` and supplies 41 of 56 sharp calls; the other four dates have only 1–4 sharp calls at risk for 6→7. The sign therefore depends on weighting, and these reused observations do not establish a general seventh-click effect.

## Rule and observed counts

The [plan](../../experiments/w04-step-hazard-plan.md) was committed before scoring and uses the seven already-examined W04 S01 development dates. It requires the first two gaps to be at least 220 ms and the third in [15, 160) ms; sharp means `6 × gap 3 < gap 1 + gap 2`. The risk set for stage j contains eligible annotated calls with at least j clicks; the event is one more click. A call enters stages 4→5, 5→6, 6→7 and 7→8 only while its annotated count reaches that stage. Another row's mark within strictly less than 2 ms of any of the first four marks excludes that prefix. There is no peer matching.

Of 2,490 rows, 41 had fewer than four clicks, 2,042 failed the opening gate, 45 had a competing prefix mark through click four, and 362 remained (56 sharp, 306 mild). Five dates had both opening classes at risk for all transitions: 2014-04-16, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. 2014-04-24 had no eligible opening. 2014-04-29 had one sharp five-click call and six mild calls; its sharp class has no 6→7 risk set, so it is omitted from the primary localization contrast. The sharp call is S01 row `sw119b001_1020` at `TsTo=1042.94 s`.

| Transition | Sharp next / at risk | Mild next / at risk | Equal-date rate difference |
| --- | ---: | ---: | ---: |
| 4→5 | 56 / 56 | 305 / 306 | +0.001 |
| 5→6 | 36 / 56 | 34 / 305 | +0.574 |
| 6→7 | 26 / 36 | 16 / 34 | +0.117 |
| 7→8 | 16 / 26 | 8 / 16 | +0.244 |

The pooled call-weighted rates are descriptive and give differences of +0.003, +0.531, +0.252 and +0.115 in transition order. Date-equal estimates answer the frozen comparison; the stages contain different, progressively selected risk sets. The 5→6 difference exceeds 6→7 under both date-equal weighting (+.574 vs +.117) and pooled weighting (+.531 vs +.252). The date-specific localization contrasts are +0.429, +0.151, −0.346, −0.679 and −0.333, in date order from the table above. The 5→6 difference is positive on all five common dates. The 6→7 difference is positive on two, zero on two and negative on one. Transition failures are fully counted in the table: at 4→5, 0/56 sharp and 1/306 mild fail; at 5→6, 20/56 sharp and 271/305 mild fail; at 6→7, 10/36 sharp and 18/34 mild fail; at 7→8, 10/26 sharp and 8/16 mild fail.

The rows below give each date's four transition differences with both risk-set denominators. `S` and `M` are sharp and mild successes/risk-set size; `Δ` is the sharp-minus-mild rate difference. `NA` means one class had no call at risk.

| Date | 4→5 · S / M; Δ | 5→6 · S / M; Δ | 6→7 · S / M; Δ | 7→8 · S / M; Δ |
| --- | --- | --- | --- | --- |
| 2014-04-16 | 2/2 vs 7/7; +.000 | 1/2 vs 2/7; +.214 | 1/1 vs 1/2; +.500 | 1/1 vs 1/1; +.000 |
| 2014-04-24 | no eligible calls | no eligible calls | no eligible calls | no eligible calls |
| 2014-04-29 | 1/1 vs 6/6; +.000 | 0/1 vs 1/6; −.167 | 0/0 vs 0/1; NA | 0/0 vs 0/0; NA |
| 2015-03-02 | 41/41 vs 203/204; +.005 | 25/41 vs 23/203; +.496 | 16/25 vs 7/23; +.336 | 10/16 vs 4/7; +.054 |
| 2015-03-19 | 2/2 vs 19/19; +.000 | 2/2 vs 4/19; +.789 | 2/2 vs 4/4; +.000 | 2/2 vs 3/4; +.250 |
| 2015-03-26 | 6/6 vs 66/66; +.000 | 4/6 vs 3/66; +.621 | 3/4 vs 3/3; −.250 | 2/3 vs 0/3; +.667 |
| 2015-03-31 | 4/4 vs 4/4; +.000 | 4/4 vs 1/4; +.750 | 4/4 vs 1/1; +.000 | 1/4 vs 0/1; +.250 |

**Correction after reviewer inspection.** The first scorer version screened a prefix against every other-row mark, including marks later than the fourth focal click. This contradicted the frozen as-of-click-four rule. The final implementation requires a competing mark to be no later than the fourth focal mark and retains valid prefix marks when a row has a later invalid interval. A schema audit found no invalid ICI values in the 2,490 input rows. Eligibility changed from 352 (55 competing) to 362 (45 competing), adding 10 rows (2 sharp and 8 mild); all five common dates remained the same. The primary localization contrast changed from −0.149 to −0.156 and stayed negative. No other rule changed. The independent recount applies the corrected bound.

**Post-score owner-review diagnostic.** The table above adds per-date transition differences and denominators, including dates omitted from the common-date contrast. It confirms that 29 April has one sharp five-click call and therefore no sharp 6→7 risk set. March 2 has 41 of the 56 sharp calls, while each other date has 1–4 sharp calls in the 6→7 risk set. The pooled L of +0.035 and March 2 L of +0.151 show why the primary date-equal negative result must not be read as a stable population sign. This added breakdown does not change the frozen primary contrast or threshold.

## Interpretation and limits

This does not explain the original W04 association or overturn its binary reach-seven result. Under equal date weights the sharp-opening continuation advantage is not concentrated at the sixth-to-seventh transition, but the small positive pooled contrast and March 2 result show sensitivity to date weighting. Because each transition conditions on having reached the previous one, later-stage risk sets can differ in composition. The data are reused and exploratory; the dates may include the same whales, and the S01 marks are retrospective. A convention that annotates a seventh click or coda boundary selectively could still affect the counts. This analysis has no independent raw-audio boundary adjudication, no identified listener, and no causal or biological replication claim.

The first scorer and independent `Fraction`-based all-pairs recount agree on the 2,490-row input, all screening and transition counts, all five common dates, and rate differences and leave-one-date-out contrasts to the printed nine decimals. Commands and source checksum are in the [replay instructions](../../experiments/README.md#w04-stepwise-continuation-contrast). Source: Sharma et al., Project CETI and DSWP [S01](../../SOURCES.md#s01-dominica-dialogues); only the Zenodo mirror lists CC BY 4.0. The pinned GitHub table has no separate dataset license identified, and no source rows or audio are redistributed.
