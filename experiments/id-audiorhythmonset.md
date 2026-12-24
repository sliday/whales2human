# Earlier half-height picks gained one complete series but lost seven marks

The [planned test](id-audiorhythmonset-plan.md) failed. Under the historical bounds, earlier picks gained original clips 181 and 216 and lost 206. The additional panel retained exactly the same five complete series, all on January 26. The late control recovered fewer marks and fewer complete series on both panels.

| Panel and rule | Position | Matched marks | Complete / possible | Refused clips | x39 credit |
|---|---|---:|---:|---:|---:|
| Original 43, guarded | Leader |94|7 / 16|1|87.29%|
| | Earlier |87|8 / 17|1|87.08%|
| | Later |75|2 / 6|0|87.47%|
| Additional 15, guarded | Leader |48|5 / 5|0|—|
| | Earlier |47|5 / 5|1|—|
| | Later |34|1 / 1|0|—|
| Original 43, height | Leader |85|4 / 16|0|85.17%|
| | Earlier |76|5 / 17|0|83.93%|
| | Later |72|1 / 6|0|84.32%|
| Additional 15, height | Leader |53|7 / 8|0|—|
| | Earlier |53|7 / 7|0|—|
| | Later |37|2 / 2|0|—|

On February 2 alone the guarded earlier choice dropped from 23 to 16 marks. February 1 gained two and February 3 lost two. February 7 and 18 remained unchanged. Earlier and leader selections both lack a full cut on clip 172. Its selected marks count toward recovery, while its 85 trials receive zero credit. No earlier guarded choice exists for clip 308.

## Spacing and ranking

Each leader anchors its own inclusive 441-sample lookback or lookahead. Both directions use local maxima of the absolute filtered signal at least half the anchor height. All replacement samples within a direction are distinct. Their original ranks remain fixed. Exclude every five-subset with any distance at most 441, then minimize original rank sum with or without historical duration and gap limits.

On 43 clips, earlier and later choices changed 487 and 577 of 645 positions. They produced 77 and 27 close pairs across 35 and 19 clips. The first five ranks broke spacing on one clip per direction. On 15 additional clips, 194 and 214 of 225 positions changed, yielding 10 and four close pairs in seven and four clips. No first-five violation occurred there.

Only the original queries have the frozen 2,656 earlier-reference comparisons. On 109 unmixed triples the guarded leader, earlier and later x39 credits are 100%, 98.33% and 100%, despite zero complete late sets on these 12 queries. The native autocorrelation peak comparison therefore cannot validate mark recovery. Supplied rhythm, count, crop and repeated references limit interpretation. These peaks do not establish physical arrival order or source identity.

## Replay

[Code](id_audiorhythmonset.py) · [Choices, positions and lags](id-audiorhythmonset-clips.csv) · [Panel and date totals](id-audiorhythmonset-summary.csv). Pinned inputs and repository tables from audiorhythmtransfer 5a6339e82, audiorhythmguard 120984b4a, audiorhythmlist 2ba22660a, audioblindpulse 55cb16dfe and audiolink 10b8baa60 are checked by hash. Verify original leader matches, support, refusals and daily x39 credits. Scores use equal weights through the date, name, query and earlier-date/rival hierarchy. Ties earn half.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmonset.py ../inputs
```
