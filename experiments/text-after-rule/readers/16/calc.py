"""Packet 16: do two voices change the kind of coda at the same time? Usage: calc.py DATA"""
import sys, csv, json, hashlib
from collections import defaultdict, Counter
import numpy as np

D, DRAWS, SEED = sys.argv[1], 2000, 16
raw = open(f'{D}/S01/sperm-whale-dialogues.csv', 'rb').read()
assert hashlib.sha256(raw).hexdigest() == '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
rows = []
for i, r in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines())):
    n = int(float(r['nClicks'])); tag = r['REC'].split('_')[0][:-3]
    rows.append(dict(i=i, rec=r['REC'], tag=tag, date=tag[2:5], n=n, t=float(r['TsTo']), who=int(float(r['Whale'])),
                     g=np.array([float(r[f'ICI{k}']) for k in range(1, n)])))
long_enough = [r for r in rows if r['n'] >= 3]


def dedupe(calls, against_all=False):
    kept, pool = [], defaultdict(list)
    for r in calls:
        dup = any((q['tag'] != r['tag'] or (q['rec'] == r['rec'] and abs(q['t'] - r['t']) < .5))
                  and (np.abs(q['g'] - r['g']) <= .002 + 1e-9).all() for q in pool[r['date'], r['n']])
        if not dup:
            kept.append(r)
        if not dup or against_all:
            pool[r['date'], r['n']].append(r)
    return kept


def kind(r, limit=1.5, count_only=False):
    g = r['g']
    if count_only or g.max() < limit * g.min():
        return (r['n'],)
    return (r['n'],) + tuple(bool(x) for x in g > np.sqrt(g.max() * g.min()))


def logit_fit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X, X.T @ (y - p))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    return b, 1 / (1 + np.exp(-X @ b))


class World:
    def __init__(self, calls, **kw):
        voices = defaultdict(list)
        for r in calls:
            voices[r['rec'], r['who']].append(r)
        code = {}
        self.v = []
        for (rec, who), q in voices.items():
            if len(q) < 4:
                continue
            q.sort(key=lambda r: (r['t'], r['i']))
            self.v.append(dict(rec=rec, who=who, date=q[0]['date'], t=np.array([r['t'] for r in q]), i0=q[0]['i'],
                               k=np.array([code.setdefault(kind(r, **kw), len(code)) for r in q])))
        self.v.sort(key=lambda v: v['i0'])          # file order = time order inside an episode
        seen, pos = set(), 0
        for v in self.v:
            v['first'] = v['rec'] not in seen; seen.add(v['rec'])
            v['sl'] = slice(pos, pos + len(v['k']) - 1); pos += len(v['k']) - 1
        self.n = pos
        length = np.concatenate([np.diff(v['t']) for v in self.v])
        self.zero = int((length <= 0).sum())
        self.loglen = np.log(np.maximum(length, .001))
        self.early = np.concatenate([(np.arange(len(v['k']) - 1) < 3).astype(float) for v in self.v])
        self.date = np.concatenate([[v['date']] * (len(v['k']) - 1) for v in self.v])
        byrec = defaultdict(list)
        for v in self.v:
            byrec[v['rec']].append(v)
        P = []
        for vs in byrec.values():
            for a in range(len(vs)):
                for b in range(a + 1, len(vs)):
                    ta, tb = vs[a]['t'], vs[b]['t']
                    lo = np.maximum(ta[:-1, None], tb[None, :-1]); hi = np.minimum(ta[1:, None], tb[None, 1:])
                    short = np.minimum(np.diff(ta)[:, None], np.diff(tb)[None, :])
                    i, j = np.nonzero(hi - lo > .5 * short)
                    P += list(zip(i + vs[a]['sl'].start, j + vs[b]['sl'].start))
        self.P = np.array(P)
        self.multi = sum(len(vs) > 1 for vs in byrec.values()); self.episodes = len(byrec)

    def surprises(self, kinds, paired_only=False):
        y, odds, dest = np.empty(self.n), np.empty(self.n), np.empty(self.n, int)
        for v, k in zip(self.v, kinds):
            c = (k[1:] != k[:-1]); r = (c.sum() + .5) / (len(c) + 1)
            y[v['sl']], odds[v['sl']], dest[v['sl']] = c, np.log(r / (1 - r)), k[1:]
        X = np.column_stack([np.ones(self.n), self.loglen, self.early, odds])
        if paired_only:
            u = np.unique(self.P); b, _ = logit_fit(X[u], y[u]); p = 1 / (1 + np.exp(-X @ b))
        else:
            b, p = logit_fit(X, y)
        return y, y - p, dest, b

    def corr(self, e, mask=None, over_steps=False):
        i, j = (self.P if mask is None else self.P[mask]).T
        den = np.mean(e ** 2) if over_steps else np.mean(e[i] ** 2 + e[j] ** 2) / 2
        return float(np.mean(e[i] * e[j]) / den)

    def rotate(self, rng):
        return [v['k'] if v['first'] else np.roll(v['k'], -rng.integers(1, len(v['k']))) for v in self.v]

    def run(self, draws, seed=SEED):
        y, e, dest, b = self.surprises([v['k'] for v in self.v])
        i, j = self.P.T
        d = self.date[i]
        both = (y[i] == 1) & (y[j] == 1)
        dates = sorted(set(d))
        stats = lambda e: [self.corr(e), self.corr(e, over_steps=True), self.corr(e, d != '061')] + [self.corr(e, d == x) for x in dates]
        real = stats(e)
        rng = np.random.default_rng(seed)
        null, same = [], []
        for _ in range(draws):
            ys, es, ds, _ = self.surprises(self.rotate(rng))
            null.append(stats(es)); bb = (ys[i] == 1) & (ys[j] == 1); same.append((ds[i] == ds[j])[bb].mean())
        null = np.array(null)
        pv = lambda c, x: float((1 + (c >= x - 1e-12).sum()) / (1 + draws))
        eq, eqn = np.mean(real[3:]), null[:, 3:].mean(1)
        out = dict(voices=len(self.v), steps=self.n, pairs=len(self.P), episodes=self.episodes, episodes_with_two_voices=self.multi, zero_length=self.zero,
                   changes=int(y.sum()), steps_in_pairs=len(np.unique(self.P)), both_change=int(both.sum()),
                   one_change=int((y[i] != y[j]).sum()), neither=int(((y[i] == 0) & (y[j] == 0)).sum()),
                   coef=[float(x) for x in b], corr=real[0], null_mean=float(null[:, 0].mean()), null_sd=float(null[:, 0].std()), p=pv(null[:, 0], real[0]),
                   corr_scaled_over_all_steps=real[1], p_scaled_over_all_steps=pv(null[:, 1], real[1]),
                   corr_without_2_March_2015=real[2], p_without_2_March_2015=pv(null[:, 2], real[2]), pairs_without_2_March_2015=int((d != '061').sum()),
                   corr_dates_equal=float(eq), p_dates_equal=pv(eqn, eq),
                   by_date={x: dict(pairs=int((d == x).sum()), corr=real[3 + q], p=pv(null[:, 3 + q], real[3 + q])) for q, x in enumerate(dates)},
                   same_new_kind=int((dest[i] == dest[j])[both].sum()), same_new_kind_share=float((dest[i] == dest[j])[both].mean()),
                   same_new_kind_share_rotated=float(np.mean(same)))
        return out


calls = dedupe(long_enough)
W = World(calls)
main = W.run(DRAWS)
print('rows', len(rows), 'with 3+ clicks', len(long_enough), 'after double views', len(calls),
      'if matched against dropped rows too', len(dedupe(long_enough, True)))
print(json.dumps(main, indent=1))
_, e2, _, _ = W.surprises([v['k'] for v in W.v], paired_only=True)
print('fit on paired steps only: corr', W.corr(e2))
var = {}
for name, kw in (('click count only', dict(count_only=True)), ('limit 1.3', dict(limit=1.3))):
    o = World(calls, **kw).run(DRAWS)
    var[name] = {k: o[k] for k in ('changes', 'both_change', 'corr', 'p', 'corr_without_2_March_2015', 'p_without_2_March_2015')}
    print(name, json.dumps(var[name]))
verdict = 'joint change found, the prediction fails' if main['p'] < .05 else 'changes do not come together'
print('VERDICT', verdict)
