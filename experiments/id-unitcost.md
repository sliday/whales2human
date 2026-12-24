# New rivals and changed centroids both cost correct unit assignments

Holding existing named templates fixed while adding missing groups recovers 32 shape hits on newly supported calls but loses 20 on common support. Across 859 calls this gives **12 more hits, 58 more errors and 70 fewer abstentions** than named history. The planned common-support safeguard fails.

| Historical rule | Common hits / 503 | New hits / 99 | All right / wrong / withheld | Equal ID | Equal date |
|---|---:|---:|---:|---:|---:|
| Named |67|0|67 / 607 / 185|9.03%|13.22%|
| Fill absent units only |47|32|79 / 665 / 115|15.30%|18.97%|
| Update existing only |50|0|50 / 624 / 185|3.69%|5.14%|
| Both |27|32|59 / 685 / 115|12.45%|14.72%|

## Common support

Each of the ten IDs has a distinct first day. With new competitors first, hits fall by 20 then another 20 after updating existing centroids. With updates first, hits fall by 17 then another 23 after adding competitors. The interaction on the hit scale is −3. Equal-ID and equal-date accuracies are 38.21%, 20.70%, 12.79% and 7.78% in table order. By these weights shifts alone cost more than adding competitors alone.

Fill-only loses 11 hits on 5586, five on 5151 and two each on 6035 and 6058. With both changes 5586 alone falls from 35 to seven hits. Without this date, common hits go from 32 to 23 with fill-only and 20 with both changes.

**Diagnostic using the recorded unit.** Within the original roster, changing only the recorded unit takes 67 hits to 52, changing only its rivals to 60 and changing both to 50. With new competitors already added the corresponding counts are 47 to 29, 44 and 27. The recorded-unit shift accounts for more lost hits in either order. The equal-ID result differs. With new competitors present, changing only the recorded unit gives 8.47% and changing only rivals gives 10.19%. On the original roster these are 28.24% and 13.93%. These diagnostics require the answer and cannot select a rule for a new call.

## Added support and residual errors

The 99 calls cover 11 IDs and eight dates. Named history gives 74 wrong answers and 25 refusals. Both expanded rosters give 32 right and 67 wrong. Of 86 calls originally missing the recorded unit, 19 become correct. The other 13, all 5130, acquire a rival and all match. Fill-only gets 29.48% by ID and 35.94% by date here versus 28.79% and 36.37% with both changes. One hit on 5973 is replaced by one on 5133.

For 252 calls the recorded unit remains absent, yet adding rivals converts 45 refusals into errors (97 to 142). Five more calls remain singletons. No true-unit availability check enters the forecast.

Duration does not reproduce the net hit gain. Common hits are 92, 56, 71 and 50 in table order. New hits are 0, 22, 0 and 21. Across all calls fill-only yields 78 right, 666 wrong and 115 refusals for duration.

## Verification

The four operational rules use the same earlier S01 date cutoffs and click counts. Fill-only uses zero-ID examples only for units with no named history for that count. Both endpoint predictions and candidate lists agree row by row with unitunlabeled 090706627. Historical anonymous calls can include the target and their recorded units lack independent source verification. The contrasts describe this replay only.

[Plan](id-unitcost-plan.md) · [Code](id_unitcost.py) · [Per-call predictions](id-unitcost-queries.csv) · [IDs and dates](id-unitcost-summary.csv) · [Both change orders](id-unitcost-contrasts.csv)

```sh
python3 -IB experiments/id_unitcost.py ../inputs experiments/id-unitunlabeled-queries.csv
git diff --exit-code -- 'experiments/id-unitcost-*.csv'
```
