# Energy ranking recovered more original marks but failed the transfer check

The [planned comparison](id-audiorhythmenergy-plan.md) failed. Under historical timing limits, energy gained nine marks and two complete sets on the original clips. February 3 supplied eight of the nine extra marks. On the additional clips energy lost five marks and recovered the same five complete series. The earlier-reference x39 score declined on common support.

| Panel and order | Complete after suppression | In first 15 | Within timing bounds | Selected complete | Matched / missed marks | Refused | x39 credit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original 43, height |16|16|16|7|94 / 121|1|87.29%|
| Original 43, energy |19|18|18|9|103 / 112|0|85.43%|
| Additional 15, height |9|8|5|5|48 / 27|0|—|
| Additional 15, energy |10|9|5|5|43 / 32|1|—|

On the **42 common original queries** with usable cuts and 2,571 triples, height versus energy recovered 92 versus 101 marks and seven versus nine complete sets. x39 fell from 89.33% to 85.87%. On February 1 alone it fell from 91.99% to 78.10% on eight common queries. The nine-query comparison counts clip 172's height matches but gives zero x39 credit to 85 triples with an invalid cut. On 109 unmixed triples, marks rose from 29 to 34 and complete sets from three to five on 12 queries, while credit fell from 100% to 98.33%.

On the **14 common additional clips**, marks fell from 44 to 43 with five sets each. No energy subset survived timing limits for clip 156, accounting for four missed marks. The additional panel lacks frozen earlier-reference trials.

| 2005 date | Queries | Height marks / complete | Energy marks / complete | Height → energy x39 |
|---|---:|---:|---:|---:|
| Feb 1 |9|23 / 1|22 / 2|81.77% → 75.87%|
| Feb 2 |9|23 / 1|25 / 2|97.12% → 96.67%|
| Feb 3 |19|28 / 2|36 / 3|97.13% → 94.17%|
| Feb 7 |5|15 / 2|15 / 1|60.42% → 60.42%|
| Feb 18 |1|5 / 1|5 / 1|100% → 100%|
| Jan 26, additional |7|33 / 5|29 / 5|—|
| Feb 17, additional |8|15 / 0|14 / 0|—|

Without timing limits, the first five energy survivors improved both panels by three marks and one complete series each. Original recovery moved from 85/4 to 88/5 and additional recovery from 53/7 to 56/8. Original x39 fell from 85.17% to 80.44%. Neither order refused a clip. This secondary comparison does not change the guarded result.

## Method and replay

[Code](id_audiorhythmenergy.py) · [Per-clip candidates and choices](id-audiorhythmenergy-clips.csv) · [Daily and common support](id-audiorhythmenergy-summary.csv). The CSV field **side** gives the initial order. **Method** uses the legacy value height for unrestricted first five and intervals for timing limits. Choose absolute 3–20 kHz filtered local maxima in descending height or summed squared filtered amplitude within ±88 samples. Suppress within 441 inclusive and rank five-subsets by summed survivor ranks. No tuning. The diagnostic exhaustive pass extends the same order beyond 15. Match within 88 samples. Scores give half credit to ties and equal weight through dates, names, queries and earlier-date/rival cells.

Replay verifies S01/S07 inputs, baseline daily scores and pinned tables from audiorhythmtransfer 5a6339e82, audiorhythmguard 120984b4a, audiorhythmlist 2ba22660a, audioblindpulse 55cb16dfe and audiolink 10b8baa60. Detector-derived marks, known rhythm, count, crop and repeated references limit interpretation. These results cannot establish physical source identity.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmenergy.py ../inputs
```
