# Forward singleton cutoffs survive receiver reversal, with shared recordings

[Plan](id-singlereverse-plan.md) · [all queries](id-singlereverse-calls.csv) · [history, dates and omissions](id-singlereverse-counts.txt)

The cutoff calibrated only on earlier 384→705 singleton offers met
the numerical goals when applied to 705→384. On the transfer files
149/158 answers agreed with the 705 track (94.3%), recovering 149/270
represented queries (55.2%) and accepting 9/455 outsiders (2.0%).
On interior the figures were 236/238 (99.2%), 236/625 (37.8%) and
2/380 (0.53%). Dropping each evaluation date in turn, without changing
historical cutoffs, gave worst precision 91.8% and 98.6%, worst recall
46.0% and 33.7%, and highest outsider acceptance 2.09% and 1.02%.

**Dependence is substantial.** Among 725 transfer queries, 715 came
from file pairs and 514 from blocks that already supplied forward
singleton queries. For 1,005 interior queries the counts were 983
and 583. Outside shared singleton blocks the forward cutoffs yielded
32/35 correct (68 represented) and 74/76 (206 represented). Other
analyses used these files too. This is a direction check on reused
automatic track labels, without independent event or animal truth.

| Date in 2019 | Represented / outside | Timing hits / errors | Forward cutoff hits / errors | Lost timing hits | Reverse cutoff hits / errors |
|---|---:|---:|---:|---:|---:|
| Oct 29 |17 / 0|9 / 0|1 / 0|8|0 / 0|
| Oct 30 |73 / 157|50 / 8|34 / 3|16|35 / 3|
| Oct 31 |83 / 263|78 / 17|63 / 6|15|64 / 6|
| Nov 2 |87 / 11|78 / 0|48 / 0|30|48 / 0|
| Nov 5 |10 / 24|5 / 3|3 / 0|2|3 / 0|
| Interior Nov 1 |262 / 183|198 / 12|99 / 0|99|93 / 0|
| Interior Nov 4 |139 / 74|98 / 2|39 / 0|59|34 / 0|
| Interior Nov 6 |113 / 92|96 / 2|35 / 1|61|34 / 1|
| Interior Nov 11 |111 / 31|104 / 1|63 / 1|41|60 / 1|

No Oct 28 reverse singleton window qualified. Oct 29 had forward
history but no reverse history. Timing refused 477 and 492 queries
before review. The earlier reverse medians gave 150/159 and 221/223.
The primary calibration never uses those reverse scores. All failures
in these one-candidate windows are outside calls. The aggregate floors
do not hold individually on every date.

## Reproducibility

Use [#1631](id-lagtag.md) and its extension to prepare dual-audio,
dual-interior and twoarrays-interior under ../inputs. Credit UNH
and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Use the same packages as [weaksingle](id-weaksingle.md) and supply
the forward singleton table and [history](id-singlehistory.md)
cutoffs. With the pinned #2327 tree at ../review2327 run

```sh
python3 -IB experiments/id_singlereverse.py ../inputs ../review2327/experiments experiments/id-weaksingle-calls.csv experiments/id-singlehistory-thresholds.csv > experiments/id-singlereverse-counts.txt
```

The script checks
all 1,668 forward query keys, groups and historical medians. A separate
integer replay of weakreverse c004fbcd1, selecting exactly one reverse
link, matched all 1,730 reverse query keys, labels, lags and residuals.
There were 38 transfer and 82 interior singleton windows. Two interior
windows had no late queries. File hashes are checked for waveform scoring.
