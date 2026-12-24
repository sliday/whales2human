# A half-millisecond shift can suppress an exact proposal

[Plan 6ed414f8d](id-boundarysplit-plan.md) · [Code](id_boundarysplit.py) · [Individual shifts](id-boundarysplit-decisions.csv) · [Variant totals](id-boundarysplit-variants.csv) · [Grouped summary](id-boundarysplit-summary.csv)

**None of the four evaluations met the 95% retention screen.**
Every loss of an originally exact two-row proposal was a refusal.
No originally exact proposal became an issued wrong grouping under
any of the 14 changes. On S07 both rules also exceeded the 5% limit
for new false splits among single rows originally left alone.

| Test, training | Windows | Exact under every shift / originally exact | Single rows newly split at least once / originally refused | Any partition change | Any issue decision change |
|---|---:|---:|---:|---:|---:|
| Remote, S04 |391|170/191 (89.0%)|3/86|96|55|
| S04, Remote |146|53/57 (93.0%)|0/57|46|7|
| S07, Remote |67|13/16 (81.3%)|4/30|17|9|
| S07, S04 |67|20/23 (87.0%)|3/29|17|11|

The two S07 models see the same 67 windows. Partition changes include
unissued candidates. Among the 47 Remote perturbations that suppressed
an exact proposal, 16 changed the candidate grouping and 31 kept the
original grouping below threshold. The corresponding counts of changed
groupings were 6/10 on S04, 0/5 and 1/5 on S07. These are repeated
perturbations of the same windows.

## Average over the 14 choices

| Test, training | Original → mean exact | Original → mean false single | Mean calls lost / gained | Mean exact lost / gained |
|---|---:|---:|---:|---:|
| Remote, S04 |191 → 189.14|11 → 10.00|5.79 / 2.50|3.36 / 1.50|
| S04, Remote |57 → 56.64|3 → 2.86|0.86 / 0.36|0.71 / 0.36|
| S07, Remote |16 → 15.71|1 → 1.36|0.43 / 0.50|0.36 / 0.07|
| S07, S04 |23 → 22.79|2 → 2.14|0.50 / 0.50|0.36 / 0.14|

Stable average counts can hide different windows crossing the threshold.
In the summary, columns through `any_overlap` count windows. Subsequent
columns average counts across variants, including `both_change` for
a simultaneous gate and partition change. In the variants and decisions
tables, shift zero is original and signed positions ±1 through ±7
give the earlier or later shift in time order.

## Sensitivity

| Test, training | Retention range dropping one date group | Dropping one file or component | New single-row split rate dropping one date group |
|---|---:|---:|---:|
| Remote, S04 |88.4–90.6%|88.4–90.6%|1.7–4.6%|
| S04, Remote |92.9–100%|91.5–95.2%|0%|
| S07, Remote |72.7–90.0%|80.0–86.7%|9.5–16.0%|
| S07, S04 |83.3–92.3%|86.4–90.9%|0–14.3%|

Remote includes filename proxies for unknown dates. S04 has only two
dates. S07 uses shared PCM components in place of files. No ties or new
clipping. In one S04 window and one S07 window the shifted excerpts
could overlap another of the seven cuts. Excluding these windows left
all primary numerators unchanged, reducing S07 single-row denominators
by one for each model.

## Procedure

Use the original unclipped windows of [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
and [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172).
Shift one 10 ms extraction window at a time by 48 samples at 96 kHz,
30 at 60 kHz or 22 at 44.1 kHz. Keep all seven identities fixed.
Enumerate unordered partitions by between-group variation. A direct
within-centroid calculation confirmed all decisions and masks.
Replay training means and scales from the frozen table and use fixed
coefficients and thresholds. The original model scores match within
1e-10. No new training or tuning. This sensitivity check on reused
worksheets supplies no distribution of actual mark errors or evidence
of caller identity.

Use the original S04, Remote and S07 files from the linked experiments
with the repository SHA-256 manifests. Tested with Python 3, NumPy
2.3.5, SciPy 1.17.1, xlrd 2.0.2 and SoundFile 0.13.1. Only CSVs are fetched below.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/2171-id-sharedmarks-anchors.csv"
curl -fsSL "$base/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv" -o "$tmp/2173-id-partitionrisk-decisions.csv"
for kind in support decisions; do
  curl -fsSL "$base/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments/id-riskmono-$kind.csv" -o "$tmp/2173-id-riskmono-$kind.csv"
done
python3 -IB experiments/id_boundarysplit.py ../inputs "$tmp"
git diff --exit-code -- experiments/id-boundarysplit-*.csv
```
