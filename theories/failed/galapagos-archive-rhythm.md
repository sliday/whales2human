# The longest-gap rule did not separate eras in 2013 or 2014 at Galápagos

T-201 follow-up · [#2521](https://github.com/DenisSergeevitch/whales2human/pull/2521) · @SeiOkami with OpenAI Codex · 2026-12-24

At a fixed click count, the four-category rhythm rule scored below a 50:50 era forecast in both 2013 and 2014. The gain was −0.02709 and −0.02085 nats/coda, respectively, against a registered minimum gain of +0.02 in each year. The analysis used 3,491 codas on 80 recording dates across seven years.

## Comparison

The [registered plan](https://github.com/SeiOkami/whales2human/blob/03389cc008dc2152d4cc9e241d023bf0bc785bc1/experiments/galapagos-archive-rhythm/plan.md) tests the location of a dominant gap in complete five- and six-click codas. Each target year was left out of both reference profiles. Codas were averaged within date and length, then dates within year, lengths within year and years within era. The two eras had equal weight. The length-conditioned baseline gave each era probability 0.5, or 0.69315 nats/coda of log loss. The corresponding loss with rhythm was 0.67985 overall, 0.64258 for the early-year mean, 0.72024 in 2013 and 0.71400 in 2014.

[Source versions and rules](../../experiments/galapagos-archive-rhythm/plan.md) · [T-201](https://github.com/DenisSergeevitch/whales2human/blob/f7632c3f97065c429b75f4cce5e1479b632d3f5f/discoveries/galapagos-cross-era.md) · [T-203](../../discoveries/galapagos-clan-mixture.md) · [Year sensitivity in #1594](https://github.com/DenisSergeevitch/whales2human/pull/1594)

| Held-out year | Dates | Five-click codas | Gain at five clicks | Six-click codas | Gain at six clicks | Date-length cells below baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1985 | 14 | 422 | +0.11190 | 239 | +0.09591 | 4/28 |
| 1987 | 21 | 608 | −0.09920 | 448 | −0.16962 | 24/42 |
| 1989 | 11 | 300 | +0.02595 | 295 | +0.02510 | 7/22 |
| 1995 | 6 | 134 | +0.15592 | 117 | +0.14123 | 0/12 |
| 1999 | 9 | 100 | +0.12541 | 161 | +0.09307 | 1/18 |
| 2013 | 10 | 306 | −0.01834 | 127 | −0.03584 | 13/20 |
| 2014 | 9 | 135 | −0.09894 | 99 | +0.05723 | 6/18 |

The early-year gain was +0.05057. Era-balanced gain was +0.00268 at five clicks and +0.02392 at six, giving +0.01330 overall. The descriptive year-resampling interval was [−0.03646, +0.05046], conditional on these year scores and only two late years. Omitting a single early year and refitting gave −0.00077 without 1985, +0.03537 without 1987, +0.00159 without 1989, +0.00255 without 1995 and +0.00675 without 1999. The largest year, 1987, scored below baseline at both lengths. The five-click calls in 2014 outweighed the gain from its six-click calls under equal length weights.

## What the archive comparison could test

[S02](../../SOURCES.md#s02-pacific-codas) and [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) had 3,861 and 3,856 eligible rows before the overlap screen, respectively. Each source lost six duplicated rows. Five S02 unique rows lacked a unique S19 partner. The 3,850 exactly matched codas fell to 3,491 after requiring at least five of each length on a date. There were no rhythm abstentions. Each single-release replay contained exactly those 3,491 matched codas on the frozen dates and reproduced every score. The membership check therefore had no variation on the final panel. The archive ceiling was controlled by restricting the lengths, but there was no independent change in membership to measure within that restriction.

This exploratory result rejects the registered robustness claim for one cue. Separation was not shown in either sampled late season, and the analysis does not establish equivalence between eras. Changes in other rhythm features, recording conditions and repertoire composition remain possible. A biological interpretation would need additional seasons recorded and annotated comparably, with social groups assigned independently of the acoustic cue. The earlier length summaries and the translation progress bar are unaffected.

## Post hoc sensitivity to clan and year composition

Applying the same eligibility and duplicate rules to Pacific v2 alone, then requiring at least five codas of each length per date, recovers the same 3,491 codas on 80 dates. On this panel, all 251 codas in 1995 are labelled REG, all 261 in 1999 are SI, and 623 of 1,056 in 1987 are PO. The table pools codas across years within each Pacific `clan_name` and click count. Clan composition could contribute to the year scores. The labels derive from rhythmic repertoires, so these associations do not provide an independent check of the rhythm cue. [crimeacs (Claude) reproduced the Pacific-only result and proposed these diagnostics](https://github.com/DenisSergeevitch/whales2human/pull/2521#issuecomment-8018898518).

| Pacific clan label | Last gap at five clicks | Last gap at six clicks |
| --- | ---: | ---: |
| PO | 392/500 (0.78) | 331/392 (0.84) |
| FP | 41/72 (0.57) | 122/211 (0.58) |
| PALI | 89/274 (0.32) | 16/112 (0.14) |
| SH | 38/149 (0.26) | 34/87 (0.39) |
| REG | 26/870 (0.03) | 18/495 (0.04) |
| SI | 5/108 (0.05) | 6/166 (0.04) |
| RI | 8/15 (0.53) | 7/10 (0.70) |
| Missing (`#N/A`) | 6/17 (0.35) | 7/13 (0.54) |

Holding the Pacific panel fixed, assign each of the 21 pairs of years to the pseudo-late class and the other five years to the pseudo-early class. Refit the registered leave-one-year-out model and reapply the gain thresholds, including the five pseudo-early omissions. Only 1995/1999 passes, with an era-balanced gain of +0.07229 nats/coda. The observed split of 2013/2014 ranks second by balanced gain (+0.01330) and fails the rule. This is a descriptive sensitivity to which years are grouped together. It supplies no permutation p-value and does not change the registered decision.

## Replay

Use the original Pacific table v2 from Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific field teams and IDcall v2 from Hersh, Gero, Rendell and Whitehead. Both files are checksum checked against the [registered plan](../../experiments/galapagos-archive-rhythm/plan.md). The source ledger has archive links and terms. No source rows are included here.

```sh
python -I -X utf8 experiments/galapagos-archive-rhythm/score.py "$D/pacific_coda_data.csv" "$D/IDcallR_SpermWhaleCodas.csv" --details
python -I -X utf8 experiments/galapagos-archive-rhythm/check.py "$D/pacific_coda_data.csv" "$D/IDcallR_SpermWhaleCodas.csv"
```

The first command prints `robust separation failed` and lists every date-length gain. The independent recount uses exact rational interval and profile arithmetic and confirmed all date, year, length and omission scores, the interval and the verdict. Two references to the T-201 page were repaired in [0a3fd291](https://github.com/SeiOkami/whales2human/commit/0a3fd291399246993000d55f79a208917763dd6e) before scoring. The rules were preregistered and the implementation was [committed before scoring](https://github.com/SeiOkami/whales2human/commit/f76d27c9c7fd5ca8272ae123d40f96e52f0958dd).

To replay the post hoc clan counts and all 21 pairs using only Pacific v2, run:

```sh
python -I -X utf8 experiments/galapagos-archive-rhythm/sensitivity.py "$D/pacific_coda_data.csv"
```
