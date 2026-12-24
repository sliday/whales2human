"""Shared tempo when two voices must be two whales. Usage: python calc.py DATA_DIR
Follows plan.md; readings are numbered as in choices.md."""
import collections, csv, json, math, os, statistics, sys
import numpy as np

SEED, DRAWS = 1866, 1999
E = 1e-9
MIN_CODAS = 10


def load(path):
    rows, why = [], collections.Counter()
    for i, r in enumerate(csv.DictReader(open(path, encoding='utf-8-sig'))):
        why['source'] += 1
        try:
            t, n = float(r['TsTo']), int(float(r['nClicks']))
        except ValueError:
            why['not numeric'] += 1
            continue
        if n < 3:
            why['under 3 clicks'] += 1
            continue
        try:
            gaps = [float(r[f'ICI{k}']) for k in range(1, n)]
        except (KeyError, ValueError):
            why['absent gap'] += 1
            continue
        if min(gaps) < .015 - E:
            why['gap under 15 ms'] += 1
            continue
        if r['Whale'].strip() in ('', 'NA'):
            why['no label'] += 1
            continue
        ipi = [round(float(r[f'IPI{k}']) * 1e6) for k in range(1, 41) if r[f'IPI{k}'].strip() not in ('', 'NA')]
        ipi = [x for x in ipi if x > 0]
        bout = r['Bout'].strip()
        med = sorted(gaps)
        m = statistics.median(med)
        rows.append(dict(i=i, tag=r['Tag'], day=r['Tag'][:-1], ex=(r['Tag'], bout or r['REC']), t=t, n=n, gaps=gaps,
                         clicks=np.concatenate([[t], t + np.cumsum(gaps)]), whale=r['Whale'], focal=r['Focal'] in ('1', '1.0'),
                         kind=(n, tuple(g > 1.5 * m for g in gaps)), logm=math.log(sum(gaps) / len(gaps)),
                         ipi2=(statistics.median(ipi) * 2 if len(ipi) >= 3 else None),
                         rng=(max(ipi) - min(ipi) if len(ipi) >= 3 else None)))
    kept, seen = [], collections.defaultdict(list)
    for r in rows:
        if any(q['tag'] != r['tag'] and all(abs(a - b) <= .002 + E for a, b in zip(q['gaps'], r['gaps'])) for q in seen[r['day'], r['n']]):
            why['copy on another tag'] += 1
            continue
        seen[r['day'], r['n']].append(r)
        kept.append(r)
    why['kept'] = len(kept)
    kinds = collections.defaultdict(list)
    for r in kept:
        kinds[r['kind']].append(r['logm'])
    for r in kept:
        r['z'] = r['logm'] - sum(kinds[r['kind']]) / len(kinds[r['kind']])
    why['kinds'] = len(kinds)
    return kept, why


def alike(a, b):
    return a['n'] == b['n'] and all(abs(x - y) <= .005 + E for x, y in zip(a['gaps'], b['gaps']))


def together(a, b):
    ca, cb = a['clicks'], b['clicks']
    return (np.sum((ca >= cb[0] - E) & (ca <= cb[-1] + E)) >= 2 and np.sum((cb >= ca[0] - E) & (cb <= ca[-1] + E)) >= 2)


def quality(a):
    return a['rng'] is not None and a['rng'] <= 150000 + 1


def size_ok(a, b):
    if not (quality(a) and quality(b)):
        return False
    lo, hi = sorted((a['ipi2'], b['ipi2']))
    return hi - lo >= 2 * (300000 - 1) and lo >= .6 * hi - 2


def suspect_ok(a, b):
    return quality(a) and quality(b) and abs(a['ipi2'] - b['ipi2']) < 2 * (100000 - 1)


class Arm:
    """Pairs of one arm as flat arrays: step per coda is a weighted sum of |z_i - z_j|."""

    def __init__(self, rows, pairs, window, admit):
        terms = collections.defaultdict(lambda: ([], []))
        for (i, w), js in pairs.items():
            near, far = [], []
            for j, dt, ok in js:
                if not admit(i, j, ok):
                    continue
                if 0 < dt <= window + E:
                    near.append(j)
                elif abs(dt) > 15 + E:
                    far.append(j)
            if near and far:
                terms[i][0].append((near, far))
        self.codas = sorted(terms)
        self.near_pairs = sum(len(n) for i in self.codas for n, _ in terms[i][0])
        I, J, W, D = [], [], [], []
        perday = collections.Counter(rows[i]['day'] for i in self.codas)
        self.days_all = sorted(perday)
        self.perday = dict(perday)
        self.days = [d for d in self.days_all if perday[d] >= MIN_CODAS]
        pos = {d: k for k, d in enumerate(self.days_all)}
        for i in self.codas:
            tt = terms[i][0]
            for near, far in tt:
                a = 1 / len(tt) / perday[rows[i]['day']]
                for js, s in ((far, 1), (near, -1)):
                    I += [i] * len(js)
                    J += js
                    W += [s * a / len(js)] * len(js)
                    D += [pos[rows[i]['day']]] * len(js)
        self.I, self.J, self.W, self.D = np.array(I, int), np.array(J, int), np.array(W), np.array(D, int)
        self.use = np.array([perday[d] >= MIN_CODAS for d in self.days_all], bool)

    def daily(self, z):
        return np.bincount(self.D, self.W * np.abs(z[self.I] - z[self.J]), minlength=len(self.days_all))


def score(arm, z, rotations):
    if not arm.use.any():
        return dict(scored_codas=len(arm.codas), days=0, near_pairs=arm.near_pairs, codas_per_day=arm.perday)
    d = arm.daily(z)
    c = d[arm.use]
    obs = float(c.mean())
    rng = np.random.default_rng(SEED)
    bs = c[rng.integers(0, len(c), (DRAWS, len(c)))].mean(1)
    null = np.array([arm.daily(q)[arm.use].mean() for q in rotations])
    n = np.array([arm.perday[x] for x in arm.days_all])
    loo = [float(np.delete(c, k).mean()) for k in range(len(c))] if len(c) > 1 else [float('nan')]
    return dict(step=obs, ci95=[float(x) for x in np.percentile(bs, [2.5, 97.5])],
                p=float((1 + np.sum(null >= obs - 1e-12)) / (len(null) + 1)), rotation_mean=float(null.mean()),
                days=len(c), scored_codas=int(n[arm.use].sum()), scored_codas_all_days=len(arm.codas), near_pairs_all_days=arm.near_pairs,
                days_above_zero=int((c > 0).sum()), leave_one_day_out=[min(loo), max(loo)],
                step_all_days=float(d.mean()), n_days_all=len(d), codas_equal=float((c * n[arm.use]).sum() / n[arm.use].sum()),
                step_per_day={k: float(v) for k, v in zip(arm.days_all, d)}, codas_per_day=arm.perday)


def main(folder):
    rows, why = load(os.path.join(folder, 'S19A', 'retag.csv'))
    z = np.array([r['z'] for r in rows])
    print('rows', dict(why))
    ex = collections.defaultdict(list)
    for k, r in enumerate(rows):
        ex[r['ex']].append(k)
    labels = {}
    for e, ks in ex.items():
        for k in sorted(ks, key=lambda k: (rows[k]['t'], rows[k]['i'])):
            labels.setdefault((e, rows[k]['whale']), []).append(k)
    # pairs, echoes and certificates
    pairs, certified, echoes = {}, set(), 0
    for e, ks in ex.items():
        for a in ks:
            for b in ks:
                A, B = rows[a], rows[b]
                if A['whale'] == B['whale']:
                    continue
                dt = A['t'] - B['t']
                same = alike(A, B)
                if a < b and abs(dt) < 20 and not same and together(A, B):
                    certified.add((e, frozenset((A['whale'], B['whale']))))
                if same and abs(dt) <= 3 + E:
                    echoes += a < b
                    continue
                pairs.setdefault((a, B['whale']), []).append((b, dt, size_ok(A, B)))
    print('exchanges', len(ex), 'with two labels', sum(len({rows[k]['whale'] for k in ks}) > 1 for ks in ex.values()),
          'label pairs', len({(rows[a]['ex'], frozenset((rows[a]['whale'], w))) for a, w in pairs}), 'certified label pairs', len(certified),
          'echo pairs', echoes)
    over = lambda i, j: (rows[i]['ex'], frozenset((rows[i]['whale'], rows[j]['whale']))) in certified
    admits = dict(ALL=lambda i, j, s: True, OVERLAP=lambda i, j, s: over(i, j), SIZE=lambda i, j, s: s,
                  BOTH=lambda i, j, s: s and over(i, j), SUSPECT=lambda i, j, s: not over(i, j) and suspect_ok(rows[i], rows[j]))
    rng = np.random.default_rng(SEED)
    rot = []
    for _ in range(DRAWS):
        q = z.copy()
        for ks in labels.values():
            if len(ks) > 1:
                q[ks] = np.roll(z[ks], rng.integers(len(ks)))
        rot.append(q)
    out = {}
    for window in (15., 5.):
        for name, admit in admits.items():
            out[f'{name}_{int(window)}s'] = score(Arm(rows, pairs, window, admit), z, rot)
    # control 1: planted split
    rng = np.random.default_rng(SEED)
    ctl = {}
    for who in ('wearer', 'all'):
        L = [np.array(ks) for ks in labels.values() if len(ks) >= 6 and (who == 'all' or rows[ks[0]]['focal'])]
        pre = []
        for ks in L:
            n = len(ks)
            t = np.array([rows[k]['t'] for k in ks])
            dt = t[:, None] - t[None, :]
            ech = np.array([[a != b and abs(rows[a]['t'] - rows[b]['t']) <= 3 + E and alike(rows[a], rows[b]) for b in ks] for a in ks])
            siz = np.array([[size_ok(rows[a], rows[b]) for b in ks] for a in ks])
            ovl = np.array([[a != b and abs(rows[a]['t'] - rows[b]['t']) < 20 and not alike(rows[a], rows[b]) and bool(together(rows[a], rows[b])) for b in ks] for a in ks])
            pre.append((rows[ks[0]]['day'], (dt > 0) & (dt <= 15 + E) & ~ech, (np.abs(dt) > 15 + E) & ~ech, siz, ovl, np.abs(z[ks][:, None] - z[ks][None, :])))
        tot = collections.Counter()
        steps = []
        for _ in range(200):
            daily = collections.defaultdict(list)
            for day, near, far, siz, ovl, dz in pre:
                h = rng.integers(0, 2, len(dz)).astype(bool)
                cross = h[:, None] != h[None, :]
                N, F = near & cross, far & cross
                tot['near'] += N.sum()
                tot['size'] += (N & siz).sum()
                tot['overlap'] += N.sum() if (ovl & cross).any() else 0
                nn, nf = N.sum(1), F.sum(1)
                g = (nn > 0) & (nf > 0)
                daily[day] += list((dz * F).sum(1)[g] / nf[g] - (dz * N).sum(1)[g] / nn[g])
            steps.append(np.mean([np.mean(v) for v in daily.values() if len(v) >= MIN_CODAS]))
        ctl[who] = dict(labels=len(L), W=float(np.mean(steps)), share_pass_SIZE=float(tot['size'] / tot['near']), share_pass_OVERLAP=float(tot['overlap'] / tot['near']))
    A, O, S = out['ALL_15s'], out['OVERLAP_15s'], out['SIZE_15s']
    passes = lambda a: a['ci95'][0] > 0 and a['p'] <= .05
    cert = {'OVERLAP': ctl['wearer']['share_pass_OVERLAP'] <= .10, 'SIZE': ctl['wearer']['share_pass_SIZE'] <= .10}
    small = lambda a: a['step'] <= A['step'] / 3 and a['ci95'][1] < A['step']
    if not passes(A):
        verdict = 'no step to explain'
    elif passes(O) and passes(S) and all(cert.values()):
        verdict = 'Labels do not explain it'
    elif small(O) and small(S) and all(cert.values()):
        verdict = 'Labels may explain it (by the printed power 13 % to be called undecided)'
    else:
        verdict = 'Undecided'
    for k, v in out.items():
        print(k, json.dumps(v))
    print('planted split', json.dumps(ctl, indent=1), 'ALL/W', A['step'] / ctl['all']['W'], A['step'] / ctl['wearer']['W'])
    print('verdict', verdict, dict(ALL=passes(A), OVERLAP=passes(O), SIZE=passes(S)), 'certificates valid', cert,
          'at most a third with upper end below ALL', dict(OVERLAP=small(O), SIZE=small(S)))
    return dict(why=dict(why), exchanges=len(ex), certified=len(certified), echoes=int(echoes), arms=out, control=ctl, verdict=verdict)


if __name__ == '__main__':
    main(sys.argv[1])
