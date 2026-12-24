"""T-2612. Use clall.txt and Supplementary_data.Rdata. Output only derived results."""
import csv
import hashlib
import sys
import numpy as np
import rdata

MIDNIGHT = 1567036800
ORIGIN = 30765.4
TAGS = ('sw19_241a', 'sw19_241b')


def read(clicks, minutes):
    for path, digest in zip([clicks, minutes], [
        '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
        'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8']):
        with open(path, 'rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError('Input version differs')
    marks = {name: set() for name in TAGS}
    with open(clicks, 'rb') as f:
        for line in f:
            if b'sw19_241' in line:
                _, t, name, z = line.decode().replace('"', '').split()
                if name in marks and z != 'NA' and np.isfinite([float(z), float(t)]).all():
                    marks[name].add(float(t))
    x, y = [np.array(sorted(v)) for v in marks.values()]
    obj = rdata.read_rda(minutes)
    table = obj['mtab']
    assert table.datetime.dtype.kind == 'f'
    table['base'] = np.asarray(obj['fitBool_baseline'], bool).ravel()
    table['row'] = np.arange(1, len(table)+1)
    series = []
    for name in TAGS:
        frame = table[table.ind == name].sort_values('datetime')
        t = frame.datetime.to_numpy()-MIDNIGHT
        z, strokes = frame.depth_first.to_numpy(), frame.fluken.to_numpy()
        assert np.all(np.diff(t) == 60) and np.isfinite([z, strokes]).all()
        series.append((t, z, strokes, frame.base.to_numpy(), frame.row.to_numpy(),
                       (frame.state == 'Surface').to_numpy()))
    return x, y+4230, series


def templates(x, y):
    """Match the first three gaps then check the next one separately."""
    a, b = np.diff(x), np.diff(y)
    i = np.where(np.minimum.reduce([a[k:k+len(a)-3] for k in range(4)]) > .2)[0]
    lo, hi = [y[:-4].searchsorted(x[i]+d) for d in (-3, 3)]
    p = np.repeat(i, hi-lo)
    q = np.arange(len(p))+np.repeat(hi-np.cumsum(hi-lo), hi-lo)
    keep = np.ones(len(p), bool)
    for k in range(3):
        keep &= abs(a[p+k]-b[q+k]) < .002
    eligible = keep.sum()
    keep &= abs(a[p+3]-b[q+3]) < .002
    return eligible, list(zip(p[keep], q[keep]))


def groups(x, y, matches, cutoff=np.inf):
    pairs = sorted({(i+k, j+k) for i, j in matches if max(x[i+4], y[j+4]) <= cutoff
                    for k in range(5)})
    runs = []
    for i, j in pairs:
        for run in reversed(runs):
            p, q = run[-1]
            if x[i]-x[p] <= 60 and abs((y[j]-x[i])-(y[q]-x[p])) < .02:
                run.append((i, j))
                break
        else:
            runs.append([(i, j)])
    return [run for run in runs if len(run) >= 12]


def source(x, y, start):
    def discrepancy(t, k):
        if k == 0:
            return np.nan
        return abs(np.log((t[k]-t[k-1])/np.median(np.diff(t[k:k+4]))))
    a, b = discrepancy(x, start[0]), discrepancy(y, start[1])
    if a < .1 and b > .2:
        return 0
    if b < .1 and a > .2:
        return 1


def context(series, sender, k):
    ta, za, _, ma, _, _ = series[sender]
    tb, zb, f, mb, rows, _ = series[1-sender]
    if k < 3 or k >= len(tb):
        return None
    i = ta.searchsorted(tb[k], side='right')-1
    if i < 3 or tb[k]-ta[i] >= 60:
        return None
    return dict(k=k, issue=tb[k], row=rows[k], z=zb[k], a=za[i], v=zb[k]-zb[k-1],
                center=np.median(f[k-3:k]), base=int(ma[i-3:i+1].all() and mb[k-3:k+1].all()))


def select(series, x, y, pairs, runs, offset=0, swap=False):
    origin = ORIGIN+offset
    mid = (x[runs[0][0][0]]+x[runs[-1][0][0]])/2
    selected, audit = [], {}
    for n, run in enumerate(runs, 1):
        m = source(x, y, run[0])
        if m is None:
            audit[n] = 'unclear'
            continue
        sender = m ^ swap
        tb = series[1-sender][0]
        u, v = run[0]
        i, j = run[11]
        k = tb.searchsorted(origin+max(x[i], y[j])+10)
        before = tb.searchsorted(origin+min(x[u], y[v]))-2
        state = context(series, sender, k)
        if state is None or before < 3:
            audit[n] = 'grid'
            continue
        end = tb[k]-origin
        filtered = groups(x, y, pairs, end)
        assert any(z[:12] == run[:12] for z in filtered)
        assert source(x[x <= end], y[y <= end], run[0]) == m
        # The stroke forecast never uses the target count.
        prefix = tuple(a[:k+1] if r != 2 else a[:k] for r, a in enumerate(series[1-sender]))
        truncated = series.copy()
        truncated[1-sender] = prefix
        assert context(truncated, sender, k) == state
        order = (1-2*sender)*(y[v]-x[u])
        drift = 1+50e-6*abs(x[u]-mid)
        state.update(run=n, sender=sender, before=before, first=int(order > 0),
                     stable=int(order > drift))
        selected.append(state)
    used, out = set(), []
    for r in sorted(selected, key=lambda a: (a['issue'], a['run'])):
        key = int(r['issue']//60)
        if key in used:
            audit[r['run']] = 'duplicate'
            continue
        used.add(key)
        audit[r['run']] = 'kept'
        out.append(r)
    return out, audit

def control(series, r, times):
    choices = []
    for k in range(3, len(series[1-r['sender']][0])):
        c = context(series, r['sender'], k)
        if not c or r['base'] != c['base'] or np.sign(r['v']) != np.sign(c['v']):
            continue
        dt = abs(c['issue']-r['issue'])
        if dt > 3600 or min(abs(c['issue']-times)) <= 120:
            continue
        cost = sum(abs(r[key]-c[key])/scale for key, scale in
                   [('z', 100), ('v', 20), ('a', 200), ('center', 2)])
        choices.append((cost, dt, k))
    return min(choices)[2] if choices else None


def errors(f, k, last=False):
    pred = f[k-1] if last else np.median(f[k-3:k])
    delta = f[k]-pred
    return abs(delta), abs(delta-1), abs(delta)-abs(delta-1), delta


def score(series, selected):
    times = np.array([r['issue'] for r in selected])
    blocks = 1+np.cumsum(np.r_[False, np.diff(times) > 600])
    rows = []
    for block, r in zip(blocks, selected):
        sender, k = r['sender'], r['k']
        _, _, f, _, ids, surface = series[1-sender]
        c = control(series, r, times)
        base, adjusted, gain, delta = errors(f, k)
        row = dict(run=r['run'], A='ab'[sender], B_row=ids[k], block=block,
                   baseline=r['base'], first=r['first'], stable=r['stable'],
                   error=base, plus_one=adjusted, gain=gain, change=delta,
                   last_gain=errors(f, k, True)[2], pre_gain=errors(f, r['before'])[2])
        if c is not None:
            row.update(control=ids[c], control_gain=errors(f, c)[2],
                       submerged=int(not (surface[k-3:k+1].any() or surface[c-3:c+1].any())))
        rows.append(row)
    return rows


def summary(label, rows):
    clean = [r for r in rows if 'control' in r]
    if not clean:
        print(label, 'no controls')
        return
    print(label, 'total, matched, distinct controls', len(rows), len(clean),
          len(set(r['control'] for r in clean)), 'wins/ties/losses',
          [sum(np.sign(r['gain']) == x for r in clean) for x in (1, 0, -1)])
    print('means', {k: round(float(np.mean([r[k] for r in clean])), 5)
                    for k in ['error', 'plus_one', 'gain', 'pre_gain', 'control_gain',
                              'last_gain', 'change']})


def write(name, rows):
    with open(name+'.csv', 'w', newline='', encoding='ascii') as f:
        writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    x, y, series = read(*sys.argv[1:])
    for shift in (-120, -60, 60, 120, 0):
        hits, pairs = templates(x, y+shift)
        runs = groups(x, y+shift, pairs)
        print('shift, three, four, runs, marks', shift, hits, len(pairs), len(runs),
              sum(map(len, runs)))
    selected, audit = select(series, x, y, pairs, runs)
    rows = score(series, selected)
    write('selection', [dict(run=k, gate=audit[k], pairs=len(v)) for k, v in enumerate(runs, 1)])
    write('cases', rows)
    summary('main', rows)
    for k in ('baseline', 'submerged', 'first', 'stable'):
        summary(k, [r for r in rows if r.get(k)])
    for c in 'ab':
        summary('from '+c, [r for r in rows if r['A'] == c])
    matched = [r for r in rows if 'control' in r]
    labels = set(r['block'] for r in matched)
    losses = [np.mean([r['gain'] for r in matched if r['block'] != b]) for b in labels]
    print('blocks, omission range', len(labels), min(losses), max(losses))
    for off, swap in [(-1, False), (1, False), (0, True)]:
        other, _ = select(series, x, y, pairs, runs, off, swap)
        alt = score(series, other)
        summary(str((off, swap)), alt)
        if not swap:
            assert alt == rows


if __name__ == '__main__':
    main()
