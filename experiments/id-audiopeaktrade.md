# A nearly perfect outsider ranking leaves many name errors

For close reference peaks, native lag ranks the member higher in
**99.98%** of weighted comparisons but chooses the member's name
in **64.48%**. The predeclared collapse to half fails overall.
Across 1,055 comparisons there are 255 strict member ranking wins
with the wrong name, 64 name ties and two ranking ties, both also
name ties. The choice of weighting matters.

| Original #2540 weights | Rank | Name | Joint | Both strictly right |
|---|---:|---:|---:|---:|
| Close peak |99.98%|64.48%|64.47%|52.04%|
| Close cosine |89.82%|70.53%|67.15%|67.15%|
| Far peak |76.97%|97.31%|76.97%|70.91%|
| Far cosine |70.20%|96.19%|67.86%|67.86%|

Joint credit multiplies the two credits within each row. Each tie earns
half, a double tie one quarter. Strict joint success requires both
wins. The original weights average within earlier pair and query date,
then over pairs, then dates. Name ties carry 24.89% of the close peak
weight because February 7 has just one member and one outsider clip.

## Where the difference comes from

| Close query date | Rows | Peak name | Peak joint | Cosine name | Cosine joint |
|---|---:|---:|---:|---:|---:|
| Feb 1 |513|41.98%|41.98%|82.11%|82.11%|
| Feb 2 |243|90.17%|90.17%|19.27%|12.39%|
| Feb 3 |280|83.68%|83.65%|91.26%|84.62%|
| Feb 7 |19|42.11%|42.11%|89.47%|89.47%|

Removing February 2 gives 55.81% versus 87.25% joint credit for lag
and cosine. Removing February 1 instead gives 71.97% versus 62.16%.
For member 5560 lag earns 55.81% name credit versus cosine 87.57%.
For 5561 the figures are 91.70% versus 34.64%. Removing 5561 in any
role empties the close band. Without January 23 just 82 close rows
remain on one day. The unmixed subset has seven close rows on one
date and yields 65% versus 40% joint credit.

## Equal support

On the five member-date cells present in both bands, weight each
query date equally and then each member, query, outsider and reference
pair equally within its parent group. The resulting rates show a
tradeoff and reverse the original close joint comparison.

| Shared member-days | Rows | Rank | Name | Joint |
|---|---:|---:|---:|---:|
| Close peak |1,055|99.81%|77.81%|77.72%|
| Close cosine |1,055|87.47%|73.01%|65.10%|
| Far peak |5,154|96.87%|98.96%|96.87%|
| Far cosine |5,154|87.03%|92.42%|81.56%|

Requiring the same member clip, outsider clip, earlier date and rival
label across bands leaves only 54 cells for member 5561 on February 3.
Here peak ranking ties across bands at 98.46%, with name credit
92.05% close and 100% far. Separately, requiring both member labels
against one fixed close pair on one query date leaves only 36 rows
on February 3, with 100% peak joint credit. These selections cannot
establish an intrinsic cost of near peaks. Independent dates with
both labels represented and close alternatives outside 5561 are needed.

## Replay

[Plan](id-audiopeaktrade-plan.md) · [Code](id_audiopeaktrade.py) · [Scores, ties, support and omissions](id-audiopeaktrade-summary.csv)

The script checks audiopeakreject 544a227a9, audioabsent d9db9feeb,
#2534 components and #1754 profiles. The close band is the frozen
≤4 native sample difference. The code reproduces both ranking
credits and verifies name choices using the lag midpoint and squared
unit-vector distances. The same Dominica Sperm Whale Project materials
via Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and
Paradise et al. [S07](../SOURCES.md#s07-wham-clips) are reused.
Catalogue labels do not establish true source identity.

```sh
python3 -IB experiments/id_audiopeaktrade.py experiments/id-audioabsent-comparisons.csv ../inputs/id-audioindependence-components.csv experiments/id-audiopeakreject-trials.csv
```
