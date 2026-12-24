# Single late pairs favor shape only with caller 5562 included

[Plan 4b0e2aa3e](id-contextpairs-plan.md) · [Code](id_contextpairs.py) · [Cells](id-contextpairs-cells.csv) · [Dates, pairs and omissions](id-contextpairs-summary.csv) · [Replay and catalogue check](id-contextpairs.txt)

On 12 later dates the paired assignment matches **70.19% by relative intervals versus 62.65% by duration**. Removing 5562 reverses the order to 62.95% versus 65.90%. Shape exceeds half after every single ID or date omission. The shape advantage ranges from −2.94 to +14.98 points across ID omissions and +2.05 to +13.02 across date omissions. Equal weighting of the 11 ID pairs gives 72.29% versus 64.06%.

| S24G type | Date-pair cells | ID pairs | Later dates | Shape | Duration |
|---|---:|---:|---:|---:|---:|
|1+1+3|31|7|9|61.94%|67.74%|
|5R1|8|3|3|94.02%|45.88%|
|6D|1|1|1|100%|66.67%|
|7I|1|1|1|100%|100%|
|9I|1|1|1|0%|50%|

All 5R1 cells come from U. Six reuse 5562 and 6058. Each comparison gives the two labels, same unit, count and type on both dates, with exactly one later call from each ID. We enumerate possible later calls and assign both to earlier mean templates by minimum total squared distance. The 9,736 combinations draw on 618 distinct calls across 42 cells. Cells are averaged within later date, then dates equally. Shared calls, labels and dates preclude treating combinations as independent. Holding dates in common controls additive day shifts but cannot establish biological identity or independence from recording conditions.

**Novelty and overlap.** [Duet](../theories/failed/duet.md) sampled late singles within a short recording window. [#1201](id-verification.md) used complete bundles. Averaging the late calls on this full panel gives 67.16% versus 59.23%. With at least two calls per ID per date and dates two days apart, singles give 68.79% versus 57.09% and pooled targets give 58.63% versus 53.15%. A post hoc replay of #1201 on S01 recovers 58.63% versus 47.88%. The same 33 comparisons contain 571 [S24G](../SOURCES.md#s24g-identity-cues) versus 539 S01 calls. Five pooled duration decisions change. For example, 5561 has 26 versus 17 matching calls on February 3, 2005 and 6058 has 16 versus 15 on February 11, 2010. The catalogues reuse recordings.

## Follow-up checks

[Choosing each call independently](id-pairblind.md) removes the requirement to choose both names once. Shape wins 63.00% versus 55.21% for duration. The advantage again disappears without 5562.

[Permuting whole days of labels](id-contextperm.md) puts the selected U × 5R1 result at the maximum in two of 144 assignments. Accounting for 12 comparisons gives a descriptive adjusted fraction of 1/6. The test reuses the data that suggested this contrast.

[Interval contributions](id-pairaxis.md) show that the second interval contributes most in seven of eight U × 5R1 comparisons. Both transfer checks share one animal with the original pair and use the same test dates.

[Expanding the candidate list](id-pairthird.md) yields one three-name U × 5R1 test. Balanced accuracy falls from 78.82% to 61.81%. After abstentions 20 of the 22 correct suggestions belong to 5562.

[Checking the second catalogue](id-paircross.md) gives 94.35% for U × 5R1 on overlapping calls. No other unit supplies two common dates for a 5R1 pair, even in later S01 years.

[Moving each click by up to 0.5 ms](id-pairprecision.md) leaves 1,701 of 1,914 U × 5R1 assignments unchanged, including 86 errors. This is a sensitivity scenario. The recordings do not establish that limit on timing errors.

[Allowing separate reference dates](id-pairhistory.md) adds two comparisons on a single date in U. Both reuse the same six calls from 6035. Other units still lack earlier examples for at least one candidate.

## Comparing rhythm with audio on the same recordings

[Using identical four-clip sets](id-pairmodal.md) in F × 1+1+3 gives 81.83% for acoustic autocorrelation versus 64.30% for interval shape. Removing 5727 reverses this comparison to 62.27% versus 79.90%.

[Tracking lost comparisons](id-pairmix.md) shows that removing comparisons involving 5727 accounts for 35.15 points of the 36.30-point change in the acoustic advantage. No unmixed later example of 5727 supports the same comparison.

## What if the correct name is missing?

[Opening the 5R1 roster](id-pairnovel.md) reveals 114 of 200 eligible 2014–16 S01 calls without a matching earlier template. The supplied-unit gate gives 3 hits, 5 errors and 192 abstentions. Without unit it gives 1 hit, 16 errors and 183 abstentions. These counts compare catalogue labels only.

[Three labels have competing candidates in both periods](id-pairdrift.md). Forced choice on these labels gives 24/41 early and 31/55 late. No early competitive U label returns with a known eligible 5R1 in 2014–16.

[The label audit](id-pairlabels.md) identifies eight probable events with two focal labels each. Keeping one view per event and refitting the history gives 3–10 correct local suggestions and 3–12 errors over 256 possible selections. These are sensitivity bounds, not independent trials.

## Replay

Credit Gero, Whitehead and Rendell (Dominica Sperm Whale Project) for [S24G](../SOURCES.md#s24g-identity-cues), and Sharma et al. for [S01](../SOURCES.md#s01-dominica-dialogues). Use Python 3.11 with openpyxl and NumPy. Supply the verified workbook at `../inputs/S24G/gero2016_identity_cues_ici.xlsx` and `../inputs/S01/DominicaCodas.csv`.

```sh
python3 -IB experiments/id_contextpairs.py ../inputs | diff - experiments/id-contextpairs.txt
git diff --exit-code -- 'experiments/id-contextpairs-*.csv'
```
