# Spectral fractions lost four Remote answers and gained none on S04

[Plan b69f89c9f](id-poolrank-plan.md) · [Code](id_poolrank.py) · [Decisions](id-poolrank-decisions.csv) · [Files, date groups and omissions](id-poolrank-summary.csv)

**Neither transfer passed.** When ranking Remote candidates with
the S04 model, adding four spectral energy fractions recovered two
correct proposals and lost six. It completed four previously incomplete
two-row sets but lost ten. The Remote model left S04 two-row set
coverage and exact answer counts unchanged. The fitted height-only
ranker reproduced the original top seven throughout.

| Test, ranking | Mark hits / targets | Complete sets | Complete doubles | Correct / calls | Errors / calls | Single-row calls |
|---|---:|---:|---:|---:|---:|---:|
| Remote, height |2265/2737|138/391|99/281|84/237|153/237|22|
| Remote, augmented |2183/2737|127/391|93/281|80/226|146/226|21|
| S04, height |902/1022|81/146|33/83|21/57|36/57|1|
| S04, augmented |897/1022|80/146|33/83|21/55|34/55|1|

On Remote, the augmented ranking yielded 140 calls on incomplete
sets versus 147 for height. On complete doubles it refused 12
versus 14 and issued one wrong partition under each rule. Of 191
original supplied-time hits, 76 versus 80 survived. S04 had 34
versus 36 incomplete calls. For both rules it had 12 refusals and
zero wrong answers on complete doubles, retaining 21 of 57 original
hits. One S04 window clipped per rule and remained in the analysis.

## Stability and limits

Dropping any of 23 Remote date groups or 31 files left 3–7 fewer
complete doubles and 2–4 fewer correct proposals with spectral
features. All 15 S04 file omissions gave ties on both counts.
May 20 had 81 doubles and May 23 just two, below the planned 20
when May 20 was omitted. Neither date showed an advantage. Remote
groups include filename proxies. Repeating test omissions leaves
the opposite-corpus model fixed.

These familiar windows can overlap and the frequency fractions can
reflect site, equipment or background. This check assesses only one
fixed feature set and selection rule. Other peaks can be real signals.
Neither recovery of an annotated set nor a correct grouping verifies
an animal's identity.

## Method and checks

Freeze [#2247](https://github.com/DenisSergeevitch/whales2human/pull/2247)
bounds, peak detection and grouping. Continue its height-ordered
>10 ms exclusion to exhaustion as in
[#2248](https://github.com/DenisSergeevitch/whales2human/pull/2248).
Treat a surviving peak within 2 ms of one of the seven marks as
positive. Score every candidate by a logistic model fitted only on
the opposite panel. Keep seven per window. Require all seven times,
two rows, a proposal and the correct partition.

| Training | Positive / candidates | Intercept | Relative log height | 3–7 kHz | 7–11 | 11–15 | 15–20 |
|---|---:|---:|---:|---:|---:|---:|---:|
|Remote|2605/32037|−4.7378|2.3296| | | | |
|Remote|same|−4.7473|2.3012|0.0840|0.0255|−0.0565|−0.2039|
|S04|978/13986|−5.4794|2.5423| | | | |
|S04|same|−5.4557|2.5349|0.0477|−0.1278|0.2591|−0.1746|

Slopes are for training-standardized features. Spectral fractions
share a denominator and sum to one on nonzero cuts. Their individual
weights are descriptive. A separate Newton solution using the
explicit logistic Hessian reproduced the selected peaks. The
script checks baseline picks, masks, scores, decisions and support.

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
python3 -IB experiments/id_poolrank.py ../inputs "$tmp" "$tmp/decisions.csv"
git diff --exit-code -- experiments/id-poolrank-*.csv
```
