# A historical similarity correction depends on one query pair

Subtracting mean similarity to earlier background recordings **reduces**
member-above-outsider ranking from 77.13% to 73.50% on all 7,340
#2540 comparisons. Correct reciprocal switches improve on average,
but the entire gain comes from February 7, with just one query pair.
The [planned](id-audiohub-plan.md) stability test fails.

| Fixed gallery | Comparisons | Raw | All background types | Same type and counts |
|---|---:|---:|---:|---:|
| All |7,340|77.13%|73.50%|69.03%|
| Same winner, member correct |5,191|91.21%|74.50%|69.45%|
| Same winner, member wrong |324|80.61%|72.91%|72.81%|
| Unmixed |48|62.89%|77.22%|43.89%|
| Unmixed, same winner and member correct |36|86.00%|70.00%|20.00%|

The correction subtracts one number from both candidates for each
query, leaving its chosen name and gap unchanged. A background exists
for every original comparison, with 17–49 components from 2–3 names
or 4–32 components from 1–2 names after matching type and counts.
The outsider's label occurs in 5,551 historical banks when counted
per comparison. No query label selects or removes background clips.
The gain on unmixed comparisons reverses when 5703 is excluded
(62.89% to 46.67%). The main panel improves without February 1
(69.53% to 80.13%) but falls without 5727 (75.09% to 59.00%).

## Reciprocal membership

Both orientations use the same earlier background after excluding all
three reference names. All 1,697 reciprocal sets retain support.
The broad bank has 13 components from 5130 and 5703. The type-matched
bank has three from 5130 alone. Removing 5130 empties that bank.

| Query day | Query pairs | Raw correct switch | All types | Same type and counts |
|---|---:|---:|---:|---:|
| Feb 3 |25|20.13%|14.30%|19.29%|
| Feb 7 |1|50.00%|84.21%|84.21%|
| Equal dates |26|35.06%|49.26%|51.75%|

The all-type adjustment reduces persistent favorites from 62.94%
to 50.74% and reverse errors from 2% to zero. On February 3
favorites actually rise from 75.87% to 85.70%. All references
are from January 23. Removing that day or any of 5560, 5561 and
5727 empties this test. No unmixed reciprocal comparisons exist.

At most four query days in the main panel and two each for unmixed
and reciprocal comparisons can avoid reusing test components.
Background recordings remain shared. More dates with several query
pairs each and multiple historical names of the same type are needed.
These rankings do not establish caller identity.

## Replay

[Code](id_audiohub.py) · [Reciprocal support](id-audiohub-support.csv) · [Scores, background sizes and omissions](id-audiohub-summary.csv)

The code checks input digests and verifies the mean-vector calculation
by averaging individual cosines directly. It uses #2534 components,
#2144 windows, #1754 profiles, audioabsent d9db9feeb and audioscreen
d85428cce, reusing Dominica Sperm Whale Project materials via Sharma
et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise et al.
[S07](../SOURCES.md#s07-wham-clips). Day rows and cuts with fewer than
two disjoint dates describe support sensitivity only.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiohub.py ../inputs experiments/id-audioabsent-comparisons.csv ../inputs/id-audioscreen-clips.csv
```
