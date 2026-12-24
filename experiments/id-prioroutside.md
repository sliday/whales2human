# The 2005 history kept .80 and all three later false issues

T-2198 supplement · [Plan 5e3921ded](id-prioroutside-plan.md) · [Code](id_prioroutside.py) · [Decisions](id-prioroutside-decisions.csv) · [Counts](id-prioroutside-results.txt)

**Historical calibration left the threshold unchanged.** Using every
eligible pseudo-absence from 2005 gave 132 queries from five labels
over seven dates. At .80, weighted false issues were 9.7 of 107 PCM
components (9.07%). That already met the historical 10% limit. Unlike
the first natural arrival in [the main study](id-priorcut.md), a later
natural test was possible after full calibration.

On February 15, 2007 all 13 query clips carried absent labels.
The two channels repeated the same decisions. Count each clip once.
Clips 791 and 816 share audio and receive half weight each in the
12-component calculation.

| Rule | Channel 1 | Channel 2 | Per component, either channel |
|---|---:|---:|---:|
| Original clip-weighted .80 |3/13|3/13|3/12|
| Component-weighted .80 |3/13|3/13|3/12|
| Historical |3/13|3/13|3/12|
| Fixed .90 |0/13|0/13|0/12|

All three errors involved linked label 5981 (3/11). Both original
and weighted models issued 5727 for 802 and 808, and 5130 for 807.
They withheld on both 5978 and 5987 (one example each). The higher
fixed threshold rejected everything. This single date has different
equipment, three absent labels and no returning labels to measure
coverage. It cannot establish the usefulness of a stricter threshold
on enrolled queries. The [earlier transfer](id-verifier-transfer.md)
outcomes were known when this follow-up was designed.

## Replay

Use the [main environment and edges](id-priorcut.md#replay) and the
committed [#1754 later features](id-pooledlag-absent.csv), from Sharma
et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise et al.
and DSWP [S07](../SOURCES.md#s07-wham-clips). The replay verifies the
original clip-weighted decisions before comparing #2198 models.
The optional second argument is the experiments directory containing
the #2198 support script and 2005 features, defaulting to this directory.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_prioroutside.py ../inputs/id-pcmfolds-edges.csv \
  | cmp - experiments/id-prioroutside-results.txt
git diff --exit-code -- experiments/id-prioroutside-decisions.csv
```
