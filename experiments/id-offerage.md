# One new name accounts for 138 of 156 late errors

[Plan c365c5f54](id-offerage-plan.md) · [Code](id_offerage.py) · [Offers](id-offerage-offers.csv) · [Coverage and expiry](id-offerage-summary.csv) · [Date omissions](id-offerage-omissions.csv) · [Shared cells](id-offerage-cells.csv) · [Standardization and omissions](id-offerage-standard.csv)

The unfiltered #2333 shape gate proposes 141 correct names out
of 232 before 2011 and 23 out of 179 in 2014–16. Proposal coverage
is almost identical (232/1,508 and 179/1,168). The mix changes
sharply. Missing-template queries contribute 15.52% of early offers
and 80.45% of late offers.

| Recorded name | Early right / offers | Late right / offers |
|---|---:|---:|
| In earlier unit/type/count gallery | 141/196 | 23/35 |
| Seen earlier only outside this cell | 0/27 | 0/4 |
| First eligible date | 0/9 | 0/140 |

On March 2, 2015 all 138 suggestions for newcomer 5586 are wrong.
For 1+1+3 the gallery offers 5719 on 36 calls and 5720 on 100.
It offers 5720 twice more on 5R1. Both candidates were last seen
320 days earlier. Dropping this date with forecasts fixed leaves
23/41 late hits (56.10% vs early 60.78%). Among enrolled names
precision changes from 71.94% to 65.71%, on just five late offer
dates. These are catalogue errors without independent caller truth.

## Limited overlap

Each shared cell gets the smaller of its two offer counts as weight
for both eras. Dates and retained offers are counted before weighting.
Lag means days since the suggested ID's last eligible same-cell call.

| Matching fields added in order | Cells | Early / late offers | Common weight | Early / late precision |
|---|---:|---:|---:|---:|
| Unit, type, clicks | 9 | 149 / 18 | 17 | 55.11% / 22.35% |
| Exact roster size | 7 | 75 / 13 | 13 | 61.89% / 15.38% |
| Lag bands 1–30, 31–365, over 365 | 6 | 36 / 11 | 9 | 52.78% / 22.22% |
| Exact lag | 0 | 0 / 0 | 0 | unavailable |

The lag-band comparison spans six early and four late dates.
It still weights missing names at zero early and one third late.
Restricting to enrolled names leaves seven early and eight late
offers with weight six. Both score 33.33%, but the late minus early
gap spans −50 to +50 points on single date omissions. No open
stratum matches through roster size. The comparison cannot identify
a general change with age of the template.

## A year-long expiry fails

Withhold existing offers older than 365 days without replacement.
Early precision rises to 106/160 (66.25%), sacrificing 35 hits and
preventing 37 errors. Late precision falls to 7/147 (4.76%),
sacrificing 16 hits and preventing 16 errors. All 138 errors for
5586 survive. Excluding that single day leaves 7/9 hits under expiry.
No alternative cutoff was selected. [S01](../SOURCES.md#s01-dominica-dialogues)
from Gero and colleagues supplies the labels, unit and type. Repeated
calls from one date cannot establish biological change.

[Annotation check](id-offerlabels.md) finds no disputed dual credit under either screen in the relevant templates. All 333 test calls come from a single tag. This does not independently confirm the source.

[Deleting each training date](id-offerstable.md) leaves 55 correct names among 73 offers on 2,676 queries. Only two offers survive after 2010 and both are wrong. All 138 March 2 errors are removed by insufficient reference coverage alone.

[Post hoc margin controls](id-offermargin.md) show one extra hit for deletion stability over distance divided by radius (55 versus 54) at the same retrospective daily type quotas. Removing 11 February 2010 eliminates that advantage.

[Catalogue comparison](id-offerexternal.md) finds all 78 S24G dates and all 4,116 timing records already represented in S01. Of 1,406 common queries, 69 have the same stable offer in both. These recordings cannot provide independent validation.

[Fixed acceptance set](id-offerprior.md) gives 56 correct names using historical frequency alone on the same 73 calls, versus 55 using shape. All 1,600 reallocations of issued names within date, unit, type and count preserve the 55 hits. This holds abstentions fixed.

[Predicting type](id-offerblindtype.md) from earlier days with unit supplied recovers 2,128 types versus 1,745 for historical plurality. Both produce 56 stable correct names, all before 2011.

[Moving abstentions as well](id-offerslots.md) gives 55 hits versus 38.30 expected. Three dates involving 5562 account for 15.84 of the 16.70 excess. Only four cells permit variation, each with a single proposed name. Repeated calls limit interpretation.

[Without unit or type](id-offerglobal.md) the historical shape gate produces 62 correct and 179 incorrect names. Of those errors 125 cross social units. Date stability retains 22 correct and 23 wrong names.

[Keeping repeated labels together](id-offerblocks.md) limits the selection contrast to five IDs. Allowing independent relabeling by date gives 144 arrangements. Keeping each label consistent across dates leaves only four, including the observed one.

## Replay

Use Python 3.11 from the repository root with Sharma et al. and DSWP’s S01 file at `../inputs/S01/DominicaCodas.csv`. The script verifies its checksum and regenerates the five CSV tables.

Run `python3 -IB experiments/id_offerage.py ../inputs`.
