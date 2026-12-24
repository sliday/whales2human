# Only 443 of 595 correct issues survive every matched pulse deletion

The [planned check](id-audiopeakfragile-plan.md) fails. On the broad
panel 152 original hits become refusals in at least one of the 125
four-pulse selections. None of those 595 issues changes to a wrong
name under pulse deletion. **Three previously withheld member slots
on two clips can now receive wrong labels.** Every broad outsider
remains withheld. In contrast, moving just one of the three measured
lags by a single sample makes 30 outsider slots on four clips
vulnerable and leaves zero original hits certain.

| Panel and perturbation | Hits | Member errors | Member holds | Outsider issues | Outsider holds |
|---|---:|---:|---:|---:|---:|
| Broad original |595|0|387|0|771|
| Delete one per clip |576.20|0.56|405.24|0|771|
| One lag ±1 |230.50|6.50|745|10|761|
| All 27 shifts |218.33|11|752.67|48.78|722.22|
| Unmixed original |11|0|2|6|15|
| Delete one per clip |8.80|0.48|3.72|9|12|
| One lag ±1 |11.83|1|0.17|5.67|15.33|
| All 27 shifts |11.26|0.93|0.81|5.67|15.33|

These are sums of within-slot fractions at unchanged historical
thresholds. Decimal entries are averages over variants. There is no
assumed frequency for real measurement errors. The last shift control
enumerates −1, 0 and +1 independently per clip. Common shifts preserve
all decisions. The 1,874 broad and 35 unmixed uncalibrated slots are
excluded from the table. The two panels overlap but have different
historical cutoffs.

## Reuse and omissions

The 595 hits come from 14 of 21 query clips. Ten clips have at least
one always-correct slot. On the 595 alone, average retention is
558.20/595 (93.82%), or 88.09% with clips equally weighted. Another
18 average hits come from previously withheld members. Across all
member slots, equal clip hit credit falls from 49.21% to 47.14%.
A single lag shift instead gives 23.93% and a 3.87% equal-clip
outsider issue rate. A clip can appear as member and outsider
against different reference pairs.

| Broad omission, any role | Original hits | Mean after pulse deletion | Always right | Mean wrong |
|---|---:|---:|---:|---:|
| 5560 |41|34.52|15|0|
| January 23 |448|449.68|392|0|
| February 3 |3|3|3|0.20|
| February 7 |592|573.20|440|0.36|

Unmixed comparisons have just six query clips on February 3.
Only two hits survive every deletion, and 16 outsider slots across
all six clips can receive a name. Potential errors on reused clips
need not be attainable simultaneously. The stress tests concern
fixed catalogue choices. They cannot establish source identity or
transfer to independently measured lags.

## Replay

[Code](id_audiopeakfragile.py) · [Per-slot counts](id-audiopeakfragile-slots.csv) · [Coverage, clip weights and deletions](id-audiopeakfragile-summary.csv)

Slot lines count the header as one in audiopeakcut e169736df.
The replay verifies #2534 components, #2144 anchors, #1754 features
and the 362 mono clips. It checks every full decision and independently
counts deletion outcomes from lag multiplicities. Credit to the
Dominica Sperm Whale Project via Paradise et al. [S07](../SOURCES.md#s07-wham-clips)
and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
python3 -IB experiments/id_audiopeakfragile.py ../inputs experiments/id-audiopeakcut-slots.csv
```
