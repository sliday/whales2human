# Adjacent peaks preserved six of eighteen possible overlaps

[Plan](id-interleavepool-plan.md) · [Frozen proposals](id-interleavepool-proposals.csv) · [Matches](id-interleavepool-windows.csv) · [Components](id-interleavepool-components.csv) · [Summary](id-interleavepool-summary.csv)

Scan every run of four among the 13 time-sorted peaks in each
[nameoverlap](id-nameoverlap.md) component. Only **six components**
admitted a clean alternating or nested quartet among adjacent peaks.
All 12 matching windows alternated. Components 214 and 276 supplied
three each, 225 and 277 supplied two each, 174 and 304 supplied one
each. Only 174 lacked both earlier labels as a pair.

| Population | Components | Any four overlap ceiling | Adjacent overlap | Expected under shuffle | Matching windows | Expected windows |
|---|---:|---:|---:|---:|---:|---:|
| All | 173 | 18 | 6 | 7.12 | 12 / 1730 | 10.21 |
| Both earlier | 19 | 9 | 5 | 3.39 | 11 / 190 | 4.77 |
| All, span ≤600 ms | 173 | 18 | 6 | 6.30 | 12 / 1615 | 8.71 |
| Both earlier, span ≤600 ms | 19 | 9 | 5 | 3.25 | 11 / 174 | 4.56 |

The ceiling always permits any span. All adjacent gaps exceed 10 ms.
Among all components 14 allowed alternation and 16 allowed nesting
when skips were permitted. The shuffle expected 3.62 alternating
and 4.45 nested components without skips. These two counts can
overlap. The observed component total falls below the null on all
data but exceeds it on the earlier-label subset. Removing February 1
reverses the full-sample comparison. Within the earlier subset,
omitting any date leaves 3–5 components, above expectations of
1.30–3.36. Two pairs supply all five cases, 5560/5561 and 5560/5727.

## Burden and limits

Of 1,730 windows, 1,543 lacked four clean matches, 137 had one
matched row and 38 were other unsupported arrangements. On 127
single-row components alone, 107 windows matched one row and
1,163 were incomplete. One further component contained multiple
rows with a single label. No clean same-label interleaving occurred.
No algorithm was asked to classify these windows. Unresolved peaks
cannot be treated as false detections. S07 supplies one mono view,
with repeated PCM merged. Catalogue rows do not verify caller count.

The exact shuffle conditions on the full candidate composition and
moves matches including unmatched slots uniformly among the same
13 positions. It destroys within-row timing. A suffix recursion
counts multiset permutations with no qualifying window across all
ten starts. One occurrence suffices. A separate four-draw calculation
verifies the expected number of windows, and exhaustive disjoint
bit masks reproduce the component probabilities for all 46 nonzero
scans. These are descriptive expectations on reused observations.

## Replay

After [nameoverlap](id-nameoverlap.md) in the same experiments
directory, reuse its anchor file and Python 3.11 standard library.

```bash
python3 -IB experiments/id_interleavepool.py "$tmp/anchors.csv" experiments
python3 -IB experiments/id_interleavepool_check.py
git diff --exit-code -- experiments/id-interleavepool-*.csv
```
