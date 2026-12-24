# The gap at the seven-pick boundary beat both neighboring gaps

[Plan 99f0b7f70](id-gapplacebo-plan.md) · [Code](id_gapplacebo.py) · [Predictions](id-gapplacebo-decisions.csv) · [Files, dates and omissions](id-gapplacebo-summary.csv)

**Both planned comparisons passed.** Given seven worksheet marks
and approximate endpoints, the seventh-to-eighth height ratio
predicted whether the seven strongest separated picks covered
the entire target set. Using either adjacent gap instead gave
higher Brier error in both transfer directions. This checks
specificity at a supplied selection boundary. It cannot determine
how many clicks occurred.

| Test, training | Complete / windows | Constant | Height contrast | Gap 6/7 | Gap 7/8 | Gap 8/9 |
|---|---:|---:|---:|---:|---:|---:|
| Remote, S04 |138/391|.2691|.2408|.2790|.1512|.2839|
| S04, Remote |81/146|.2877|.2181|.3128|.1032|.2951|

| Test | Contrast plus 6/7 | Contrast plus 7/8 | Contrast plus 8/9 |
|---|---:|---:|---:|
| Remote |.2403|.1716|.2432|
| S04 |.2390|.1415|.2223|

Lower is better. Adding contrast to 7/8 worsened its pooled score
on both panels. Each of the seven models was fitted separately
with the same training-only scaling and logistic penalty. Contrast
divides the seventh height by median absolute filtered amplitude
over the context. A gap is the log of a ratio of successive peak
heights after greedy 10 ms suppression. Only rank nine had to be
added to the original search. The target stayed fixed at seven
unique matches within 2 ms.

## How much depends on a single date?

Dropping any of 23 Remote date groups, gap 7/8 beat the strongest
single-feature or constant control by at least .0637. The contrast
plus 7/8 comparison beat all its specified controls by at least
.0470. S04 had only one eligible omission. May 20 alone gave .1061
for 7/8 and .1425 with contrast. May 23 had five windows and only
one complete set, below the planned 20-window minimum. Neither
comparison reversed after dropping any one file (31 Remote and
15 S04). With equal file weight the gap-only scores were .1424 and
.1012. Equal date weights gave .1370 and .0647, giving those five
May 23 windows half the weight on S04.

These are reused, sometimes overlapping worksheet windows. Remote
groups include filename proxies. This is a control for the earlier
[#2255 result](https://github.com/alitsvin/whales2human/blob/e27c5ebb8f8d894d0cd27815c696104ea2f4a4f7/experiments/id-eighthpeak-controls.md).
It does not resolve the date dependence observed on S07 in
[#2257](https://github.com/DenisSergeevitch/whales2human/pull/2257).
The two adjacent models share heights with the primary one. Neither
shared peaks nor these fitted scores provide caller identities.

## Replay

The script checks hashes, original eight ranks, target, ratio, gap
and previous predictions. A separate Newton solution confirmed all
seven sets of predictions to within 1e-6 in both directions. Use the
original Remote and S04 audio in the repository manifests. Tested with
Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1 and SciPy 1.17.1.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv" -o "$tmp/times.csv"
curl -fsSL "$base/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak-decisions.csv" -o "$tmp/original.csv"
curl -fsSL "$base/e27c5ebb8f8d894d0cd27815c696104ea2f4a4f7/experiments/id-eighthpeak-controls-decisions.csv" -o "$tmp/controls.csv"
python3 -IB experiments/id_gapplacebo.py ../inputs "$tmp/times.csv" "$tmp/original.csv" "$tmp/controls.csv"
git diff --exit-code -- experiments/id-gapplacebo-*.csv
```
