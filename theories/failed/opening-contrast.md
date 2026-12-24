# T-2409 · Which ending did the opening predict?

Exploratory · @lwroo · [#2409](https://github.com/DenisSergeevitch/whales2human/pull/2409) · [Replay plan](../../experiments/opening-contrast/plan.md)

For five-click codas, we estimated the log of the last gap. Splitting the table by which of the first two gaps was longer **reduced squared error on recording means but did not reduce it on deviations from those means**. Overall error fell in both years. A recording can contain a distinctive mix of calls. This comparison scores the size of the errors, not how often the table ranks two calls correctly.

## Same calls, two scores

Take the log of the gap between clicks four and five. Predict it using a table indexed by the sum and imbalance of the first two gaps. Now split each cell by which gap came first, shorter or longer. Neither model sees the recording label. For each recording, mean squared error equals the squared mean error plus the variance of the errors. The second term measures how well the prediction tracks departures from that recording's mean. It uses test means for scoring only.

| Test year (train on the other year) | 2019 | 2020 |
|---|---:|---:|
| Complete fives / recordings / dates | 1,647 / 97 / 26 | 1,934 / 74 / 26 |
| MSE using log mean opening gap | .260160 | .186228 |
| MSE without → with order | .190250 → .138785 | .148210 → .126475 |
| Reduction in MSE (date SE) | .051465 (.01887) | .021735 (.02038) |
| Part from recording means | +.055716 | +.024168 |
| Part from within recordings (date SE) | −.004251 (.00278) | −.002433 (.00572) |
| Within recording × table cell instead | −.008066 | −.008426 |

Dates have equal weight, then recordings within dates, then calls within recordings. The final row uses a different partition, not a third term. The standard errors assume independent dates and fixed training. Removing 1 February 2020 turns that year's within-recording difference slightly positive (+.000535). Within recording **and** cell the difference stays negative after dropping any one test date in either year. A one-call group contributes zero to that comparison.

## How much could a shuffle remove?

The original test failed. The gains of **27.05% and 14.66%** fell below the 95th percentiles of 199 shuffles with refitting (29.06% and 16.47%). We did not pursue confirmation in a new archive. With the same splits and weights, we also fitted least squares with an intercept, log sum and absolute log ratio. Adding the order sign and its interactions with both predictors gave gains of −4.64% and +7.29% against that linear baseline. The table's gain is not a property of order alone.

Only the shorter-first versus longer-first label moves, within recording and cell. In 2019, 813 test calls could change label; in 2020, 1,202 could. A random shuffle changes only 14.03% and 19.10% of test weight in expectation. Many groups have just one label. Even where labels move, the group can retain its average prediction.

| Worst possible gain over the unsplit table | 2019 | 2020 |
|---|---:|---:|
| Reassign test labels only | +23.31% | +11.73% |
| Reassign training and test labels and refit | +19.36% | +7.64% |

The [exact calculation](../../experiments/opening-contrast/plan.md#follow-up-after-seeing-the-gains) asks how badly the table can do under those constraints. It does not measure chance. Holding training fixed, even the worst assignment preserves over half the observed improvement after any single test-date omission. **That assurance fails with refitting.** Omit 12 March 2020: the observed gain is 6.59%, the fixed minimum 3.41%, the refitted minimum −1.21%.

A large guaranteed gain does not rule out a real difference between calls. For example, a model can predict the right direction but exaggerate a small difference enough to increase squared error. Nor does a high floor prevent a shuffle test from detecting a small effect above it. The shuffles here are descriptive: calls within a cell can differ in type and exact timing.

## Was the change in prediction too large?

Following [the recount by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/2409#issuecomment-8025294882), we checked how far the split table moved each prediction. Within recordings, the change pointed in the right direction on average but overshot in both test years.

In `direction`, take the baseline error `e` and the split error `f`. Set `d = e - f`, the change in prediction. Subtract the group mean from each of `d` and `e`, then compute `sum(w*d*e) / sum(w*d*d)` with the original test weights. The full change reduces squared error only when this slope exceeds .5.

Grouping by recording gives .414 and .453 (2019 and 2020). Grouping by recording and cell gives −.049 and −.075. Using the observed log gap instead of the baseline error gives .232 and .098 within recordings: the baseline itself varies across cells. These slopes describe the same test calls. We did not test a rescaled predictor on new data.

## Reproduce the table comparison

[Vachon, Hersh, Rendell, Gero and Whitehead (2022), S28V](../../SOURCES.md#s28v-caribbean-repertoires), [acoustic data v1](https://doi.org/10.6084/m9.figshare.19732274.v1), CC BY 4.0. Observations by the Dominica Sperm Whale Project and the 2019–20 eastern Caribbean survey teams; coda catalogue by the authors. Download the [workbook](https://ndownloader.figshare.com/files/35056751) outside the repository. From the repository root, with Python 3.12+ and NumPy (tested with 3.14.9 and 2.5.5):

```sh
python3 -I experiments/opening-contrast/opening_replay.py /path/to/FULL.xlsx --dates
```

The program checks the file hash, tests the bounds by enumeration on 25 small cases and prints JSON. Expect 6,181 rows, excluding 92 by length, 3 by gap validity, none by rounding or duplication, then 203 by date, 87 by location and 10 by shared time stem. Of 5,786 calls in 309 recordings, 3,780 are fives and 3,581 meet the recording minimum. The replay covers the tables, not the secondary linear fit or earlier exploratory screens. A separate implementation read the workbook and checked the scores; this is not new field evidence.

The archive gives annotated gaps, not independent checks on call boundaries or identities. Selection requires a complete ending. No listener or subsequent action was measured. Before spending new encounters on this idea, train on within-recording differences and beat both a zero difference and a flexible order-free model on matched openings. Use independently identified callers and boundaries. A gain on recording means alone would not pass.
