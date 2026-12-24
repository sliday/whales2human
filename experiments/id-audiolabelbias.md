# The same query usually wins after membership reverses

On the [planned](id-audiolabelbias-plan.md) reciprocal test, maximum
cosine correctly switches preference in **35.06%** of weighted cases,
switches the wrong way in 2.00% and favors the same query twice in
62.94%. Each reversal compares the same two later clips against two
earlier galleries with one identical distractor. Correct reversal
means the represented clip scores higher in each orientation.
It does not require the winner to identify the right name.

| Rule | Correct switch | Wrong switch | Same query twice | Raw correct |
|---|---:|---:|---:|---:|
| Maximum profile |35.06%|2.00%|62.94%|268/1,697|
| Closest level |0%|0%|100%|0/1,697|
| Cosine gap |9.71%|17.44%|72.95%|100/1,697|

The profile always prefers the lower numbered query label in
56.94% and the higher in 6.00%. No ties occur. These label numbers
only define the reporting order. Results average reference triples
within a fixed query pair, then pairs equally per day, then days
equally. Raw and balanced fractions differ because one date has
a single query pair.

## How little support remains

Of 7,340 frozen audioabsent comparisons, joining opposite orientations
on the same common clip yields 1,885 combinations with five distinct
components. Joint duration matching leaves 1,697 using 34 clips,
30 PCM components and 12 common distractors. The 48 unmixed
comparisons admit zero reciprocal joins.

| Query date in 2005 | Query pairs | Combinations | Profile correct | Wrong | Maximum disjoint |
|---|---:|---:|---:|---:|---:|
| Feb 3 |25|1,621|20.13%|4.00%|3|
| Feb 7 |1|76|50.00%|0%|1|

Correct profile switches exceed both controls on each query day.
**All references come from January 23.** Removing that day or any
one of 5560, 5561 and 5727 empties the comparison. The largest sets
without PCM reuse contain four combinations, with anywhere from
zero to four correct profile switches. These are outcome-dependent
bounds. The data cannot establish stability across separate recordings
or resolve the effect of an outsider label independently of the clips.
A useful replication needs a second earlier date with the same three
labels and disjoint, unmixed views on multiple query dates.

[Support](id-audiolabelbias-support.csv) · [Results and omissions](id-audiolabelbias-summary.csv) · [Code](id_audiolabelbias.py).
In the table, cut label denotes the common distractor. Drop-label
exclusions cover every role. The query count is in pairs.

## Replay

The script verifies #2534 components, #1754 profiles, audioabsent
d9db9feeb inputs and the [S01](../SOURCES.md#s01-dominica-dialogues)
catalogue. It checks both cosine differences directly from profiles.
The same Dominica Sperm Whale Project materials via Sharma et al.
and Paradise et al. [S07](../SOURCES.md#s07-wham-clips) are reused.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiolabelbias.py ../inputs experiments/id-audioabsent-comparisons.csv
```
