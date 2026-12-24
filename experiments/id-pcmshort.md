# No additional nonconstant copies down to 64 samples

[Plan](id-pcmshort-plan.md) · [Frozen runs](id-pcmshort-all.csv) · [Empty short interval](id-pcmshort-short.csv) · [Search results](id-pcmshort-results.txt) · [Metadata checks](id-pcmshort-check.txt)

There are **zero** maximal variable equal runs of 64–1,101 samples
across the 362 mono clips. All 116 longer copies in
[the long-run extraction](id-pcmleak.md)
reappear with identical positions. This holds before any short-run
signal screening. Silence, clipping, repetitive tones and common
technical material therefore cannot affect selection of *new*
edges. The proposed quality filters never encounter a short run.
This does not validate their specificity. Reversing time on the
second clip of each pair gives zero variable runs of at least 64.

| Pair category | Pairs tested | At least 64 varying exact samples |
|---|---:|---:|
| Same catalogue day |5,145|69|
| Different catalogue days |21,420|0|
| At least one outside the 231 |38,776|47|

Projecting all links onto the labelled subset leaves every #2141
component intact. Across all 20 chronological #2221 folds, the 449
repeated trial memberships have zero new training links to a query
or a hidden historical name. No model was fitted.

## Scope of the search

A varying equal run at least 64 samples long contains an aligned
32-sample key. If that key is constant, the equal run reaches a
change at one edge of the constant plateau. Include keys with 31
samples of that plateau and one differing sample, on both sides.
Probe every other-file offset in forward and reversed audio. A
short hash accelerates lookup. The entire key and then all samples
on a candidate shift must agree. No alignment estimate uses dates.
The [post hoc controls](id-pcmshort-check-plan.md) exercise all
32 phases on dense, constant and single-change signals at each
of four lengths. All 512 finder tests passed.

This extends [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
and [markrescue](id-markrescue.md)
beyond marked contexts. Copies with gain changes, shorter runs,
unobserved common encounters or equivalent signals on different
devices are outside this bound. A negative result cannot establish
independent animals.

## Replay

Python 3.11 and NumPy 2.3.5. Use ../inputs/S07 mono files and
#2141 edges, with the included long runs and sibling runoff
at 72e6cb5dc.

```sh
python3 -IB experiments/id_pcmshort.py ../inputs experiments/id-pcmleak-runs.csv | cmp - experiments/id-pcmshort-results.txt
python3 -IB experiments/id_pcmshort_check.py ../inputs/id-pcmfolds-edges.csv ../research-id-runoff/experiments/id-runoffmask-decisions.csv | cmp - experiments/id-pcmshort-check.txt
git diff --exit-code -- 'experiments/id-pcmshort-*.csv'
```
