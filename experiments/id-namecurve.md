# Full-curve distance resolved most lag ties incorrectly

[Plan d10580161](id-namecurve-plan.md) · [Paired costs](id-namecurve-decisions.csv) · [All transitions, dates and omissions](id-namecurve-summary.csv)

**The full curve failed the planned test.** On original centers it
resolved one of six lag ties correctly, reversed the other five
and lost the strict success at component 239 second 1. On refined
centers it resolved one of five ties correctly and the other four
incorrectly, preserved all 14 strict successes and retained the
reversal at 211:1. The sole correct tie resolution was 304:1 on
both readings. Every error concerned 5560/5561 on February 3.

|Centers|Group|Seconds|Lag credit|Curve credit|Correct / wrong tie resolutions|Strict wins lost|
|---|---|---:|---:|---:|---|---:|
|Original|All|20|85.0%|70.0%|1 / 5|1|
|Original|5560/5561|14|78.6%|57.1%|1 / 5|1|
|Original|Other pairs|6|100%|100%|0 / 0|0|
|Refined|All|20|82.5%|75.0%|1 / 4|0|
|Refined|5560/5561|14|75.0%|64.3%|1 / 4|0|
|Refined|Other pairs|6|100%|100%|0 / 0|0|

Lag receives half credit per tie. There were no full-curve ties.
Weighting the 18 components equally gives 84.7% versus 69.4% on
original centers and 81.9% versus 75.0% on refined centers.

|February 2005|Seconds|Original lag / curve points|Refined lag / curve points|
|---|---:|---|---|
|2|2|2 / 2|2 / 2|
|3|14|11.5 / 8|11 / 9|
|7|3|3 / 3|3 / 3|
|17|1|0.5 / 1|0.5 / 1|

Only omitting February 3 reverses the overall comparison, leaving
six seconds and one tie. The result is highly date dependent.
Date omissions summarize fixed predictions, keeping earlier
gallery dates intact.

## Scope and replay

Reuse the two labels, groups and original centers of
[#2296](https://github.com/DenisSergeevitch/whales2human/pull/2296)
and the annotation-guided shifts of
[#2298](https://github.com/DenisSergeevitch/whales2human/pull/2298).
The same records were used to motivate this check. Neither the
groups nor the candidate names were inferred. This experiment
cannot measure recognition of an unknown caller.

Keep gallery medians of first maxima for scalar replay. For the
unbinned comparison, mean absolute autocorrelation normalized by
zero lag across marks in a clip, then average per name within
each prior component and equally across components. Use all 132
lags 89–220, with summed mean squared distances across both
assignments. The independent check uses direct products and
inverse counts for individual gallery windows.

Use Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips)
and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) via
[id-pooledlag](id-pooledlag-features.csv). Python 3.11.6 with
NumPy 2.3.5. Put S07 under INPUT. All inputs are digest checked.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/anchors.csv"
q="$d/queries.csv"
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$a"
curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-nameref-decisions.csv" -o "$q"
for key in marks decisions
do
  curl -fsSL "$base/f132a3f1353f97452b9de91f1ee48c1558720fb1/experiments/id-namecenter-$key.csv" -o "$d/id-namecenter-$key.csv"
done
python -IB experiments/id_namecurve.py INPUT "$a" "$q" "$d"
python -IB experiments/id_namecurve_check.py INPUT "$a" "$q" "$d"
git diff --exit-code -- experiments/id-namecurve-*.csv
```

## Reference availability

The [matched-context check](id-namecalendar.md) restricted both names
to shared earlier dates or shared recording components. The scalar
orders stayed unchanged wherever both references remained. Only
5560 and 5561 shared usable components. Removing January 23 left one
of 14 queries supported under that restriction. The available data
cannot separate a persistent acoustic difference from dependence
on a particular reference date.
