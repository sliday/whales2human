# Rec-C: check the scores without fetching the recordings

These are the four examples requested in [review](https://github.com/DenisSergeevitch/whales2human/pull/2684#pullrequestreview-6498575031).[1] They illustrate the same test, not new observations. The full tables let you recount every assignment offline. The excerpts alone let you recompute a subset of the scores, not the entire 12/12 from waveforms.

## All 8,640 scores

| Seconds after start | At the estimated arrival | Pressure 137 ms later |
| --- | --- | --- |
| 7–8 | [7-aligned.tsv](7-aligned.tsv) | [7-shifted.tsv](7-shifted.tsv) |
| 12–13 | [12-aligned.tsv](12-aligned.tsv) | [12-shifted.tsv](12-shifted.tsv) |

Each table has 12 rows, labeled by scheduled event, and 180 score columns, labeled by zero-based UTC catalog key. These tables store the scores returned by `choose.match` to [hold.py](../hold.py) as round-trip decimals, without the six-place rounding in the case table. Do not take the highest alone. A listed key identifies a start only if it is the **only** score at or above 0.15.

From `experiments/drive-contrast`, use Python 3.12. This first check needs only the standard library. It checks all candidate sets against the [published cases](../result.txt), including the miss at 139 and both shifted controls:

```bash
python -I -B - <<'PY'
from pathlib import Path
import csv, math

e = Path('evidence')
ids = [82, 83, 137, 138, 139, 141, 142, 163, 164, 165, 169, 170]
for s in (7, 12):
    for timing in ('aligned', 'shifted'):
        with (e / f'{s}-{timing}.tsv').open() as f:
            head, *rows = csv.reader(f, delimiter='\t')
        assert head == ['event', *map(str, range(180))]
        assert [int(row[0]) for row in rows] == ids
        for j, (_, *values) in zip(ids, rows, strict=True):
            v = list(map(float, values))
            assert len(v) == 180 and all(math.isfinite(x) and 0 <= x <= 1 for x in v)
            hits = [k for k, x in enumerate(v) if x >= 0.15]
            expected = [j] if s == 7 else ([] if j == 139 else list(range(180)))
            assert hits == ([] if timing == 'shifted' else expected), (s, timing, j, hits)
        print(s, timing, 'checked', len(rows), 'starts')
PY
```

The first two rows are November 30 (2/2 listed alone at second 7); the other ten are January 12 (10/10). Second 12 returns all keys on 11 rows and none on 139. Neither shifted table has any hit. These are paired measurements, not 8,640 trials.

## Four pressure cuts and one voltage

| Scheduled event (UTC) | Rec-C file start (UTC) | File offset to cut (s) | Prefix | Range (m, rounded) |
| --- | --- | ---: | --- | ---: |
| 2023-11-30 04:36:15 | 04:00:37 | 2138 + 7 | `82-7` | 83.888457 |
| 2023-11-30 04:36:15 | 04:00:37 | 2138 + 12 | `82-12` | 85.657985 |
| 2023-11-30 10:54:30 | 10:33:40 | 1250 + 7 | `83-7` | 55.142635 |
| 2024-01-12 08:26:55 | 07:45:06 | 2509 + 7 | `138-7` | 28.206785 |

Each prefix has four unfiltered one-second pressure files `-0.f32` to `-3.f32` (Tetra-Top, A, B and C respectively, in Pa) and one `.f64` file (a single little-endian float64 straight-line range in metres derived from the two tracks at that second). `v138.f32` is the speaker voltage in V for key 138 at 7–8 s. All `.f32` files are headerless, 100,000 little-endian float32 samples at 100 kHz. Use the binary ranges, not the rounded display. None of these files contains tracks or coordinates.

**Attribution.** Jörg Rychen et al., *WhaleSonic*, ETH Zürich, 2026. The sample excerpts and derived ranges retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), not the repository MIT license.[2][3] We extracted decoded slices and calculated distances; see [all authors and archive links](../README.md#credit-and-scope), [pressure pins](../pressure.sha256) and [voltage pins](../seven.sha256). The pins cover the decoded files, not the HDF5 containers.

## Recompute a positive, two alternatives and their time controls

With NumPy 2.5.5 and SciPy 1.18.1, still in `experiments/drive-contrast`, this checks all 21 original hashes and compares the supplied voltage against the three second-7 cuts. No ETH access, other PR or HDF5 reader is needed.

```bash
python -I -B - <<'PY'
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.signal import butter, sosfiltfilt, correlate

e = Path('evidence')
pins = {n: h for name in ('pressure', 'seven')
        for h, n in (r.split() for r in Path(name+'.sha256').read_text().splitlines())
        if n != 'utc.txt'}
for path in [*e.glob('*.f32'), *e.glob('*.f64')]:
    assert sha256(path.read_bytes()).hexdigest() == pins[path.name]
assert len(list(e.glob('*.f32'))) == 17 and len(list(e.glob('*.f64'))) == 4
sos = butter(4, [3000, 22000], fs=100000, btype='bandpass', output='sos')
def wave(path):
    x = np.fromfile(path, '<f4').astype(float)
    assert x.shape == (100000,) and np.isfinite(x).all()
    return sosfiltfilt(sos, x)

def peak(x, y, i, delay):
    a = x[i:i+25000]
    z = y[i+delay-400:i+delay+25400]
    assert len(z) == 25800
    ss = np.r_[0., np.cumsum(z*z)]
    norm = np.linalg.norm(a) * np.sqrt(ss[25000:] - ss[:-25000])
    return max(abs(correlate(z, a, 'valid', method='fft')) / norm)

def compare(s, key, path, events):
    x = wave(path)
    for j in events:
        d, = np.fromfile(e/f'{j}-{s}.f64', '<f8')
        ys = [wave(e/f'{j}-{s}-{k}.f32') for k in range(4)]
        for timing, shift in [('aligned', 0), ('shifted', 13700)]:
            delay = round(d * 100000 / 1450) + shift
            score = min(sorted(peak(x, y, i, delay) for y in ys)[1] for i in (5000, 50000))
            tab = np.loadtxt(e/f'{s}-{timing}.tsv', skiprows=1)
            reported, = tab[tab[:, 0] == j, 1+key]
            np.testing.assert_allclose(score, reported, atol=1e-9, rtol=0)
            print(s, key, j, timing, round(float(score), 6))

compare(7, 138, e/'v138.f32', [82, 83, 138])
PY
```

For voltage 138 the aligned / shifted scores are 0.035369 / 0.036434 on 82, 0.031382 / 0.028935 on 83 and **0.277265 / 0.028064** on 138. That last aligned score was the weakest listed match at second 7.

**Optional: use the reference subset from review.** If you already have the other decoded voltages, set `root` to their parent directory in the Python block above. Use `seven/vNNN.f32` for second 7 and `data/vNNN.f32` for second 12. Check them against [seven.sha256](../seven.sha256) and the [second-12 manifest](https://github.com/ERuban/whales2human/blob/437079ca05c6901c33f7d9128f3fe5fd538ade19/experiments/drive-catalog/library.sha256), respectively. Append these lines before the closing `PY`:

```python
for key in [*range(67, 72), *range(76, 84), 146, 147, 150]:
    compare(7, key, root/'seven'/f'v{key:03d}.f32', [82, 83, 138])
for key in (146, 147, 150):
    compare(12, key, root/'data'/f'v{key:03d}.f32', [82])
```

With the included 138 this tests 17 references at second 7 and three at second 12. At second 7 only the listed key passed for each of 82, 83 and 138. On the **same start 82** at second 12, 146, 147 and 150 all passed (0.443515, 0.443549, 0.443987). No shifted score passed. This smaller check cannot rule out additional matches outside its reference set. The [full replay](../README.md#how-to-check) uses both complete libraries and all 120 pressure and range files.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/2684 — Review of #2684 by DenisSergeevitch
[2] https://doi.org/10.3929/ethz-b-000722140 — WhaleSonic, Rychen et al.
[3] https://api.datacite.org/dois/10.3929/ethz-b-000722140 — ETH Zürich, license and authors
