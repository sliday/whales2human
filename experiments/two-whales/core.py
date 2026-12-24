"""Shared pieces for the audit of two whales told apart at 99.4%. Rules: plan.md, sections 7, 8, 10 and 16."""
import collections, csv, datetime, hashlib, itertools
import numpy as np

CSV_SHA = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
K, MIN_BLOCK, EPS = 5, 3, 1e-9
A, B = '5722', '5727'
# (whale, date, codas) as listed in the plan
BLOCKS = [(A, d, n) for d, n in [
    ('2005-02-11', 3), ('2005-02-15', 6), ('2005-02-27', 7), ('2005-03-06', 8), ('2005-03-09', 20),
    ('2008-02-23', 15), ('2008-03-23', 12), ('2009-02-18', 16), ('2010-01-23', 15), ('2010-02-02', 37),
    ('2010-02-11', 18), ('2010-02-12', 114), ('2010-03-04', 29)]] + [(B, d, n) for d, n in [
    ('2005-01-23', 20), ('2005-01-26', 9), ('2005-02-03', 2), ('2005-02-07', 3), ('2005-02-18', 1),
    ('2005-03-06', 4), ('2008-02-23', 4), ('2008-03-23', 16), ('2010-02-12', 82), ('2010-03-04', 75)]]


def vector(ici):
    """Eight numbers as the authors' program builds them: intervals at the right, zeros at the left."""
    j = next((i for i, v in enumerate(ici) if v == 0), 8)
    row = [0.0] * 9
    row[9 - j:] = ici[:j]
    return row[1:]


def read(path):
    raw = open(path, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == CSV_SHA, 'other version of DominicaCodas.csv'
    out = []
    for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        d, m, y = r['Date'].replace('-', '/').split('/')
        r['day'] = datetime.date(int(y), int(m), int(d)).isoformat()
        r['ici'] = [float(r['ICI%d' % i]) for i in range(1, 10)]
        r['num'] = int(r['codaNUM2018'])
        out.append(r)
    return out


def pair_rows(rows, a=A, b=B):
    return sorted((r for r in rows if r['IDN'] in (a, b)), key=lambda r: r['num'])


def blocks_of(rows):
    """List of (whale, date) and the block number of every row."""
    names = sorted({(r['IDN'], r['day']) for r in rows})
    at = {x: i for i, x in enumerate(names)}
    return names, np.array([at[r['IDN'], r['day']] for r in rows])


def votes(X, day, block, nb, allowed=None):
    """votes[i, b]: how many of coda i's K nearest codas from other dates belong to block b."""
    D = np.round(((X[:, None, :] - X[None, :, :]) ** 2).sum(2), 12)
    D[day[:, None] == day[None, :]] = np.inf
    if allowed is not None:
        D[~allowed] = np.inf
    near = np.argsort(D, axis=1, kind='stable')[:, :K]
    V = np.zeros((len(X), nb))
    np.add.at(V, (np.arange(len(X))[:, None], block[near]), 1)
    return V


def scores(V, block, names, use=None):
    """S for each row of names (arrangements x blocks, 1 = first whale)."""
    names = np.atleast_2d(names).astype(float)
    use = np.ones(len(block), bool) if use is None else use
    M = np.zeros((names.shape[1], len(block)))
    M[block[use], np.where(use)[0]] = 1
    size = M.sum(1)
    keep = size >= MIN_BLOCK
    said = (V @ names.T > K / 2).astype(float)
    share = (M[keep] @ said).T / size[keep]
    n = names[:, keep]
    with np.errstate(divide='ignore', invalid='ignore'):
        return ((share * n).sum(1) / n.sum(1) + ((1 - share) * (1 - n)).sum(1) / (1 - n).sum(1)) / 2


def design(names, first=A):
    """Real names as 0/1, shared dates as pairs of blocks, single-whale blocks, year of each block."""
    real = np.array([int(w == first) for w, _ in names])
    by = collections.defaultdict(list)
    for i, (_, d) in enumerate(names):
        by[d].append(i)
    pairs = [v for v in by.values() if len(v) == 2]
    single = [v[0] for v in by.values() if len(v) == 1]
    return real, pairs, single, np.array([int(d[:4]) for _, d in names])


def groups(single, year, inside_year):
    if not inside_year:
        return [single]
    return [[i for i in single if year[i] == y] for y in sorted({year[i] for i in single})]


def every(names, inside_year=False, first=A):
    """All arrangements of section 10, or of section 16A."""
    real, pairs, single, year = design(names, first)
    choices = [[{p[0]: x, p[1]: 1 - x} for x in (0, 1)] for p in pairs]
    for g in groups(single, year, inside_year):
        k = int(real[g].sum()) if g else 0
        choices.append([{i: int(i in c) for i in g} for c in itertools.combinations(g, k)])
    out = []
    for combo in itertools.product(*choices):
        row = np.zeros(len(names), np.int8)
        for part in combo:
            for i, x in part.items():
                row[i] = x
        out.append(row)
    return np.array(out)


def some(names, n, rng, inside_year=False, first=A):
    real, pairs, single, year = design(names, first)
    out = np.tile(real, (n, 1))
    for a, b in pairs:
        f = rng.random(n) < .5
        out[f, a], out[f, b] = real[b], real[a]
    for g in groups(single, year, inside_year):
        if len(set(real[g])) > 1:
            out[:, g] = real[g][np.argsort(rng.random((n, len(g))), axis=1)]
    return out
