# The nearest-example gain survives equal counts but fails within names

Equalizing the reference budget preserves the overall ranking advantage over normalized probability on these five dates. **It does not establish a reliable within-name signal.** When both predictions are the same name, a count-only ranking always ties. The profile model with original history then gives just 39.88% known above hidden, below both that tie and the 53.06% normalized ranking. The planned robustness condition fails.

## Identical comparisons within day and mask

Each percentage is the fraction of comparisons ranked in the right direction, ties half. Average within mask, then over masks within day, then equally over dates. Size favors the class with more prior references. Equal uses a common per-class count of 5–19 depending on history and mask. All 1,084 original predictions remain frozen. No threshold enters.

| Target and model | Probability | Size | All nearest | Equal nearest | Equal, same winner only | Same-winner dates |
|---|---:|---:|---:|---:|---:|---:|
| Known, full |42.70|43.04|58.56|58.83|56.49|3|
| Known, profile |48.03|43.09|58.77|59.71|39.88|5|
| Known, purged full |36.90|27.13|56.37|58.56|55.72|3|
| Known, purged profile |45.09|37.49|57.47|57.67|50.35|5|
| Correct, full |44.67|48.16|68.03|67.32|54.25|2|
| Correct, profile |47.23|46.99|67.10|68.00|48.35|3|
| Correct, purged full |40.33|38.21|67.80|68.40|55.60|2|
| Correct, purged profile |60.56|38.28|63.47|65.65|49.18|3|

Known versus hidden uses 1,412 pairs from 112 clips in eleven masks. Correct versus all errors includes wrong known proposals. The purged profile model has no correct winner on January 26 under the 5727 mask, leaving ten masks. For the full model, only February 3 and 17 have correct and incorrect proposals of the same name, five masks in total. Original history gives 1,289 such pairs from only 62 clips, of which 1,227 comparisons come from February 3. This is scant support. Within-name estimates use their own matched pair denominator.

## Omission and recording checks

* Without February 18, original full known ranking is 51.11% at equal counts versus 53.34% by size. Removing true 5703 from comparisons leaves three dates, 53.43% versus 60.67% normalized. Removing predicted 5561 from the original profile comparison leaves four dates, 44.71% versus 72.29% normalized. Fits stay fixed. All true-label, hidden-mask, predicted-label and date omissions are in the summary.
* With neither query in a mixed-label PCM component, known ranking ranges from 59.82% to 62.60% at equal counts (234 pairs, five dates). With both mixed it ranges from 52.61% to 56.07% (648 pairs, three dates). The other 530 are discordant. These strata have different support.
* Excluding all mixed components from the reference search alone retains every class. At three or seven examples per class, known rankings range from 56.99% to 58.93% and correctness rankings from 64.38% to 65.75%. The original scaling and prediction still use the corresponding fitted history. Clean denotes no observed mixed labels, without independent assignment evidence.

## Exact expectation

For different predicted names, draw independent uniform k-subsets within their reference banks. For the same name use one shared subset. Count strict wins by fixing the first nearest positive reference in distance order with index breaking ties. For that item and each additional selected item require negative-side distance strictly greater than this positive minimum. Choose the remaining k−1 items among eligible later indices. Reverse sides to count losses and split ties. The code uses integer combinations, checks both calculations against exhaustive small sets including ties, then averages probabilities. Shared subsets induce dependence between comparisons but leave expectations linear.

This extends audiosupport 373c99240. Galleryrare and galleryrange used another verifier and thinning within dates. Equal budgets here control candidate size in scoring, without balancing training, historical recording conditions or composition. The experiment cannot authenticate emitters.

[Plan](id-audiosize-plan.md) · [Code](id_audiosize.py) · [Budgets](id-audiosize-support.csv) · [Ranks and support](id-audiosize-summary.csv) · [Worst supported omission contrasts](id-audiosize.txt)

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiosize.py ../inputs experiments/id-audioindependence-components.csv experiments/id-audiosupport-scores.csv | diff - experiments/id-audiosize.txt
git diff --exit-code -- 'experiments/id-audiosize-*.csv'
```
