# Timing changed the errors and recovered no additional splits overall

T-2194 · @alitsvin with Codex · [Plan 5198f9616](id-partitiontempo-plan.md) · [Code](id_partitiontempo.py) · [Check](id_partitiontempo_check.py) · [Decisions](id-partitiontempo-decisions.csv) · [Dates and omissions](id-partitiontempo-results.txt)

**Adding order and intervals to the acoustic model kept the same total
correct in both transfers.** With S04 training, the full model avoided
two single-row errors but selected two incorrect double-row partitions.
At the original daily volumes it lost one correct proposal. With Remote
training it retained 16 correct at either budget definition. The planned
screen failed.

Each row below reranks the same 67 S07 components. Of 35 two-row
windows, 30 had an exact spectral partition available. The final column
holds each day's proposal count fixed and sums correct selections.
Other columns use one global budget per training corpus.

| Training | Ranking | Correct / selected | Single errors / 31 | Wrong doubles / 35 | Extra rows / 1 | Exact missed / 30 | Daily correct |
|---|---|---:|---:|---:|---:|---:|---:|
| S04 | Acoustic A |23/26|2|0|1|7|23|
| S04 | Time T |20/26|1|4|1|10|19|
| S04 | A + order |24/26|1|0|1|6|23|
| S04 | A + T |23/26|0|2|1|7|22|
| S04 | Full |23/26|0|2|1|7|22|
| Remote | Acoustic A |16/18|1|0|1|14|16|
| Remote | Time T |16/18|0|1|1|14|16|
| Remote | A + order |16/18|1|0|1|14|16|
| Remote | A + T |16/18|1|0|1|14|16|
| Remote | Full |16/18|1|0|1|14|16|

The one additional S04 order-only success disappeared at daily budgets.
The full S04 model moved proposals away from February 17 and 18.
Matching by date restored both single-row errors and retained a wrong
double on January 23. Omitting January 23 or February 2 gave global
gains of two or one, respectively. All other S04 omissions tied.
Every Remote omission tied.

In 999 test shuffles preserving group sizes and times, the full model
matched or exceeded observed correct totals 802 times with S04 training
and 847 with Remote. The 95th percentiles were 24 and 17. This checks
whether the observed alignment was unusually useful under scrambled
inputs. Dependencies across windows and possible changes to the feature
distribution prevent treating those fractions as significance tests.

## What was available

At the seventh mark, keep the same spectral partition and score exact
row agreement. A uses spectral variance explained, centroid distance,
residual margin and agreement with level. T uses log gap summaries,
O uses proposed group size and order, and W uses timing inside the
proposed groups. Full uses A, T, O and W. The four-feature baseline
reproduced [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172)
scores within 1e-10 and every gate decision. Fits used 146 S04 examples
from 15 files or 391 Remote examples from 31 files. Source file weights
and regularization follow [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167).
Only the training target uses row agreement. No row IDs, catalogue
names or true sizes enter prediction. Time alone still ranks the fixed
acoustic proposal. It cannot generate a partition.

Budgets are retrospective. All comparisons reuse familiar annotated
windows from seven dates. Timing may capture how examples were selected
or differences between dates. This tests proposal selection conditional
on supplied marks. It gives no evidence about who produced a click.

## Replay

Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1 and
xlrd 2.0.2. Use the [#1472 layout](id-bootstrap.md) for Project CETI,
DSWP and University of Haifa [S62R](../SOURCES.md#s62r-remote-codas)
and Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings).
S07 tables derive from Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
and Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips).
Place the [training features](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv),
[chronological masks](https://github.com/alitsvin/whales2human/blob/e886449dc63e0fc80cdbd5cdf3222a8679b276f8/experiments/id-intruder-original.csv),
[S07 support](https://github.com/alitsvin/whales2human/blob/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments/id-riskmono-support.csv)
and [S07 scores](https://github.com/alitsvin/whales2human/blob/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments/id-riskmono-decisions.csv)
in ../inputs with original filenames. The script checks all four hashes.

```sh
set -eo pipefail
python3 -IB experiments/id_partitiontempo_check.py
python3 -IB experiments/id_partitiontempo.py ../inputs \
  ../inputs/id-partitionrisk-decisions.csv ../inputs/id-intruder-original.csv \
  ../inputs/id-riskmono-support.csv ../inputs/id-riskmono-decisions.csv \
  | cmp - experiments/id-partitiontempo-results.txt
git diff --exit-code -- experiments/id-partitiontempo-decisions.csv
```
