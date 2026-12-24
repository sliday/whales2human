# Two-mark delay ordering survives a simple loudness check on supplied anchors

[Plan 96a78490b](id-namebias-plan.md) · [Per second](id-namebias-decisions.csv) · [All subsets](id-namebias-summary.csv) · [Conditional swaps](id-namebias-results.txt)

Exploratory follow-up to [#2296](https://github.com/DenisSergeevitch/whales2human/pull/2296).
Lag outscored the two level controls on the supplied 20 seconds.
**All informative conditional swaps belong to one pair.** In the
ten seconds whose exact marks survived peak search, lag and simple
loudness each scored 80% using the original centers. These checks
cannot establish that lag works independently of recording conditions.

## Compare the same groups and galleries

Use the supplied names, two correct groups of two marks and earlier
gallery components from nameref. Measure demeaned RMS on each same
441-frame cut, median within query group and gallery clip, median of
clips per component then median of earlier component values per label.
Compare summed absolute differences on this linear scale. These costs
tie whenever the two query levels and two gallery levels span disjoint
intervals. The higher rule instead assigns the louder query group to
the larger historical median directly. The retrospective rule chooses
which label is usually louder within each pair using all outcomes.

|Rule|Correct / ties / reversed|Half-tie credit|Equal component credit|
|---|---:|---:|---:|
|Lag replay|14 / 6 / 0|85.0%|84.7%|
|Linear RMS distance|1 / 19 / 0|52.5%|51.4%|
|Higher prior median|13 / 0 / 7|65.0%|61.1%|
|Retrospective fixed louder label|13 / 0 / 7|65.0%|61.1%|

In every second the earlier higher-median rule agreed with the
retrospective pair preference. On the seven reversals against that
preference, lag had four strict successes and three ties. RMS cost
tied on all seven. All 14 strict lag successes occurred on RMS ties.

|Pair|Louder label|Seconds|Lag correct / ties|
|---|---|---:|---:|
|5130 / 5561|5130|2|2 / 0|
|5130 / 5561|5561|0|0 / 0|
|5560 / 5561|5560|8|5 / 3|
|5560 / 5561|5561|6|3 / 3|
|5560 / 5727|5560|3|3 / 0|
|5560 / 5727|5727|1|1 / 0|

Query cuts never reached the clipping flag. At ≤3 dB difference
lag scored 7 correct and one tie, versus 7 and five above 3 dB.
Among ten complete namechain inputs, lag scored 6 correct and four
ties on original centers, compared with eight correct and two reversed
by louder group. On the remaining ten, lag scored eight correct and
two ties versus five correct and five reversed. These are small,
selected groups. Clipping and level contrast do not quantify noise.

|February 2005|Seconds|Lag credit|Higher credit|
|---|---:|---:|---:|
|2|2|100%|100%|
|3|14|82.1%|57.1%|
|7|3|100%|66.7%|
|17|1|50%|100%|

## Conditional challenge

Of 262,144 component swaps, 625 preserve both the earlier-group
and louder-group label counts within every pair. Four reach the
observed lag credit under either weighting (0.64%). Mean conditional
credits were 66.0% per second and 64.6% per component. This passed
the stated diagnostic, but only 5560/5561 permits any swaps under
the constraints. All 13 of its components can change. The other
five components are fixed. Echoes, level ratios, shared gain or
label construction may still affect lag. Both labels and correct
memberships were given. This is no measure of identification.

## Replay

Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) via
[id-pooledlag](id-pooledlag-features.csv). Python 3.11.6 with
NumPy 2.3.5. Supply the original S07 folder under INPUT. The main
program checks SHA-256 for the S07 release and all input tables.
The verifier independently recomputes RMS from integer sample sums,
checks distance ties with decimal arithmetic and factors swaps by
label pair.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/anchors.csv"
q="$d/queries.csv"
c="$d/chain.csv"
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$a"
curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-nameref-decisions.csv" -o "$q"
curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namechain-decisions.csv" -o "$c"
python -IB experiments/id_namebias.py INPUT "$a" "$q" "$c" | cmp - experiments/id-namebias-results.txt
python -IB experiments/id_namebias_check.py INPUT "$a" "$q"
git diff --exit-code -- experiments/id-namebias-*.csv
```

## If the center moves

A [post hoc replay](id-namecenter.md) moved each query window to
the strongest local filtered sample within 88 frames of its supplied
annotation. Lag retained all 14 strict successes but one tie became
a reversal. The level rule retained 13 correct orders. On the ten
previously recovered quartets, the lag score fell to 75% with half
credit per tie, versus 80% for level. This small, selected subset
does not establish which rule would work better on new recordings.
