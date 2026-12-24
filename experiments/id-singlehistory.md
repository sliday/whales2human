# Earlier singleton history recovers more calls at a cost

[Plan](id-singlehistory-plan.md) · [cutoffs](id-singlehistory-thresholds.csv)
· [all decisions](id-singlehistory-calls.csv) · [date and block detail](id-singlehistory-breakdown.csv)
· [omissions](id-singlehistory-omissions.csv)

Using all previous singleton offers raised recall from 23.5% to
**50.8%** on transfer and from 14.0% to **37.1%** on interior. Precision
was 166/171 and 186/188. Outsider acceptance was 5/380 and 2/460.
These clear the absolute targets but the advance fails the no-extra-error
criterion on both panels. Each added one outsider error on shared dates.

| Evaluation dates | Represented / outsiders | Prior multi hits / errors | Prior singleton hits / errors | Singleton using only shared historical dates |
|---|---:|---:|---:|---:|
| Oct 28, neither has history |22 / 30|0 / 0|0 / 0|—|
| Oct 29–30, only singleton history |108 / 149|0 / 0|59 / 3|—|
| Transfer with both histories |197 / 201|77 / 1|107 / 2|94 / 1|
| Interior with both histories |501 / 460|70 / 1|186 / 2|142 / 2|

Of 89 additional transfer hits, 59 came from the earlier start. Of
the remaining 30, a net 17 survived matching the calibration calendar
(19 gains and two losses). On interior 72 of 116 survived that check.
For example on Nov 1 the original threshold was 0.73524. The same
Oct 30–31 calendar yielded 0.65651 on singleton scores, and all prior
singleton dates yielded 0.61927. These are sample differences. The
mixture of files and callers also changes within a date.

| 2019 | Singleton hits | Errors | Blocks containing errors |
|---|---:|---:|---:|
| Oct 28 |0|0|0|
| Oct 29 |1|0|0|
| Oct 30 |58|3|2|
| Oct 31 |57|2|2|
| Nov 2 |47|0|0|
| Nov 5 |3|0|0|
| Interior Nov 1 |80|2|2|
| Interior Nov 4 |41|0|0|
| Interior Nov 6 |15|0|0|
| Interior Nov 11 |50|0|0|

Dropping each calibration date while keeping all queries gave 152–183
hits and 2–18 errors on transfer, 172–207 and 2–6 on interior.
Omitting Oct 28 alone raised transfer errors to 18. The two panels
share a running score history. Earlier interior calls inform later
transfer cutoffs and vice versa. No current date contributes. Repeated
automatic tracks and the small numbers of independent days limit
interpretation. No source identity or prospective reliability follows.

## Replay

Supply the [weaksingle](id-weaksingle.md) and [weakrecover](https://github.com/alitsvin/whales2human/tree/537886ee910fc738dd843eb84191b1713b7e6a40/experiments)
CSVs in that order. Python standard library only. Derived from NOAA ADEON,
UNH and JASCO. Regenerate the four tables and counts from the repository root

```sh
python3 -IB experiments/id_singlehistory.py experiments/id-weaksingle-calls.csv ../review2327/experiments/id-weakrecover-calls.csv | cmp - experiments/id-singlehistory-counts.txt
```

The script verifies the historical multi decisions and disjoint window
keys. A separate direct NumPy median replay matched all 1,668 singleton
decisions. Gains and losses compare against multi on the same queries.
