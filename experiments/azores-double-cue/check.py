"""Independent scalar recount of the Azores audit, including the copied marks."""
from bisect import bisect_left, bisect_right
from hashlib import sha256
import json
from math import floor, isfinite
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
from scipy.io import loadmat


FIELDS = ('CLreg', 'CLbuzz', 'echo_all', 'prey', 'bottom', 'surface')


def read(root, suffix, name, digest):
    file = root / f'sw17_196a_{suffix}.mat'
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(file.name)
    return loadmat(file, struct_as_record=False)[name][0]


def candidates(t, d, start, end):
    normal, double = [], []
    samples, pitch = d.depth_data.ravel(), d.pitch_data.ravel()
    def value(series, ix):
        j = floor(ix)
        if ix < 0 or ix > len(series)-1:
            return float('nan')
        if ix == j:
            return series[j]
        return series[j] + (ix-j)*(series[j+1]-series[j])
    for j in range(3, len(t)-4):
        sides = [t[k+1]-t[k] for k in range(j-3, j+4) if k != j]
        h = median(sides)
        if h < 0.4 or h > 1 or any(abs(v-h) > 0.1*h for v in sides):
            continue
        a, b = t[j:j+2]
        ratio, m = (b-a)/h, (b+a)/2
        k = floor(m*10)
        if min(t[j-3], (k-42)/10) < 30 or max(t[j+4], (k+11)/10) >= end-start-30:
            continue
        if not (0.95 <= ratio <= 1.05 or 1.9 <= ratio <= 2.1):
            continue
        depth = value(samples, k*2.5)
        if not isfinite(depth) or any(not isfinite(value(pitch, i*2.5+shift))
            for i in range(k-42, k+12) for shift in (-1, 0, 1)):
            continue
        (double if ratio >= 1.9 else normal).append((j+1, start+a, start+b, m, h, depth))
    matches = []
    for case in double:
        options = [c for c in normal if 10 <= abs(c[3]-case[3]) <= 180
                   and abs(c[4]-case[4]) <= .05 and abs(c[5]-case[5]) <= 25]
        selected = min(options, default=None, key=lambda c: (abs(c[3]-case[3]), c[3]))
        if selected:
            normal.remove(selected)
        matches.append((case, selected))
    return matches, len(normal) + sum(c is not None for _, c in matches)


def within(grid, t, span):
    return bisect_right(grid, t+span) - bisect_left(grid, t-span)


def independent(root):
    w = read(root, 'data', 'whale', '8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004')
    e = read(root, 'echo', 'echo', 'e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf')
    d = read(root, 'dive', 'diving', '64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6')
    assert len(w) == len(e) == len(d) == 27
    output = {'excluded': [], 'inventory': {}, 'cases': []}
    orphan_dives = []
    for i, (whale, echo, dive) in enumerate(zip(w, e, d), 1):
        size = dive.depth_data.size
        assert (whale.dive_no.item(), echo.dive_no.item(), dive.name.item(),
                dive.depth_fs.item(), dive.pitch_data.size) == (i, i, 'sw17_196a', 25, size)
        start, end = dive.dive_start.item(), dive.dive_end.item()
        if abs(size - (round(25*(end-start))+1)) > 1:
            output['excluded'].append(i)
            continue
        copies = [[float(x) for x in k.CLclean.flat if isfinite(x)] for k in (whale, echo)]
        grids = [sorted(set(x)) for x in copies]
        cases, normals = candidates([t-start for t in grids[0]], dive, start, end)
        inventory, labels = {}, []
        off, exact_off, arrivals = set(), set(), set()
        for index, field in enumerate(FIELDS):
            raw = getattr(whale if index < 3 else echo, field)
            absent = not raw.size or (raw.dtype.kind != 'O' and np.isnan(raw).all())
            empty = int(absent)
            pairs = []
            if not absent:
                blocks = [raw] if index == 0 else raw.flat
                for block in blocks:
                    if not block.size or np.isnan(block).all():
                        empty += 1
                    elif index < 2:
                        pairs.extend((float(t), None) for t in block.flat)
                    else:
                        assert block.shape[1] == 3
                        pairs.extend((float(r[0]), float(r[1])) for r in block)
            valid = [(t, lag) for t, lag in pairs if isfinite(t)
                     and (lag is None or (isfinite(lag) and lag > 0))]
            inside = [(t, lag) for t, lag in valid if start <= t < end]
            times = sorted({t for t, _ in inside})
            labels.append(times)
            stats = [[(within(g, t, 0), within(g, t, .001)) for t in times] for g in grids]
            o = {t for t, a, b in zip(times, *stats) if a[1] == b[1] == 0}
            oe = {t for t, a, b in zip(times, *stats) if a[0] == b[0] == 0}
            off.update(o)
            exact_off.update(oe)
            arrivals.update(t + lag for t, lag in inside if lag is not None)
            if o:
                orphan_dives.append((i, field, len(o)))
            counts = [len(pairs), empty, len(pairs)-len(valid), len(valid)-len(inside),
                      len(times), len(o), len(oe)]
            for stats_view in stats:
                counts.extend((sum(a > 0 for a, b in stats_view), sum(a == 0 < b for a, b in stats_view),
                               sum(b == 0 for a, b in stats_view), sum(b == 1 for a, b in stats_view),
                               sum(b > 1 for a, b in stats_view)))
            inventory[field] = counts
        output['inventory'][str(i)] = [len(copies[0]), len(copies[1]), copies[0] == copies[1],
            len(set(grids[0])-set(grids[1])), len(set(grids[1])-set(grids[0])), len(cases), normals, inventory]
        def query(gap, double):
            _, a, b, m, h, _ = gap
            low, high = ((a-start)+.9*h+start, (a-start)+1.1*h+start) if double else (
                m-.1*h+start, m+.1*h+start)
            return [sum(a < t < b and low <= t <= high for t in items)
                    for items in (off, exact_off, arrivals)]
        for case, control in cases:
            row = [i, case[0], query(case, True), None, None, None]
            if control:
                t = grids[0][control[0]]
                row[3:5] = [control[0], query(control, False)]
                row[5] = []
                for tol in (0, .001):
                    field_hits = [within(s, t, tol) for s in labels]
                    other_grid = within(grids[1], t, tol)
                    row[5].append([bool(other_grid or sum(field_hits)), bool(sum(field_hits)), False,
                                  other_grid, field_hits, within(sorted(arrivals), t, tol)])
            output['cases'].append(row)
    return output, orphan_dives


if __name__ == '__main__':
    root = Path(sys.argv[1])
    independent_result, orphans = independent(root)
    primary = Path(__file__).with_name('audit.py')
    scored = json.loads(subprocess.check_output([sys.executable, '-I', '-X', 'utf8', str(primary), str(root), '--json']))
    for key in independent_result:
        if independent_result[key] != scored[key]:
            raise AssertionError(f'Disagreement: {key}')
    print('Independent recount agrees on all dive inventories and all five cases, controls and masks.')
    print('Off-grid cue scope (dive, field, count):', orphans)
