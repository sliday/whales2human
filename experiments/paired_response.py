"""T-2014. Run with the flat input directory or --test."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.append(str(Path(__file__).resolve().parent))
from paired_swing import PAIRS, STOP, Mark, checked, markers, match


def previous(rows, b):
    if sum(m.start == b.start for m in rows) != 1:
        return 'simultaneous'
    t = max((m.start for m in rows if m.start < b.start), default=None)
    last = [m for m in rows if m.start == t]
    if not last:
        return 'first'
    if len(last) > 1:
        return 'tie'
    m = last[0]
    if len(m.gaps) < 2 or min(m.gaps) <= 0:
        return 'invalid'
    if m.rec != b.rec:
        return 'REC'
    if not b.start-10 <= m.end <= b.start:
        return 'overlap' if m.end > b.start else 'remote'
    if m.role == '?':
        return 'unknown'
    return ('S' if m.role == 'A' else 'C', b.start-m.end)


def sensors(root, name):
    data = loadmat(checked(root, f'S06/sw{name}prh10.mat'), squeeze_me=True,
                   variable_names=['fs', 'p', 'pitch'])
    assert data['fs'] == 10
    x = np.column_stack((data['p'], data['pitch'])).astype(float)
    x[:, 1] = np.degrees(x[:, 1])
    stop = STOP.get(name[3:])
    return x if stop is None else x[:10*(stop-30)]


def history(x, i):
    if 100 <= i <= len(x) and np.isfinite(x[i-100:i]).all():
        now = x[i-10:i].mean(axis=0)
        return (*now, *((now-x[i-50:i-40].mean(axis=0))/4))


@dataclass
class Case:
    tag: str
    line: int
    kind: str
    time: float
    i: int
    features: tuple
    pre: float

    def forecast(self):
        q, w = self.features[5], self.features[7]
        return np.array([q, q+5*w, .75*q if self.kind == 'S' else q])


def decision(rows, tag, a, b, x, y, shift):
    label = previous(rows, b)
    if isinstance(label, str):
        return label
    kind, gap = label
    t = b.end+1
    i = floor(10*t)+shift
    u = history(x, floor(10*(a.end+.5))+shift)
    v = history(y, i)
    j = floor(10*b.start)+shift
    if u is None or v is None or j < 60 or j > len(y):
        return kind+' history'
    pre = abs(y[j-60:j-50, 1].mean())-abs(y[j-10:j, 1].mean())
    if not np.isfinite(pre):
        return kind+' placebo'
    return Case(tag, b.line, kind, t, i, (*u, *v, gap, t), pre)


def nearest(s, controls):
    scales = (10, 15, 1, 5)*2+(5, 600)

    def cost(c):
        return sum(abs(a-b)/k for a, b, k in zip(s.features, c.features, scales)), c.line

    return min((c for c in controls if c.tag == s.tag and
                10 <= abs(c.time-s.time) <= 600), key=cost, default=None)


def outcome(c, y):
    p = y[c.i:c.i+50, 1]
    if len(p) == 50 and np.isfinite(p).all():
        f = p[40:].mean()
        pred = c.forecast()
        return np.array([abs(pred[0])-abs(f), c.pre, *abs(pred-f), pred[0], f])


def score(links, rows, data, shift):
    audit = Counter()
    cases = []
    for left, right, a, b in links:
        args = right, a, b, data[left], data[right], shift
        marks = rows[right]
        c = decision(marks, *args)
        assert c == decision([m for m in marks if m.start <= b.start], *args)
        audit[c if isinstance(c, str) else c.kind] += 1
        if isinstance(c, Case):
            cases.append(c)
    controls = [c for c in cases if c.kind == 'C']
    pairs = [(s, nearest(s, controls)) for s in cases if s.kind == 'S']
    days = defaultdict(list)
    used = Counter()
    windows = Counter()
    results = {}
    for s, c in pairs:
        if c is None:
            audit['unmatched'] += 1
            continue
        a, b = [outcome(k, data[k.tag]) for k in (s, c)]
        audit['S missing'] += int(a is None)
        audit['C missing'] += int(b is None)
        if a is None or b is None:
            continue
        used[c.line] += 1
        windows.update((k.tag, k.i) for k in (s, c))
        diff = np.subtract(s.features, c.features)
        days[s.tag[:3]].append(np.r_[a[:5], b[:5], diff])
        results[s.line] = (c.line, a[0]-b[0])
        if not shift:
            # Descriptive only. Count uninterrupted deep runs on each B tag.
            depth = data[s.tag][:s.i, 0]
            outside = np.flatnonzero(~(np.isfinite(depth) & (depth >= 20)))
            start = int(outside[-1]+1) if len(outside) else 0
            print('B run', s.tag, s.line, start if start < s.i else 'shallow or missing')
            print('lines', s.tag, s.line, c.line, 'S,C q/f', *a[5:], *b[5:],
                  'contrast', a[0]-b[0], 'balance', diff)
    print('shift samples', shift, dict(audit), 'controls', len(used), 'matches',
          used.total(), 'distinct windows', len(windows))
    if not days:
        print('inconclusive')
        return results
    means = {d: np.mean(v, axis=0) for d, v in days.items()}
    for d, m in means.items():
        print(d, len(days[d]), 'S,C reduction/pre/persist/trend/cue', m[:10],
              'contrast/pre', m[:2]-m[5:7])
    avg = np.mean(list(means.values()), axis=0)
    print('equal dates', avg[:10], 'contrast/pre', avg[:2]-avg[5:7], 'balance', avg[10:])
    z = np.array([m[0]-m[5] for m in means.values()])
    tail = sum(np.mean(z*h) >= z.mean() for h in product((-1, 1), repeat=len(z)))
    print('tail', tail, 2**len(z))
    if len(z) > 1:
        print('omit', dict(zip(means, [float(np.delete(z, i).mean()) for i in range(len(z))])))
    pooled = defaultdict(list)
    for d, v in days.items():
        pooled['090' if d == '091' else d].extend(v)
    print('pooled', np.mean([np.mean([r[0]-r[5] for r in v]) for v in pooled.values()]))
    if len(z) < 3 or used.total() < 10:
        print('inconclusive')
    return results


def control_sensitivity(results, rows):
    """Post hoc check on reuse of the same C, keeping all matches fixed."""
    day = {m.line: tag[:3] for tag, marks in rows.items() for m in marks}
    groups = defaultdict(lambda: defaultdict(list))
    for control, contrast in results.values():
        groups[day[control]][control].append(contrast)
    print('equal controls within dates',
          np.mean([np.mean([np.mean(v) for v in group.values()]) for group in groups.values()]))
    for omit in sorted(c for group in groups.values() for c in group):
        remaining = [[x for c, v in group.items() if c != omit for x in v]
                     for group in groups.values()]
        if all(remaining):
            print('omit control', omit, 'contrast', np.mean([np.mean(v) for v in remaining]))


def run(root):
    rows = markers(root)
    links, data = [], {}
    for (x, y, offset), expected in zip(PAIRS, [24, 8, 78, 48, 0]):
        l, r = x[3:], y[3:]
        print(l, r, 'rows', len(rows[l]), len(rows[r]))
        for delta in (-1, -.1, 0, .1, 1):
            pairs = match(rows[l], rows[r], offset+delta, (l, delta))
            if delta == 0:
                assert len(pairs) == expected
                for a, b in pairs:
                    links.append((l, r, a, b) if a.role == 'A' else (r, l, b, a))
        if expected:
            for name in (x, y):
                data[name[3:]] = sensors(root, name)
                print(name, len(data[name[3:]]))
    np.set_printoptions(precision=5, linewidth=160)
    for shift in (0, -20, -10, 10, 20):
        current = score(links, rows, data, shift)
        if not shift:
            base = current
            control_sensitivity(current, rows)
        else:
            common = base.keys() & current.keys()
            print('changed S', sorted(base.keys() ^ current.keys()),
                  'new C for', sorted(i for i in common if current[i][0] != base[i][0]),
                  'reversed', sorted(i for i in common if current[i][1]*base[i][1] < 0))


def test():
    from dataclasses import replace
    b = Mark(3, 20, 1, (.5, .5), 'B', 'r')
    a = replace(b, line=2, start=9, role='A')
    assert previous([a, b], b) == ('S', 10)
    assert previous([a, a, b], b) == 'tie'
    assert previous([a, b, b], b) == 'simultaneous'
    assert previous([a, replace(a, start=19.1), b], b) == 'overlap'
    x = np.ones((270, 2))
    s = decision([a, b], 'B', b, b, x, x, 0)
    assert s.i == 220 and outcome(s, x)[4] == .25
    c = replace(s, time=32, kind='C')
    assert nearest(s, [c, replace(c, line=1)]).line == 1
    assert nearest(s, [replace(c, time=31.99)]) is None
    x[220, 1] = np.nan
    assert outcome(s, x) is None and history(x, 220) is not None
    assert outcome(replace(s, i=221), x) is None
    print('ok')


if __name__ == '__main__':
    if sys.argv[1] == '--test':
        test()
    else:
        run(Path(sys.argv[1]))
