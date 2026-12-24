# How to check the two November examples

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6497999811) asked whether the catalog entries share a signal and how close the leaders were.[1] This is a post hoc check on the **same** inputs. None of the scores, labels or rules in the [original test](../plan.md) changed.

## What is here

- [scores.tsv](scores.tsv) contains both complete score matrices, not just the best matches. Each stage has 13 receiver views × 180 keys × 2 timings. Each row gives the two scores for one view and key. To reconstruct a `scan.py` binary, take one stage in file order, parse the last two columns as float64, reshape to `(13, 180, 2)`, transpose axes to `(0, 2, 1)` and write little-endian float64 in C order. The decimals round-trip to the original binary values.
- [margins.tsv](margins.tsv) ranks the **aligned** column within each view. Subtract the second score from the first before rounding. The median gap is 0.00000662. The 0.00005 comparison suggested in review describes the scale of these gaps; it is not an acceptance threshold.
- [voltage.tsv](voltage.tsv) gives signed, zero-lag Pearson correlations against key 146, including its self-comparison. W1 and W2 are samples `[5000:30000]` and `[50000:75000]` of second 12. The first two columns after the key use raw voltage, the next two use the same whole-second 3–22 kHz filter as the pressure test.
- [alignment.tsv](alignment.tsv) checks whether a small delay accounts for the low zero-lag values. Hold 146 fixed. On filtered W1 choose the largest absolute cosine over the original ±400-sample search. A positive lag moves the candidate slice later. Report the signed cosine there, then use that **same lag** on W2 without searching again. W2 was already inspected, not a blind holdout. The pressure matcher still uses its own original lags, never this table.

## Two excerpts and their license

Jörg Rychen et al., *WhaleSonic*, ETH Zürich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), not the repository's MIT license.[2][3] See the [full author list and recording links](../README.md#credit). We extracted the unfiltered second `[12, 13)` relative to each scheduled event and stored the decoded samples without rescaling. The ranges are derived straight-line distances at second 12. No tracks or coordinates are included.

| View | Event start (UTC) | Offset of cut in recording (s) | Range (m) | Original pins |
|---|---|---:|---:|---|
| 70 C, control | 2023-11-26 11:46:17 | 1095 + 12 | 27.77919462279055 | [search](../search.sha256) |
| 78 A, disputed | 2023-11-27 21:44:25 | 522 + 12 | 105.17152822434075 | [check](../check.sha256) |

Each prefix (`70C`, `78A`) has four headerless `.f32` files: `-0` to `-3` are Tetra-Top, A, B, C on that receiver. Each contains 100,000 little-endian float32 pressure samples in Pa at 100 kHz. The `.f64` holds one little-endian float64 range in metres. The digests cover the decoded files, not the HDF5 containers.

## Quick replay without downloading November recordings

Use the [pinned Python environment](../README.md#replay), Bash and an absolute `D` outside the repository. From the repository root run `cd experiments/drive-catalog`. If the voltage library is not already in `D`, run `python -I -B cuts.py "$D" library`. Neither block needs `search` or `check` downloads.

Check the ten files against their original manifests and recompute all 720 scores in these two views:

```bash
python -I -B - "$D" <<'PY'
import csv, sys
from hashlib import sha256
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path.cwd()))
import cuts, scan

root = Path(sys.argv[1])
e = Path('evidence')
cuts.verify(root, 'library')
lib = scan.library(root)
with (e/'scores.tsv').open() as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
for stage, view in [('search', '70C'), ('check', '78A')]:
    pins = [s.split() for s in Path(stage+'.sha256').read_text().splitlines()]
    files = [(h, n) for h, n in pins if n.startswith(view)]
    assert len(files) == 5
    for h, n in files:
        assert sha256((e/n).read_bytes()).hexdigest() == h
    dist, = np.fromfile(e/(view+'.f64'), '<f8')
    ys = [scan.pressure_or_drive(e/f'{view}-{k}.f32') for k in range(4)]
    group = [r for r in rows if r['stage'] == stage and r['event']+r['receiver'] == view]
    assert [int(r['key']) for r in group] == list(range(180))
    for col, h in [('aligned', 0), ('shifted_137ms', 13700)]:
        scores = scan.compare(lib, ys, round(dist*100000/1450), h)
        saved = [float(r[col]) for r in group]
        np.testing.assert_allclose(scores, saved, rtol=0, atol=1e-9)
        print(view, col, len(scan.hits(scores)), 'key 146:', round(float(scores[146]), 6))
PY
```

Expect 180 aligned hits and zero shifted hits in each view. For key 146, the respective scores are 0.558408 and 0.009441 on 70 C, 0.607163 and 0.004436 on 78 A. These examples do not independently check the other 24 views. For those, use the [full replay](../README.md#replay).

Check both voltage tables with direct dot products at all 801 offsets. Expect 179 non-self comparisons, maximum absolute lag 6 samples and minimum cosines 0.996146 and 0.990511:

```bash
python -I -B - "$D" <<'PY'
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path.cwd()))
import cuts, scan

root = Path(sys.argv[1])
e = Path('evidence')
cuts.verify(root, 'library')
def voltage(k):
    path = root / f'v{k:03d}.f32'
    return np.fromfile(path, '<f4').astype(float), scan.pressure_or_drive(path)

def window(x, start, lag=0):
    return x[start+lag:start+lag+scan.N]

def cosine(a, b):
    return (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))

ref = voltage(146)
u, w = scan.START
zero = np.loadtxt(e/'voltage.tsv', skiprows=1)
shift = np.loadtxt(e/'alignment.tsv', skiprows=1)
assert zero.shape == (180, 5) and shift.shape == (180, 4)
for k in range(180):
    v = voltage(k)
    rs = [np.corrcoef(window(a, i), window(b, i))[0, 1]
          for a, b in zip(ref, v) for i in (u, w)]
    np.testing.assert_allclose(zero[k], [k, *rs], rtol=0, atol=1e-10)
    a = window(ref[1], u)
    peaks = [cosine(a, window(v[1], u, j)) for j in range(-400, 401)]
    lag = int(np.argmax(np.abs(peaks))) - 400
    later = cosine(window(ref[1], w), window(v[1], w, lag))
    np.testing.assert_allclose(shift[k], [k, lag, peaks[lag+400], later], rtol=0, atol=1e-10)
other = shift[shift[:, 0] != 146]
print(len(other), max(abs(other[:, 1])), other[:, 2:].min(axis=0))
PY
```

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/2676 — Review of #2676 by DenisSergeevitch
[2] https://api.datacite.org/dois/10.3929/ethz-b-000722140 — WhaleSonic data and license metadata, ETH Zürich
[3] https://doi.org/10.3929/ethz-b-000722140 — WhaleSonic
