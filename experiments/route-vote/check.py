"""Direct counts and WLS from T-2368's 635 calls and the original event sequence."""
import csv
from collections import Counter, defaultdict
from itertools import pairwise
from math import degrees, log
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat
from scipy.linalg import lstsq
from social import audit, pose


def delta(a, b):
    return (degrees(b - a) + 180) % 360 - 180


def proportions(row):
    x = np.array([float(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))])
    if not (np.all(x > 0) and abs(x.sum() - float(row['Duration'])) <= 0.005):
        return None
    return x / x.sum()


def exchanges(folder):
    selected, _ = audit(folder)
    calls = {int(r.row): r for r in selected.itertuples() if np.isfinite(r.future)}
    streams = defaultdict(list)
    with (folder / 'retagged.csv').open(newline='', encoding='utf-8') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            streams[row['Tag'], row['REC']].append((float(row['TsTo']), i, row))
    with (folder / 'retag_context.csv').open(newline='') as f:
        ctx = {int(row['row']): row for row in csv.DictReader(f)}
    stages, last = Counter(), None
    stages['followup'] = len(calls)
    for (tag, rec), marks in sorted(streams.items()):
        for (t, i, a), (u, j, b) in pairwise(sorted(marks)):
            if i not in calls:
                continue
            r, c = calls[i], ctx[j]
            pause = u - t - r.Duration
            if (float(b['Focal']) != 0 or int(b['nClicks']) < 3 or not 0 <= pause <= 5
                    or (c['motion'], c['view_risk'], c['dual_credit']) != ('ok', '0', '0')):
                continue
            stages['pair'] += 1
            g, h = proportions(a), proportions(b)
            if h is None or u + float(b['Duration']) >= t + 20:
                continue
            stages['valid_reply'] += 1
            if last != tag:
                path, = folder.glob(f'sw??_{tag[2:]}prh*.mat')
                data = loadmat(path, squeeze_me=True, variable_names=['fs', 'head', 'p', 'pitch'])
                last = tag
            before = pose(data, u, -1, 0)
            if not np.isfinite(before):
                continue
            stages['pose'] += 1
            d = r.heading_change_deg
            if not 3 <= abs(d) <= 90:
                continue
            stages['turn'] += 1
            match = len(g) == len(h) and sum(abs(g - h)) <= .20
            kept = d * delta(before, r.future) > 0
            x = [abs(d), np.sign(d) * delta(r.now, before), r.depth_m, r.vertical_ms,
                 log(len(g)+1), log(len(h)+1), pause, int(match)]
            yield tag, x, int(kept)
    print(stages)


def fit(obs, detail=False):
    tags, x, y = zip(*obs)
    tags, y = np.array(tags), np.array(y)
    names, it, sizes = np.unique(tags, return_inverse=True, return_counts=True)
    by_day = Counter(t[:-1] for t in names)
    w = np.array([1 / by_day[t[:-1]] for t in tags]) / sizes[it]
    z = np.column_stack([np.eye(len(names))[it], x])
    wls = lstsq(z * np.sqrt(w[:, None]), y * np.sqrt(w))
    rank = wls[2]
    if detail:
        print('rows, tags, dates, WLS rank, columns:', len(tags), len(names), len(by_day), rank, z.shape[1])
        contrasts = []
        for t in names:
            means = []
            for group in (1, 0):
                p = y[(tags == t) & (z[:, -1] == group)]
                means.append(p.mean())
                print(t, group, p.sum(), '/', len(p))
            contrasts.append((means[0] - means[1]) / by_day[t[:-1]])
        print('raw adjusted-by-tag difference', sum(contrasts)/len(by_day))
        for m in (1, 0):
            p = y[z[:, -1] == m]
            print('pooled', m, p.sum(), '/', len(p))
    return wls[0][-1] if rank == z.shape[1] else None


if __name__ == '__main__':
    obs = list(exchanges(Path(sys.argv[1])))
    sides = defaultdict(set)
    print('pre-filter', Counter((t, x[-1]) for t, x, y in obs))
    for tag, x, y in obs:
        sides[tag].add(x[-1])
    rows = [r for r in obs if len(sides[r[0]]) == 2]
    if rows:
        print('coefficient:', fit(rows, True))
        for day in sorted({t[:-1] for t, x, y in rows}):
            reduced = [r for r in rows if r[0][:-1] != day]
            if reduced:
                print('without', day, fit(reduced))
