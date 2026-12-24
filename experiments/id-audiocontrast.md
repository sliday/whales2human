# The shared-reference deficit concentrates on January 23

[Plan](id-audiocontrast-plan.md) · [Code](id_audiocontrast.py) · [Matched alternatives](id-audiocontrast-matches.csv) · [Support, scores and omissions](id-audiocontrast-summary.csv)

Matching the queries and candidate labels accounts for **4.60 of
17.25 percentage points** in the profile contrast under these weights.
All 37 shared cells have separate-component alternatives. Restricting
the separate panel to those cells reduces its score from 90.67% to
86.07%. The shared panel stays at 73.42%. The residual **12.66 points**
reverse to −4.44 without January 23 and −2.32 without 5561. Every
shared comparison requires 5560.

| Reference selection | Shared trials | Separate trials | Shared | Separate | Gap, pp |
|---|---:|---:|---:|---:|---:|
| Original panels |71|2,656|73.42%|90.67%|17.25|
| Same query, earlier date and ordered labels |71|1,410|73.42%|86.07%|12.66|
| Replace same-label reference only |71|445|73.42%|87.52%|14.10|
| Replace rival only |69|363|60.52%|75.21%|14.69|
| Both feasible, replace same-label only |69|438|60.52%|83.93%|23.41|
| Both feasible, any separate pair |69|1,403|60.52%|82.98%|22.46|

Trials count distinct triples. A substitute receives equal weight within
each shared triple before balancing by cell, query, label and date.
The matched panels use 28 queries on five dates. Shared trials use
40 clips in 31 components and eight earlier pairs. Separate trials
use 64 clips in 47 components and 153 earlier pairs. Rival replacement
fails for queries 170 and 329, removing two correct answers including
the only February 18 query. The two-direction comparison then covers
26 queries on four dates, seven shared pairs and 35 cells.

## Which earlier date matters?

January 23 provides two shared pairs with 33.75% profile credit
versus 71.38% on matched separate alternatives. Each other reference
date gives 100% shared credit on 43, three and one trials respectively.
On common two-direction support, removing January 23 changes the
same-label replacement gain to −2.34 points and rival replacement
to −10.76. Removing 5561 also reverses both. The stability criterion
fails. For level alone on all 37 cells the separate panel scores
41.41% versus 58.33% shared.

Different PCM components do not establish different recording devices.
Shared references may contain interleaved calls despite disjoint cuts.
Replacing either clip changes its acoustic content as well as overlap.
The experiment cannot identify a causal channel effect or a true caller.
Further evidence needs independent paired recordings of the same
reference calls with documented channels.

## Replay

The script checks the [#2534 components](id-audiolink.md#scope-and-replay) and three frozen tables from
audiolink 10b8baa60, audioscreen d85428cce and audiosharedref 5bad5b878
using the same Dominica Sperm Whale Project recordings and labels via
Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues). An independent calculation
reweights unique triples for both matched profile means.

```sh
python3 -IB experiments/id_audiocontrast.py ../inputs
```
