# Preceding RMS normalization lost 25 exact Remote groupings on balance

[Plan 33294eb8a](id-peakcontrast-plan.md) · [Code](id_peakcontrast.py) · [Decisions](id-peakcontrast-decisions.csv) · [Files, dates and omissions](id-peakcontrast-summary.csv)

**The planned comparison failed.** Ranking peaks relative to preceding
energy lost 34 exact Remote answers and gained nine. S04 lost six and
gained eight, but its proposal error climbed from 36/57 (63.2%) to
42/65 (64.6%). The extra S04 successes came from just one date.
Normalizing by the mirrored future window performed worse on both
panels. These are familiar worksheet examples.

| Panel, ranking | Marks at 2 ms | Full sets | Complete doubles | Exact / calls | Single-row calls | Retained original hits |
|---|---:|---:|---:|---:|---:|---:|
| Remote, height |2265/2737|138/391|99/281|84/237|22|80/191|
| Remote, preceding |2034/2737|86/391|66/281|59/243|36|56/191|
| Remote, mirror |1357/2737|60/391|49/281|43/236|39|41/191|
| S04, height |902/1022|81/146|33/83|21/57|1|21/57|
| S04, preceding |870/1022|75/146|35/83|23/65|7|23/57|
| S04, mirror |549/1022|21/146|8/83|7/77|27|7/57|

Relative to height, preceding RMS recovered 11 previously incomplete
Remote doubles but lost 44 complete ones. S04 gained 12 and lost 10.
Of the 66 and 35 complete doubles, seven and twelve respectively
were refused and all other answers matched the two worksheet rows.
Incomplete sets accounted for 182/184 Remote errors and 42/42 S04
errors. This target penalizes a missing mark even if the replacement
peak is real. At 1 and 4 ms instead of 2 ms, Remote complete doubles
were 61 and 83 versus 94 and 121 by height. S04 had 28 and 42 versus
22 and 41.

## Dependence on recordings

Dropping any of 31 Remote files or 23 date groups left 17–37 fewer
complete doubles and 16–28 fewer correct proposals. Some date groups
are filename proxies. Dropping each S04 file left gains of 0–5
complete doubles and 0–4 exact answers. Only May 20 had enough
support after dropping the other date (81 doubles, both gains two).
May 23 alone had two doubles and zero exact answers under any rule.
No new independent recordings or animal labels are supplied.

## Method and post hoc numerical check

Replay [#2247](https://github.com/alitsvin/whales2human/commit/6374e5529c15d437a964fc56ef5e5f9cfcfab905)
on the 391 and 146 original windows. Change only peak ranking to
height divided by filtered RMS in [-15,-5) ms or the exact mirror
(5,15] ms. Supply the count and coarse endpoints. Require >10 ms
separation. Ties favor earlier peaks. The comparison stayed offline
because filtering already uses both directions. The script confirms
all baseline picks, masks, scores and proposals. No zero RMS occurred.
Each rule had one S04 clipped window, retained.

An independent check differed on two of 1,074 normalized searches.
Both were S04 sw140b_Coda_12 start 85. Computing RMS directly on
each 600-sample interval resolves the discrepancy. Subtraction of
float64 cumulative energies returned zero for 59 past and 64 mirror
windows with positive RMS. Even among positive differences, 17 in
each direction had relative energy error above 0.0001. At the top
peaks (samples 5601525 and 5600278) the direct RMS was 3.37e-17 and
3.10e-17 respectively. Both cumulative differences were zero.
Ratios at such near-silent gaps can become enormous under the fixed
rule, with no implication that these are useful clicks. No floor was
tuned. As in #2247, find maxima on the full filtered excerpt including
context and then keep inclusive search endpoints. This gave 20,920
candidates here versus 20,919 when cropping first. The additional
candidate did not make either top seven. A direct RMS and iterative
maximum check matched all saved picks. The diagnostic printed by the
script does not affect selection.

## Replay

Use #2247 Remote and S04 files with their repository manifests,
Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1, SciPy 1.17.1 and xlrd
2.0.2. The script checks source digests.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv" -o "$tmp/2173-id-partitionrisk-decisions.csv"
curl -fsSL "$base/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv" -o "$tmp/decisions.csv"
python3 -IB experiments/id_peakcontrast.py ../inputs "$tmp" "$tmp/decisions.csv"
git diff --exit-code -- experiments/id-peakcontrast-*.csv
```
