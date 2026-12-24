"""Audit released cue coordinates at the five T-1904 doubles."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat


TOL = 0.001
FIELDS = ('CLreg', 'CLbuzz', 'echo_all', 'prey', 'bottom', 'surface')


def load(root):
    experiment_dir = Path(__file__).resolve().parents[1]
    pins = dict(reversed(line.split()) for file in ('echo-clock.sha256', 'echo-audit.sha256')
                for line in (experiment_dir / file).read_text().splitlines())
    for suffix, key in (('data', 'whale'), ('echo', 'echo'), ('dive', 'diving')):
        name = f'sw17_196a_{suffix}.mat'
        with (root / name).open('rb') as source:
            if file_digest(source, 'sha256').hexdigest() != pins[name]:
                raise ValueError(name)
            source.seek(0)
            data = loadmat(source, variable_names=[key])[key].ravel()
        if len(data) != 27:
            raise ValueError(f'Unexpected record count: {name}')
        yield data


def coordinates(w, e):
    for field in FIELDS:
        raw = (w if field in FIELDS[:3] else e)[field]
        rows, empty = [], 0
        if not raw.size or (raw.dtype.kind == 'f' and np.isnan(raw).all()):
            yield field, rows, 1
            continue
        if field == 'CLreg':
            if raw.dtype.kind != 'f':
                raise ValueError(field)
            rows = [(1, i, t, None) for i, t in enumerate(raw.ravel(), 1)]
        else:
            if raw.dtype.kind != 'O':
                raise ValueError(field)
            for cell, block in enumerate(raw.ravel(), 1):
                if not block.size or np.isnan(block).all():
                    empty += 1
                    continue
                if field == 'CLbuzz':
                    if block.ndim != 2 or min(block.shape) != 1:
                        raise ValueError(field)
                    rows.extend((cell, i, t, None) for i, t in enumerate(block.ravel(), 1))
                else:
                    if block.ndim != 2 or block.shape[1] != 3:
                        raise ValueError(field)
                    rows.extend((cell, i, t, lag) for i, (t, lag, _) in enumerate(block, 1))
        yield field, rows, empty


def counts_at(grid, times, tol):
    return (np.searchsorted(grid, times + tol, side='right')
            - np.searchsorted(grid, times - tol, side='left'))


def audit_fields(w, e, grids, start, end):
    inventory, off, off_exact, arrival, field_times = {}, {}, {}, {}, {}
    for field, rows, empty in coordinates(w, e):
        valid = [(c, r, t, lag) for c, r, t, lag in rows
                 if np.isfinite(t) and (lag is None or (np.isfinite(lag) and lag > 0))]
        covered = [(c, r, t, lag) for c, r, t, lag in valid if start <= t < end]
        times = np.unique([t for _, _, t, _ in covered])
        field_times[field] = times
        nearby = [counts_at(g, times, TOL) for g in grids]
        exact = [counts_at(g, times, 0) for g in grids]
        off[field] = times[(nearby[0] == 0) & (nearby[1] == 0)]
        off_exact[field] = times[(exact[0] == 0) & (exact[1] == 0)]
        arrival[field] = np.unique([t + lag for _, _, t, lag in covered if lag is not None])
        inventory[field] = [len(rows), empty, len(rows) - len(valid), len(valid) - len(covered),
                            len(times), len(off[field]), len(off_exact[field])]
        for hit, strict in zip(nearby, exact):
            inventory[field].extend([int((strict > 0).sum()), int(((strict == 0) & (hit > 0)).sum()),
                                     int((hit == 0).sum()), int((hit == 1).sum()), int((hit > 1).sum())])
    return inventory, field_times, off, off_exact, arrival


def windows(grid, d, duration):
    if len(grid) < 8:
        return [], []
    gap = np.lib.stride_tricks.sliding_window_view(np.diff(grid), 7)
    side = gap[:, [0, 1, 2, 4, 5, 6]]
    h = np.median(side, axis=1)
    steady = (h >= 0.4) & (h <= 1) & np.all(np.abs(side - h[:, None]) <= 0.1*h[:, None], axis=1)
    pitch, depth = d['pitch_data'].ravel(), d['depth_data'].ravel()
    ticks = np.arange((len(depth)-1)*2//5+1)*2.5
    native = np.arange(len(depth))
    pitch = [np.interp(ticks + s, native, pitch, left=np.nan, right=np.nan) for s in (0, -1, 1)]
    depth = np.interp(ticks, native, depth)
    double, normal = [], []
    for j in np.flatnonzero(steady):
        ratio = gap[j, 3] / h[j]
        if 1.9 <= ratio <= 2.1:
            target = double
        elif 0.95 <= ratio <= 1.05:
            target = normal
        else:
            continue
        a, b = grid[j+3:j+5]
        m = (a + b)/2
        k = int(np.floor(10*m))
        if min(grid[j], (k-42)/10) < 30 or max(grid[j+7], (k+11)/10) >= duration-30:
            continue
        if not np.isfinite(depth[k]) or not all(np.isfinite(x[k-42:k+12]).all() for x in pitch):
            continue
        target.append((j+4, a, b, m, h[j], depth[k]))
    return double, normal


def selection(cases, controls):
    used = set()
    for case in cases:
        fits = [c for c in controls if c[0] not in used and 10 <= abs(c[3]-case[3]) <= 180
                and abs(c[4]-case[4]) <= 0.05 and abs(c[5]-case[5]) <= 25]
        control = min(fits, key=lambda c: (abs(c[3]-case[3]), c[3]), default=None)
        if control is not None:
            used.add(control[0])
        yield case, control


def hits(gap, start, cue, exact, arrival, double):
    _, a, b, m, h, _ = gap
    low, high = (a + 0.9*h, a + 1.1*h) if double else (m - 0.1*h, m + 0.1*h)
    def hit(by_field):
        return len({float(x) for values in by_field.values() for x in values[
            (values >= start + low) & (values <= start + high)
            & (values > start + a) & (values < start + b)]})
    return [hit(cue), hit(exact), hit(arrival)]


def run(root):
    whales, echoes, dives = load(root)
    result = {'excluded': [], 'inventory': {}, 'cases': []}
    for n, (w, e, d) in enumerate(zip(whales, echoes, dives), 1):
        p = d['depth_data']
        if (w['dive_no'].item(), e['dive_no'].item(), d['name'].item(), d['depth_fs'].item(), p.size) != (
                n, n, 'sw17_196a', 25, d['pitch_data'].size):
            raise ValueError(f'Unexpected dive {n}')
        start, end = d['dive_start'].item(), d['dive_end'].item()
        if abs(p.size - (round(25*(end-start))+1)) > 1:
            result['excluded'].append(n)
            continue
        g0, g1 = (x['CLclean'].ravel() for x in (w, e))
        f0, f1 = (x[np.isfinite(x)] for x in (g0, g1))
        grids = [np.unique(x) for x in (f0, f1)]
        cases, controls = windows(np.unique(f0-start), d, end-start)
        inv, times, off, exact, arrivals = audit_fields(w, e, grids, start, end)
        result['inventory'][n] = [len(f0), len(f1), bool(np.array_equal(f0, f1)),
                                  len(np.setdiff1d(*grids)), len(np.setdiff1d(*grids[::-1])),
                                  len(cases), len(controls), inv]
        for case, ctrl in selection(cases, controls):
            row = [n, int(case[0]), hits(case, start, off, exact, arrivals, True), None, None, None]
            if ctrl is not None:
                row[3:5] = [int(ctrl[0]), hits(ctrl, start, off, exact, arrivals, False)]
                # ctrl[0] is the 1-based left ordinal, and therefore the right zero-based index.
                t = grids[0][ctrl[0]]
                masks = []
                for tol in (0, TOL):
                    field_hits = [int(counts_at(a, t, tol)) for a in times.values()]
                    echo_hits = int(counts_at(grids[1], t, tol))
                    arrival_hits = len({float(v) for a in arrivals.values()
                                        for v in a[(a >= t-tol) & (a <= t+tol)]})
                    remaining_fields = [a[(a < t-TOL) | (a > t+TOL)] for a in times.values()]
                    masked_hits = any(counts_at(a, t, tol) for a in remaining_fields)
                    masks.append([bool(echo_hits or any(field_hits)), bool(any(field_hits)), masked_hits,
                                  echo_hits, field_hits, arrival_hits])
                row[5] = masks
            result['cases'].append(row)
    if len(result['cases']) != 5 or {r[0] for r in result['cases']} != {15, 16, 20}:
        raise ValueError('Parent case support differs')
    controls = {(r[0], r[3]) for r in result['cases'] if r[3] is not None}
    if len(controls) != 4:
        raise ValueError('Parent control support differs')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('--json', action='store_true', help='Print derived counts and case ordinals')
    args = parser.parse_args()
    result = run(args.inputs)
    if args.json:
        print(json.dumps(result))
        return
    inv, cases = result['inventory'], result['cases']
    print('accepted dives, excluded dives, finite cleaned marks, nonidentical grids:',
          len(inv), result['excluded'], sum(v[0] for v in inv.values()), sum(not v[2] for v in inv.values()))
    print('field: raw rows, empty blocks, invalid, outside, distinct cues, off-grid 1 ms, off-grid exact')
    for field in FIELDS:
        print(field, *[sum(v[-1][field][i] for v in inv.values()) for i in range(7)])
    print('dive, double left ordinal, hit counts, control left ordinal, hit counts, masks:')
    for case in cases:
        print(case)


if __name__ == '__main__':
    main()
