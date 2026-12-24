# The same planted train tends to fragment again on another background

[Plan](id-donortransfer-plan.md) · [Held-date predictions](id-donortransfer-predictions.csv)
· [Results and omissions](id-donortransfer-results.csv) · [Gain levels](id-donortransfer-levels.csv)

**History of the repeated insertion improved prediction on both
recorders.** Mean squared probability error (Brier loss, lower is
better) fell from 0.2049 for five other templates nearby in click
count to 0.0890 when mixed equally with the same template's prior
outcomes on other dates. Using the repeated template alone scored
0.0629. This predicts a tracker property of the same inserted audio
on different backgrounds. No new recordings of the same animal
are tested. Dates held out here need not precede the training dates.

## Support and clocks

Among 150 host recordings, 81 had the same donor file, train and
number of inserted positions on another host date. They span 33
host dates and 27 templates from 21 donor recordings on 14 dates.
The remaining 69 have no eligible history. A matching donor and
train alone would incorrectly add two queries. Train 2 from
AMAR705.20200607T065956Z has 735 vs 732 inserted clicks.

The [source procedure](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon_trains_quality.py#L56-L86)
takes a fixed donor train and keeps positions above a common lower
bound and below a host-dependent upper bound. These subsets are
nested, so equal counts imply the same retained positions under
that procedure. We cannot check individual samples in the CSV.
The donor snippets, including local noise, are scaled to the host.
Timing, recording paths and signal characteristics could all
contribute to repeatability.

For each query hold out its host date entirely, including any
training donors on that date. Exclude training hosts from the
query donor date too. Of the 81 eligible queries, 38 had only
one other usable host date. History ranged from one to eight dates.
The training mean per template first averages hosts within each
date, then dates equally. Other-template baselines exclude the
query donor recording and use only the same recorder. Nine to
64 other templates remained. Median larger/smaller count ratio
was 1.045 for the nearest and 1.395 for the fifth, reaching 8.007
for the fifth. Length matching can be weak.

## Held-background results

Predict two or more qualifying fragments at each gain. Zero fragments
count as no fragmentation. There were 140 positive, 242 single and
23 absent outcomes, grouped as 81 five-gain vectors. Average squared
loss over levels, then hosts within date and dates equally.

| Scope | Hosts | Recorder | Five nearby | Own | Equal mix |
|---|---:|---:|---:|---:|---:|
| All | 81 | .2262 | .2049 | .0629 | .0890 |
| AMAR384 | 41 | .2263 | .1977 | .0660 | .0862 |
| AMAR705 | 40 | .2262 | .2116 | .0601 | .0916 |
| Equal template weight | 81 | .2556 | .2233 | .0631 | .0894 |

| Gain dB | Multiple / 81 | Five nearby | Own | Equal mix |
|---|---:|---:|---:|---:|
| 12 | 34 | .1845 | .1070 | .1173 |
| 15 | 37 | .1553 | .0858 | .0946 |
| 18 | 25 | .1724 | .0881 | .0892 |
| 22 | 24 | .2785 | .0202 | .0792 |
| 26 | 20 | .2335 | .0136 | .0648 |

The mix beat both baselines after each of 33 host-date and 21 donor-file
omissions from scoring. Its smallest loss reduction against five nearby
templates was .1085 and .1034 respectively. Permuting training means
among nearby counts within recorder and fold, preserving the five gains,
gave mean loss .1984 and fifth percentile .1742. None of 4,999 draws
matched .0890. These descriptive controls share training data, repeated
donors and related recording dates. They do not measure independent
prediction on a novel template or a new caller.

## Replay

Credit @yesetsissenov's [#1857 train plantings](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/planted.csv),
[UNH and JASCO ADEON](https://doi.org/10.25921/0ysj-0c90)
and [Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2).
Use that CSV, Python 3.11 and NumPy 2.3.5 from the repository root.

```sh
python3 -IB experiments/id_donortransfer.py ../inputs/pr1857/trains-planted.csv
```

The script verifies the input SHA-256. A separate direct grouping by
gain and date reproduced the four forecasts for all 405 rows. In
the results, day and donor rows omit the indicated value from scoring,
while recorder rows keep only that device.

[Post hoc count control](id-donortransfer-close.md) supported 73 queries within 10% of the target count. Only three had exact matches, all from one template.
