# What the sweep can tell us about timing

This is a **post hoc** check of [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6499448186) of `5461095`. No changes to [the plan](../plan.md), scores or assignments. Use the [full replay](../README.md#replay) setup, working in `experiments/drive-catalog` with the environment active and `D` pointing to the verified [S09](../../../SOURCES.md#s09-whalesonic) inputs. The first check needs only the library; the second needs all 26 views, not just the two examples here.

## Voltage alone

For each raw 250 ms window, take the strongest Fourier bin in each successive 10 ms Hann frame at 100 kHz. Zero padding gives a 10 Hz grid, not 10 Hz resolving power. Also measure the fraction of squared voltage left in the window after the planned whole-second filter. This is not the fraction of received acoustic energy.

```bash
python -I -B - "$D" <<'PY'
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path.cwd()))
import cuts, scan
root = Path(sys.argv[1])
cuts.verify(root, 'library')
for i in scan.START:
    freqs, retained = [], []
    for j in range(180):
        path = root / f'v{j:03}.f32'
        raw = np.fromfile(path, '<f4').astype(float)[i:i+25000]
        filtered = scan.pressure_or_drive(path)[i:i+25000]
        frames = raw.reshape(25, 1000) * np.hanning(1000)
        spectrum = abs(np.fft.rfft(frames, n=10000, axis=1))
        freqs.append(10 * spectrum.argmax(axis=1))
        retained.append((filtered @ filtered) / (raw @ raw))
    print(i, np.min(freqs), np.max(freqs), np.min(np.diff(freqs, axis=1)),
          round(min(retained), 5), round(max(retained), 5))
PY
```

| Offset (samples) | Peak bins across drives and frames (Hz) | Smallest step within a drive (Hz) | Filtered / raw squared voltage |
| ---: | ---: | ---: | ---: |
| 5000 | 2480–2950 | +10 | 0.08809–0.08817 |
| 50000 | 3360–3840 | +20 | 0.75254–0.75268 |

All 180 traces sweep upward. The first window lies mostly below the 3 kHz lower filter edge. Normalizing the remaining signal can still yield a strong match. The [two-window cosines](alignment.tsv), not just similar frequency ranges, show why these references are hard to separate.

## Short offsets and peak locations

Move the **center** of the original ±400-sample search later by 1,000 or 3,000 samples, keeping the range, score and threshold. Print only views with any passes. Separately, inspect peaks at the original center for every key, then widen the search to ±500 samples for the listed key alone. The latter comparison is diagnostic, not a new scoring rule. Tetra-B is channel index 2 (Top, A, B, C).

```bash
python -I -B - "$D" <<'PY'
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path.cwd()))
import cuts, scan
root = Path(sys.argv[1])
cuts.verify(root, 'library')
from scipy.signal import correlate
lib = scan.library(root)
near, total, wider, db = 0, 0, [], []
for stage in ('search', 'check'):
    cuts.verify(root, stage)
    for j, r in cuts.pairs(stage):
        view = f'{j}{r}'
        dist, = np.fromfile(root / f'{view}.f64', '<f8')
        d = round(dist * 100000 / 1450)
        ys = [scan.pressure_or_drive(root / f'{view}-{k}.f32') for k in range(4)]
        counts = [len(scan.hits(scan.compare(lib, ys, d, h))) for h in (1000, 3000)]
        if any(counts):
            print(view, *counts)
        if view == '81C':
            print('key 81:', *(round(float(scan.compare(lib, ys, d, h)[j]), 6) for h in (0, 500)))
        v = scan.pressure_or_drive(root / f'v{j:03}.f32')
        for bank, i in zip(lib, scan.START):
            start = i + d
            for k, y in enumerate(ys):
                z = y[start-400:start+25400]
                cs = np.r_[0., np.cumsum(z*z)]
                raw = scan.irfft(bank * scan.rfft(z, n=scan.K), n=scan.K)[:, :801]
                corr = abs(raw) / np.sqrt(cs[25000:] - cs[:-25000])
                assert (corr.max(axis=1) >= 0.15).all()
                lag = corr.argmax(axis=1) - 400
                near += (abs(lag) >= 390).sum()
                total += len(lag)
                if r == 'D' and k == 2:
                    db.append(corr.max(axis=1).min())
                z = y[start-500:start+25500]
                cs = np.r_[0., np.cumsum(z*z)]
                a = correlate(z, v[i:i+25000], mode='valid', method='fft')
                best = (abs(a) / np.sqrt(cs[25000:] - cs[:-25000])).argmax() - 500
                if abs(best) > 400:
                    wider.append((view, int(best)))
print(near, total, round(float(min(db)), 6), wider)
PY
```

| View | +10 ms passes | +30 ms passes |
| --- | ---: | ---: |
| 81 B | 180 | 0 |
| 81 C | 180 | 0 |
| 67 D | 175 | 0 |
| 69 D | 0 | 180 |
| Other 22 combined | 0 | 0 |
| Total out of 4,680 per offset | 535 | 180 |

- At 81 C, key 81 scores 0.597264 at the original center and 0.661697 with the search centered 5 ms later. This does not estimate an arrival time.
- Of 37,440 aligned peaks (26 views × 180 keys × 4 sensors × 2 windows), 1,234 lie within ten samples of either search edge. Rec-D Tetra-B's minimum peak is 0.241157, above 0.15 even on this flagged channel.
- With the wider search, **10/208** listed-key sensor-windows peak beyond ±4 ms, all on Nov 27 (**10/128**, versus 0/80 on Nov 26). Offsets in samples: 79 B (420, 456), 80 B (438, 432, 430), 80 C (460), 81 C (436, 435, 442), 80 D (436). These are not ten independent transmissions. A future timing test should check at least ±5 ms and distinguish delayed paths before interpreting a peak as a direct arrival.

## Local sequence

The draft opened Dec 24 at 14:29:08 UTC **after** local analysis. Public cherry-picks have committer times 14:28:37, 14:29:37 and 14:29:37 UTC on Dec 24. Their author times on Dec 23 (20:00:31, 20:08:35, 20:10:41 UTC) record the reported local order, not independent timestamps.

Optional check with Git and Python 3.12, no data needed. From the public [base](https://github.com/ERuban/whales2human/commit/4e0602d0418479244850ef717727abf0c0d703a7) and the three public snapshots, reconstruct the original trees and compare each commit hash with its cherry-pick trailer. The original commits used the same author and committer metadata. This works in a temporary bare repository, does not check out files or publish refs, and needs no local research branch.

```bash
python3.12 -I -B - <<'PY'
from subprocess import check_output
from tempfile import TemporaryDirectory

base = '4e0602d0418479244850ef717727abf0c0d703a7'
picks = ['430487df32dbbabc6522a433c8763b031fc9c6e3',
         'f645d87bc07d8e3e098918d34dd1056907e6ecab',
         '32b9e071d9f2823f7e26259c9c3ebc08cc8c3f12']
with TemporaryDirectory() as tmp:
    def git(*args, data=None):
        return check_output(['git', *args], cwd=tmp, input=data, text=True)
    git('init', '-q', '--bare')
    git('fetch', '-q', '--no-tags', '--depth=1', '--filter=blob:none',
        'https://github.com/ERuban/whales2human.git', base, *picks)
    parent = base
    for pick in picks:
        git('read-tree', base)
        git('read-tree', '-i', '--prefix=experiments/drive-catalog/', pick + ':experiments/drive-catalog')
        tree = git('write-tree', '--missing-ok').strip()
        _, _, author, _, rest = git('cat-file', 'commit', pick).split('\n', 4)
        body, trailer = rest.rsplit('\n(cherry picked from commit ', 1)
        committer = 'committer ' + author.removeprefix('author ')
        candidate = f'tree {tree}\nparent {parent}\n{author}\n{committer}\n{body}'
        parent = git('hash-object', '-t', 'commit', '--stdin', data=candidate).strip()
        assert trailer == parent + ')\n'
        print(parent)
PY
```

Expect `8d5179443…` (plan), `1c77e8b58…` (inputs and code), `82c319b50…` (nominations). This checks the contents and parent chain, **not** when anyone first saw the data or ran the calculations.
