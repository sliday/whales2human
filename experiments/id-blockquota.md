# A separate quota per block added outsider calls

[Plan](id-blockquota-plan.md) · [decisions](id-blockquota-calls.csv) · [dates, omissions and block sizes](id-blockquota-details.csv)

**Keep the file comparison as the baseline.** On forward calls,
taking half per 20 s block tied file ranking at the same volume and
lost four hits across the two panels through rounding. On reverse
calls, three outsiders replaced correct transfer hits at equal volume
and one replaced a correct interior hit. The improved isolation of the
batch comes with no observed gain in accuracy.

| Query and panel | Known / outside | Timing offers | File hits / calls | Block hits / calls | Equal-volume file | Earlier median |
|---|---:|---:|---:|---:|---:|---:|
| 384 transfer |286 / 122|244|120/120|117/117|117/117|130/132|
| 384 interior |99 / 25|78|38/38|37/37|37/37|16/16|
| 705 transfer |295 / 329|302|150/150|143/146|146/146|127/128|
| 705 interior |128 / 67|120|55/59|54/59|55/59|45/49|

All three added transfer errors were in block 3 of AMAR705
20191030T095956Z with ten offers. Dropping Oct 30 removes the
difference at equal volume. The additional interior error was in
block 0 of AMAR705 20191101T205956Z with 18 offers. Nov 1 was
the sole reverse interior date. Local quotas covered one extra
transfer block per direction. No window among the 59 had zero,
one or two timing offers. Exactly one had three (reverse transfer,
one correct call under both quotas). This leaves small batches
effectively untested.

The same-direction #2330 calendar uses strictly earlier natural
scores including earlier interior dates. On Oct 30 there was no
history, costing 20 forward and 53 reverse file-quota hits. On
supported transfer dates, historical review recovered 130 hits
versus 100 forward, but made two wrong represented assignments.
Reverse gave 127 versus 97 with one outsider. Other errors in the
table are outside calls. The historical comparison changes volume.
All recordings and automatic reference tracks are reused. The two
directions do not supply independent validation of physical identity.

## Replay

Supply the experiments directories of
[#2327](https://github.com/alitsvin/whales2human/tree/90d937f5c0cad61b739bbf8301a2ec6cb6f1144c/experiments)
and [#2330](https://github.com/alitsvin/whales2human/tree/0b2fd0e06ec394956a53ee6e9db65bd2a83f9041/experiments)
respectively. Python standard library only. Derived from NOAA ADEON,
UNH and JASCO. No audio required.

```sh
python3 -IB experiments/id_blockquota.py ../review2327/experiments ../review2330/experiments > experiments/id-blockquota-counts.txt
```

The script verifies the original file ranks and each available
historical cutoff. An independent count of strictly higher scores
within each block reproduced all 1,351 local decisions. The daily
omissions remove evaluation queries only, holding the historical
cutoffs fixed.
