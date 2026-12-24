# File centering reduced pooled contrast errors but gains depended on weighting

[Plan 9aa537b34](id-filecontrast-plan.md) · [Code](id_filecontrast.py) · [Decisions](id-filecontrast-decisions.csv) · [Files](id-filecontrast-files.csv) · [Groups and omissions](id-filecontrast-summary.csv)

**The planned transfer test failed.** Subtracting each recording's
median contrast reduced the pooled Brier error of the original
two-feature model in both directions. The gap alone remained better
on Remote. S04 results reversed between dates. The median requires
the entire file, including the target second and future audio.

| Test and weighting | Constant | Gap only | Raw plus gap | Centered plus gap | Replacement |
|---|---:|---:|---:|---:|---:|
| Remote, seconds |.2518|.2310|.3222|.2481|.3107|
| Remote, files |.2326|.2212|.2963|.2136|.2851|
| Remote, dates |.2332|.2161|.2971|.2139|.2838|
| S04, seconds |.2248|.1441|.1262|.1195|.1411|
| S04, files |.2259|.1424|.1091|.1159|.1212|
| S04, dates |.2224|.1357|.1203|.1208|.1344|

Lower scores are better. The replacement control keeps centered
model weights fixed but substitutes the source training mean for
the test file median. Equal weighting of files or date groups changes
which method has the lowest score on both panels. Centering beat raw
contrast in 30/33 Remote files versus 9/27 S04 files. It beat raw
after all 23 Remote date-group omissions, but never beat every
comparison in those omissions. Remote groups include filename
proxies. On S04 May 20 centering improved .1344 to .1176 and on
May 23 worsened .1061 to .1241.

## Annotation density

The file median was associated with the proportion of seconds
carrying worksheet marks (Spearman .675 Remote and .515 S04).
Correlations of that proportion with file-level Brier gain from
centering were .029 and .574. In contrast, the pooled seconds from
files with a majority marked gave worse scores after centering.
There were only three such Remote files and two S04 files. The
correlations weight files equally across the full range of marked
shares. The split below weights seconds within each stratum.
Neither estimates the causal role of annotation practice.

| Panel and file marked share | Seconds | Raw plus gap | Centered plus gap |
|---|---:|---:|---:|
| Remote ≤50% |2673|.3038|.1969|
| Remote >50% |1029|.3699|.3811|
| S04 ≤50% |3483|.1291|.1211|
| S04 >50% |229|.0821|.0940|

At the fixed 0.5 threshold, Remote marked hits rose from 30 to
227 of 1,523 and unmarked alerts from 11 to 26 of 2,179. The
centered model missed 10/13 seconds containing over 12 entries.
On S04 marked hits fell from 1,160 to 1,113 of 1,163 and unmarked
alerts fell from 572 to 502 of 2,549. Dense misses increased from
2/16 to 8/16. No interpretation as physical silence is justified.

## Replay

Reuse the [#2266 panel](https://github.com/alitsvin/whales2human/blob/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty.md).
For every complete second keep maximum adjacent log height gap and
log strongest-peak contrast. Compute one unlabeled median over each
file before training on all opposite-panel seconds. The spread and
mean used for logistic standardization come from training only.
Marked share is computed after scoring. Every baseline probability
matched within 1e-6. A separate BFGS calculation confirmed centered
and replacement predictions within 6e-10. These repeatedly analyzed
seconds share recording conditions and filtering context.

Use Python 3, NumPy 2.3.5 and SciPy 1.17.1. The input digest is checked.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-decisions.csv" -o "$tmp/seconds.csv"
python3 -IB experiments/id_filecontrast.py "$tmp/seconds.csv"
git diff --exit-code -- experiments/id-filecontrast-*.csv
```
