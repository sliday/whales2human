#!/usr/bin/env python3
"""Independent checker for experiments/join-cycle-plan.md (written from the plan only).

Usage: python3 -I experiments/join_cycle_check.py INPUT_DIR [--cases FILE]
Standard library only. Times are exact integers in units of 1e-22 s.
"""
import sys, os, csv, hashlib, math, random, bisect
from fractions import Fraction
from collections import Counter, defaultdict

U = 10 ** 22
SEC = U
MS = U // 1000
M = 10 ** 6                      # rotation scale: u = k*L/1e6 exact in units of 1e-28 s
SEED = 20261221
R_ROT = 499
LAM = 1.0
TSV_OUT = None                   # set by --cases FILE
HERE = os.path.dirname(os.path.abspath(__file__))


def ticks(s):
    f = Fraction(s.strip()) * U
    assert f.denominator == 1, s
    return int(f)


def fstr(x):
    return str(Fraction(x, U))


# ---------------------------------------------------------------- rows
class Row:
    __slots__ = ('line', 'tag', 'rec', 'whale', 'focal', 'start', 'clicks', 'n', 'gaps',
                 'complete', 'end', 'reach', 'flag', 'cluster', 'code', 'voice', 'idx', 'ipi')


def make_row(line, tag, rec, whale, focal, tsto, n, icis, code=''):
    r = Row()
    r.line, r.tag, r.rec, r.whale, r.focal, r.code = line, tag, rec, whale, focal, code
    r.start = tsto
    r.n = n
    use = icis[:min(n - 1, 40)]
    gaps = []
    for g in use:
        if g <= 0:
            break
        gaps.append(g)
    r.gaps = gaps
    clicks = [tsto]
    for g in gaps:
        clicks.append(clicks[-1] + g)
    r.clicks = clicks
    r.complete = (n <= 40 and len(gaps) == n - 1)
    r.end = clicks[-1] if r.complete else None
    r.reach = clicks[-1]
    r.flag = False
    r.voice = (tag, rec, whale) if focal == '0' else None
    r.ipi = None
    return r


def ipi_of(strs):
    """Post hoc (review): median of stored click IPIs that are > 0 and not 65535."""
    v = sorted(Fraction(x.strip()) for x in strs if x.strip())
    v = [x for x in v if x > 0 and x != 65535]
    if not v:
        return None
    h = len(v) // 2
    return v[h] if len(v) % 2 == 1 else (v[h - 1] + v[h]) / 2


def read_inputs(D):
    with open(os.path.join(HERE, 'join-cycle.sha256')) as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            h, p = ln.split(None, 1)
            got = hashlib.sha256(open(os.path.join(D, p.strip()), 'rb').read()).hexdigest()
            assert got == h, ('hash mismatch', p)
    s01 = {}
    with open(os.path.join(D, 'S01/DominicaCodas.csv'), encoding='utf-8-sig', newline='') as f:
        for x in csv.DictReader(f):
            d, m, y = x['Date'].strip().replace('-', '/').split('/')
            s01[x['codaNUM2018'].strip()] = '%04d-%02d-%02d' % (int(y), int(m), int(d))
    rows = []
    with open(os.path.join(D, 'S19A/dswp-2014-2016-retagged-maor-2025.csv'),
              encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        for x in rd:
            line = rd.line_num
            fo = x['Focal'].strip()
            focal = {'1.0': '1', '0.0': '0', '': None}[fo]
            n = int(Fraction(x['nClicks'].strip()))
            icis = [ticks(x['ICI%d' % i]) for i in range(1, 41)]
            rows.append(make_row(line, x['Tag'].strip(), x['REC'].strip(), x['Whale'].strip(),
                                 focal, ticks(x['TsTo']), n, icis, x['codaNUM2018'].strip()))
            rows[-1].ipi = ipi_of([x['IPI%d' % i] for i in range(1, 41)])
    dates = {}
    bytag = defaultdict(Counter)
    for r in rows:
        if r.code in s01:
            bytag[r.tag][s01[r.code]] += 1
    for tag in sorted(set(r.tag for r in rows)):
        c = bytag.get(tag)
        if not c:
            dates[tag] = None
            continue
        mx = max(c.values())
        dates[tag] = min(d for d, v in c.items() if v == mx)
    for t in ('sw115b', 'sw133b', 'sw134a'):
        assert dates[t] is not None and dates[t].startswith('2016'), (t, dates[t])
    return rows, dates


# ---------------------------------------------------------------- selection
def build(rows, dates):
    """Flags, clusters, intervals. Returns dict with everything needed."""
    tol = 2 * MS
    # duplicate flags
    groups = defaultdict(list)
    for r in rows:
        if r.complete and dates.get(r.tag) is not None:
            groups[(dates[r.tag], r.n)].append(r)
    for key, lst in groups.items():
        wear = [r for r in lst if r.focal == '1']
        for a in wear:
            for b in lst:
                if b.tag == a.tag:
                    continue
                if all(abs(g1 - g2) <= tol for g1, g2 in zip(a.gaps, b.gaps)):
                    a.flag = True
                    b.flag = True
    tags = defaultdict(list)
    for r in rows:
        tags[r.tag].append(r)
    T = {}
    for tag in sorted(tags):
        rs = sorted(tags[tag], key=lambda r: (r.start, r.line))
        clusters = []  # [start, end]
        for r in rs:
            if clusters and r.start <= clusters[-1][1] + 30 * SEC:
                clusters[-1][1] = max(clusters[-1][1], r.reach)
            else:
                clusters.append([r.start, r.reach])
            r.cluster = len(clusters) - 1
        has_wearer = any(r.focal == '1' for r in rs)
        flagged = sorted(r.start for r in rs if r.flag)
        flagged_rows = [r for r in rs if r.flag]
        blocked = sorted((r.reach, r.reach + 3 * SEC) for r in rs
                         if r.focal == '1' and not r.complete)
        won = sorted(r.start for r in rs if r.focal == '1' and not r.flag)
        wend = sorted(r.end for r in rs if r.focal == '1' and not r.flag and r.complete)
        oon = sorted(r.start for r in rs if r.focal == '0' and not r.flag)
        von = defaultdict(list)
        for r in rs:
            if r.focal == '0' and not r.flag:
                von[r.voice].append(r.start)
        wclicks = sorted(c for r in rs if r.focal == '1' for c in r.clicks)
        T[tag] = dict(rows=rs, clusters=clusters, has_wearer=has_wearer, flagged=flagged,
                      flagged_rows=flagged_rows, blocked=blocked, won=won, wend=wend,
                      oon=oon, von={k: sorted(v) for k, v in von.items()}, wclicks=wclicks,
                      date=dates.get(tag))
    # intervals
    excl = Counter()
    ivs = []
    dup_excl = 0
    dup_cens = 0
    for tag in sorted(T):
        info = T[tag]
        voices = defaultdict(list)
        for r in info['rows']:
            if r.focal == '0' or (r.focal is None):
                voices[(r.tag, r.rec, r.whale)].append(r)
        for v in sorted(voices):
            vr = voices[v]  # already in (start, line) order
            for i, A in enumerate(vr):
                B = vr[i + 1] if i + 1 < len(vr) else None
                if not info['has_wearer']:
                    excl['focal unknown'] += 1
                    continue
                if not A.complete:
                    excl['unknown end'] += 1
                    continue
                E = A.end
                cend = info['clusters'][A.cluster][1]
                fl = info['flagged']
                # earliest flagged start > E (excluding B for the B-flag test)
                fl_after = [r.start for r in info['flagged_rows'] if r.start > E]
                fl_after_exB = [r.start for r in info['flagged_rows'] if r.start > E and r is not B]
                bl_after = [a for a, b in info['blocked'] if a > E]
                cands = [(E + 60 * SEC, 0, '60s'), (cend, 1, 'cluster')]
                if fl_after:
                    cands.append((min(fl_after), 2, 'flag'))
                if bl_after:
                    cands.append((min(bl_after), 3, 'blocked'))
                stop, _, reason = min(cands)
                cands_exB = [c for c in cands if c[2] != 'flag']
                if fl_after_exB:
                    cands_exB.append((min(fl_after_exB), 2, 'flag'))
                stop_exB = min(cands_exB)[0]
                hist = any(r.start <= E and r.reach >= E - 60 * SEC for r in info['flagged_rows'])
                if A.flag or (B is not None and B.flag and B.start <= stop_exB) or hist:
                    excl['duplicate flag'] += 1
                    dup_excl += 1
                    continue
                if B is not None and B.start <= E:
                    excl['own overlap'] += 1
                    continue
                if any(a <= E <= b for a, b in info['blocked']):
                    excl['origin blocked'] += 1
                    continue
                if (B is not None and B.cluster == A.cluster and B.start - E <= 60 * SEC
                        and B.start <= stop):
                    ev, fu = 1, B.start - E
                    reason = 'event'
                else:
                    ev, fu = 0, stop - E
                if fu <= 0:
                    excl['no follow-up'] += 1
                    continue
                excl['retained'] += 1
                if reason == 'flag':
                    dup_cens += 1
                ivs.append(dict(tag=tag, voice=v, A=A, B=B, E=E, fu=fu, ev=ev, reason=reason,
                                date=info['date']))
    return T, ivs, excl, dup_excl, dup_cens


# ---------------------------------------------------------------- covariates
def cnt(L, a, b):
    """number of x in L with a < x <= b"""
    return bisect.bisect_right(L, b) - bisect.bisect_right(L, a)


def cov(info, voice, t, won, wend, zwin=SEC, scale=1):
    """(z, c, wcount, ocount, q) at absolute time t (all in same scale)."""
    S = SEC * scale
    z = 1 if cnt(won, t - zwin * scale, t) > 0 else 0
    c = 1 if cnt(wend, t - 2 * S, t) > 0 else 0
    w = cnt(won, t - 60 * S, t - S)
    return z, c, w


def cov_other(info, voice, t):
    own = info['von'].get(voice, [])
    o = cnt(info['oon'], t - 60 * SEC, t) - cnt(own, t - 60 * SEC, t)
    q = 1 if (cnt(info['oon'], t - SEC, t) - cnt(own, t - SEC, t)) > 0 else 0
    return o, q


LOG = {}


def lg(n):
    v = LOG.get(n)
    if v is None:
        v = LOG[n] = math.log(1 + n)
    return v


# ---------------------------------------------------------------- risk sets
def risk_pairs(ivs, clock='end'):
    """List of events: dict(tag, date, idx of event iv, members=[(iv index, t_abs)]).
    clock 'end': time = elapsed since E, entry 0.  'start': time since A.start, entry E-A.start."""
    bytag = defaultdict(list)
    for j, iv in enumerate(ivs):
        bytag[iv['tag']].append(j)
    evs = []
    for tag in sorted(bytag):
        js = bytag[tag]
        for i in js:
            iv = ivs[i]
            if not iv['ev']:
                continue
            if clock == 'end':
                tau = iv['fu']
                mem = [(j, ivs[j]['E'] + tau) for j in js if ivs[j]['fu'] >= tau]
            else:
                o_i = iv['A'].start
                tau = iv['E'] + iv['fu'] - o_i
                mem = []
                for j in js:
                    o_j = ivs[j]['A'].start
                    ent = ivs[j]['E'] - o_j
                    ex = ent + ivs[j]['fu']
                    if ent < tau <= ex:
                        mem.append((j, o_j + tau))
            evs.append(dict(tag=tag, date=iv['date'], i=i, mem=mem))
    return evs


def design(evs, ivs, T, zwin=SEC, won_map=None, wend_map=None, scale=1, other_cache=None):
    """Returns list of (x_event, [(x, count), ...]) with x = (z, c, w, o, q) floats,
    and z_event list, risk-mean z list."""
    out = []
    for k, ev in enumerate(evs):
        info = T[ev['tag']]
        won = won_map[ev['tag']] if won_map else info['won']
        wend = wend_map[ev['tag']] if wend_map else info['wend']
        cc = Counter()
        xe = None
        oc = other_cache[k] if other_cache else None
        for m, (j, t) in enumerate(ev['mem']):
            iv = ivs[j]
            z, c, w = cov(info, iv['voice'], t * scale, won, wend, zwin, scale)
            if oc is not None:
                o, q = oc[m]
            else:
                o, q = cov_other(info, iv['voice'], t)
            key = (z, c, w, o, q)
            cc[key] += 1
            if j == ev['i']:
                xe = key
        out.append((xe, list(cc.items())))
    return out


def to_x(key, cols):
    z, c, w, o, q = key
    full = (float(z), float(c), lg(w), lg(o), float(q))
    return tuple(full[i] for i in cols)


def prep(des, cols):
    res = []
    for xe, mem in des:
        cc = Counter()
        for key, n in mem:
            cc[to_x(key, cols)] += n
        res.append((to_x(xe, cols), list(cc.items())))
    return res


# ---------------------------------------------------------------- Cox
def terms(beta, data):
    p = len(beta)
    out = []
    for xe, mem in data:
        etas = [sum(b * x for b, x in zip(beta, xx)) for xx, n in mem]
        mx = max(etas)
        s = sum(n * math.exp(e - mx) for (xx, n), e in zip(mem, etas))
        out.append(sum(b * x for b, x in zip(beta, xe)) - mx - math.log(s))
    return out


def objective(beta, data, lam=LAM):
    return sum(terms(beta, data)) - 0.5 * lam * sum(b * b for b in beta)


def solve(A, b):
    n = len(b)
    Mx = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(Mx[r][c]))
        Mx[c], Mx[piv] = Mx[piv], Mx[c]
        for r in range(n):
            if r != c and Mx[r][c] != 0.0:
                f = Mx[r][c] / Mx[c][c]
                for k in range(c, n + 1):
                    Mx[r][k] -= f * Mx[c][k]
    return [Mx[i][n] / Mx[i][i] for i in range(n)]


def fit(data, p, lam=LAM, maxit=200):
    beta = [0.0] * p
    for it in range(maxit):
        g = [-lam * b for b in beta]
        H = [[-(lam if i == j else 0.0) for j in range(p)] for i in range(p)]
        for xe, mem in data:
            etas = [sum(b * x for b, x in zip(beta, xx)) for xx, n in mem]
            mx = max(etas)
            S0 = 0.0
            S1 = [0.0] * p
            S2 = [[0.0] * p for _ in range(p)]
            for (xx, n), e in zip(mem, etas):
                wgt = n * math.exp(e - mx)
                S0 += wgt
                for a in range(p):
                    wa = wgt * xx[a]
                    S1[a] += wa
                    row = S2[a]
                    for b in range(a, p):
                        row[b] += wa * xx[b]
            mu = [s / S0 for s in S1]
            for a in range(p):
                g[a] += xe[a] - mu[a]
                for b in range(a, p):
                    v = S2[a][b] / S0 - mu[a] * mu[b]
                    H[a][b] -= v
                    if b != a:
                        H[b][a] -= v
        step = solve([[-h for h in r] for r in H], g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            return beta
    raise RuntimeError('Newton did not converge')


# ---------------------------------------------------------------- analyses
FULL = (0, 1, 2, 3, 4)
BASE = (1, 2, 3, 4)


def analysis_core(des, evs):
    dfull = prep(des, FULL)
    beta = fit(dfull, 5)
    return beta, dfull


def heldout(des, evs):
    dfull = prep(des, FULL)
    dbase = prep(des, BASE)
    dates = sorted(set(e['date'] for e in evs))
    per = {}
    allg = []
    jk = {}
    for d in dates:
        tr = [k for k, e in enumerate(evs) if e['date'] != d]
        te = [k for k, e in enumerate(evs) if e['date'] == d]
        bf = fit([dfull[k] for k in tr], 5)
        bb = fit([dbase[k] for k in tr], 4)
        jk[d] = bf
        tf = terms(bf, [dfull[k] for k in te])
        tb = terms(bb, [dbase[k] for k in te])
        gains = [a - b for a, b in zip(tf, tb)]
        allg.extend(gains)
        per[d] = (len(te), sum(gains) / len(gains))
    return sum(allg) / len(allg), per, jk


def fit_subset(des, evs, keep):
    d = prep([des[k] for k, e in enumerate(evs) if keep(e)], FULL)
    return fit(d, 5)


# ---------------------------------------------------------------- rotations
G = {}


def rot_worker(r):
    evs, ivs, T, other, draws = G['evs'], G['ivs'], G['T'], G['other'], G['draws'][r]
    won_map, wend_map = {}, {}
    for tag in sorted(T):
        info = T[tag]
        cls = info['clusters']
        on, en = [], []
        for row in info['rows']:
            if row.focal != '1' or row.flag:
                continue
            cs, ce = cls[row.cluster]
            L = ce - cs
            k = draws.get((tag, row.cluster), 0)
            u = k * L
            if row.start * M + u >= ce * M:
                u -= L * M
            on.append(row.start * M + u)
            if row.complete:
                en.append(row.end * M + u)
        won_map[tag] = sorted(on)
        wend_map[tag] = sorted(en)
    des = design(evs, ivs, T, SEC, won_map, wend_map, M, other)
    O = sum(1 for xe, mem in des if xe[0] == 1)
    beta = fit(prep(des, FULL), 5)
    return beta[0], O


def make_draws(T, R):
    rng = random.Random(SEED)
    out = []
    for r in range(R):
        d = {}
        for tag in sorted(T):
            for ci, (cs, ce) in enumerate(T[tag]['clusters']):
                if ce - cs > 0:
                    d[(tag, ci)] = rng.randrange(1000000)
        out.append(d)
    return out


def verdict(nev, O, E_rot, beta, R, p_up, p_lo, gain, per, beta_dom, hr_hi):
    if nev < 100 or O < 30 or E_rot is None or E_rot == 0 or O / E_rot <= 1:
        return 'evidence gap'
    scored = [g for d, (n, g) in per.items() if n >= 10]
    if (beta > 0 and R > 0 and p_up is not None and p_up <= 0.05 and gain > 0
            and scored and sum(1 for g in scored if g > 0) * 2 >= len(scored)
            and beta_dom > 0):
        return 'supported'
    if (beta <= 0 and hr_hi < 1.4) or (beta < 0 and p_lo is not None and p_lo <= 0.05):
        return 'refuted'
    return 'inconclusive'


def pvals(beta, rb):
    R = len(rb)
    if R == 0:
        return None, None
    return (1 + sum(1 for b in rb if b >= beta)) / (1 + R), (1 + sum(1 for b in rb if b <= beta)) / (1 + R)


# ---------------------------------------------------------------- self-tests
def selftests():
    # no look-ahead in covariates
    info = dict(oon=[10 * SEC], von={})
    t = 5 * SEC
    assert cov(info, 'v', t, [t + 1], [t + 1]) == (0, 0, 0)
    assert cov(info, 'v', t, [t], [t]) == (1, 1, 0)
    assert cov(info, 'v', t, [t - SEC], [t - 2 * SEC]) == (0, 0, 1)
    assert cov_other(info, 'v', 9 * SEC) == (0, 0)
    # Newton vs grid (1-D)
    rng = random.Random(1)
    data = []
    for _ in range(60):
        mem = [((float(rng.random() < 0.3),), 1) for _ in range(8)]
        data.append((mem[0][0], mem))
    b = fit(data, 1)
    grid = max((objective([x / 1000.0], data), x / 1000.0) for x in range(-3000, 3001))[1]
    assert abs(b[0] - grid) < 2e-3, (b, grid)
    # planted effect / reverse effect
    for sign in (1, -1):
        data = []
        for _ in range(300):
            mem = [((float(rng.random() < 0.3), rng.random()), 1) for _ in range(10)]
            wts = [math.exp(sign * 1.5 * x[0][0]) for x in mem]
            u = rng.random() * sum(wts)
            acc = 0
            for x, wv in zip(mem, wts):
                acc += wv
                if acc >= u:
                    break
            data.append((x[0], mem))
        b = fit(data, 2)
        assert (b[0] > 0) == (sign > 0), (sign, b)
        if sign < 0:
            v = verdict(500, 100, 50.0, b[0], 499, 0.002, 0.002, 1.0, {'d': (50, 1.0)}, 1.0, 2.0)
            assert v != 'supported'
    # zero rotations
    assert pvals(1.0, []) == (None, None)
    assert verdict(500, 100, 50.0, 1.0, 0, None, None, 1.0, {'d': (50, 1.0)}, 1.0, 9.0) != 'supported'
    # selection path on synthetic rows
    def R(line, tag, whale, focal, start_s, n, gap_ms, rec='r1'):
        g = ticks(str(Fraction(gap_ms, 1000)))
        icis = [g] * (n - 1) + [0] * (40 - (n - 1))
        return make_row(line, tag, rec, whale, focal, ticks(str(start_s)), n, icis[:40])
    rows = [
        R(2, 'tA', '1', '1', 0, 4, 100),          # wearer
        R(3, 'tA', '2', '0', 1, 4, 200),          # voice 2 A1 end 1.6
        R(4, 'tA', '2', '0', 5, 4, 200),          # B: event e=3.4
        R(5, 'tA', '2', '0', 5.5, 4, 200),        # own overlap (starts before end 5.6)
        R(6, 'tA', '2', '0', 9, 4, 200),
        R(7, 'tA', '3', '0', 2, 50, 10),          # unknown end
        R(8, 'tA', '1', '1', 20, 5, 300),         # wearer flagged (dup on tB)
        R(9, 'tB', '1', '1', 100, 5, 300),
        R(10, 'tC', '2', '0', 0, 4, 150),         # focal unknown tag
    ]
    rows[-1].focal = None
    rows[-1].voice = None
    for r in rows:
        pass
    Tt, ivt, ex, de, dc = build(rows, {'tA': 'd', 'tB': 'd', 'tC': 'd'})
    assert rows[6].flag and rows[7].flag
    assert ex['focal unknown'] == 1 and ex['unknown end'] == 1 and ex['own overlap'] >= 1, ex
    # row 6 (start 9, end 9.6): flagged row at 20 reach 21.2 → censored at 20? flag start 20 > E.
    last = [iv for iv in ivt if iv['A'].line == 6]
    assert last and last[0]['reason'] == 'flag' and last[0]['fu'] == 20 * SEC - last[0]['E']
    # history-blocked: interval with E after flagged row (none here) ; check via direct case
    rows2 = [R(2, 'tA', '1', '1', 0, 5, 300), R(3, 'tA', '2', '0', 3, 4, 100),
             R(4, 'tA', '2', '0', 8, 4, 100), R(5, 'tB', '1', '1', 50, 5, 300)]
    Tt, ivt, ex, de, dc = build(rows2, {'tA': 'd', 'tB': 'd'})
    assert ex['duplicate flag'] == 2, ex
    # wearer unknown-end block
    rows3 = [R(2, 'tA', '1', '1', 4, 45, 10), R(3, 'tA', '2', '0', 0, 4, 100),
             R(4, 'tA', '2', '0', 20, 4, 100), R(5, 'tA', '2', '0', 5, 4, 100)]
    Tt, ivt, ex, de, dc = build(rows3, {'tA': 'd'})
    # voice 2 rows: 0 (E .3), 5 (E 5.3, inside span [4.4,7.4]), 20
    r0 = [iv for iv in ivt if iv['A'].line == 3]
    assert r0 and r0[0]['reason'] == 'blocked', r0
    assert ex['origin blocked'] == 1, ex
    # post hoc (code review of #548): voice-specific fixed clocks, no response to the
    # wearer. Tag-pooled risk sets give a large cue effect; voice strata give none.
    rows4, dates4, ln = [], {}, 2
    def S(tag, whale, focal, start, gap):
        g = ticks(gap)
        return make_row(ln, tag, 'r1', whale, focal, ticks(start), 3, [g, g] + [0] * 38)
    for k in range(6):
        tag = 'T%d' % k
        dates4[tag] = 'd%d' % k
        for i in range(150):
            rows4.append(S(tag, '1', '1', str(10 + 2 * i), '0.2')); ln += 1
        for i in range(149):
            rows4.append(S(tag, '2', '0', str(Fraction('10.3') + Fraction(k, 20) + 2 * i), '0.1')); ln += 1
        for i in range(14):
            rows4.append(S(tag, '3', '0', str(Fraction('11.5') + 20 * i), '0.1')); ln += 1
    T4, iv4, _, _, _ = build(rows4, dates4)
    for by_voice, own in ((False, False), (True, False), (False, True), (True, True)):
        ev4 = voice_events(iv4, by_voice)
        if own:
            d4 = design_own(ev4, iv4, T4)
            b4 = fit([(x6(xe), [(x6(k), n) for k, n in mem]) for xe, mem in d4], 6)[0]
        else:
            b4 = analysis_core(design(ev4, iv4, T4), ev4)[0][0]
        if by_voice:
            assert abs(b4) < 1e-6, (by_voice, own, b4)
        else:
            assert b4 > 1, (by_voice, own, b4)   # own rate alone does not fix it
    print('self-tests passed')


# ---------------------------------------------------------------- main
# ---------------------------------------------------------------- post hoc (pre-publication review)
def posthoc_fit(rows, dates, drop):
    """Refit with other-voice rows in `drop` removed as voices (they still form clusters)."""
    saved = {}
    for r in rows:
        if r.line in drop:
            saved[r.line] = r.focal
            r.focal = 'x'
    try:
        T, ivs, excl, _, _ = build(rows, dates)
        evs = risk_pairs(ivs)
        des = design(evs, ivs, T)
    finally:
        for r in rows:
            if r.line in saved:
                r.focal = saved[r.line]
    return report(des, evs, len(ivs))


def report(des, evs, niv):
    O = sum(1 for xe, mem in des if xe[0] == 1)
    E = sum(sum(n for k, n in mem if k[0] == 1) / sum(n for k, n in mem) for xe, mem in des)
    beta, _ = analysis_core(des, evs)
    dfull = prep(des, FULL)
    dates = sorted(set(e['date'] for e in evs))
    jb = [fit([dfull[k] for k, e in enumerate(evs) if e['date'] != d], 5)[0] for d in dates]
    nd = len(jb)
    mb = sum(jb) / nd
    se = math.sqrt((nd - 1) / nd * sum((b - mb) ** 2 for b in jb))
    return ('intervals=%d events=%d O=%d E_own=%.6f beta_z=%.6f HR=%.6f jackknife SE=%.6f '
            'HR CI=[%.6f, %.6f]' % (niv, len(des), O, E, beta[0], math.exp(beta[0]), se,
                                    math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)))


# ---------------------------------------------------------------- post hoc (code review of #548)
# Recipient-specific baselines: one stratum per recipient voice, and/or the voice's own
# onset count in (t - 60 s, t) as a covariate r (entered as log(1 + n)). Until 23 December
# 2026 it included t, and so counted the start that the model predicts.
def design_own(evs, ivs, T):
    out = []
    for ev in evs:
        info = T[ev['tag']]
        cc = Counter()
        xe = None
        for j, t in ev['mem']:
            iv = ivs[j]
            z, c, w = cov(info, iv['voice'], t, info['won'], info['wend'])
            o, q = cov_other(info, iv['voice'], t)
            r = cnt(info['von'].get(iv['voice'], []), t - 60 * SEC, t - 1)   # strictly before t
            key = (z, c, w, o, q, r)
            cc[key] += 1
            if j == ev['i']:
                xe = key
        out.append((xe, list(cc.items())))
    return out


def x6(key):
    z, c, w, o, q, r = key
    return (float(z), float(c), lg(w), lg(o), float(q), lg(r))


def report6(des, evs, niv):
    data = []
    for xe, mem in des:
        cc = Counter()
        for k, n in mem:
            cc[x6(k)] += n
        data.append((x6(xe), list(cc.items())))
    O = sum(1 for xe, mem in des if xe[0] == 1)
    E = sum(sum(n for k, n in mem if k[0] == 1) / sum(n for k, n in mem) for xe, mem in des)
    beta = fit(data, 6)
    dates = sorted(set(e['date'] for e in evs))
    jb = [fit([data[k] for k, e in enumerate(evs) if e['date'] != d], 6)[0] for d in dates]
    nd = len(jb)
    mb = sum(jb) / nd
    se = math.sqrt((nd - 1) / nd * sum((b - mb) ** 2 for b in jb))
    return ('intervals=%d events=%d O=%d E_own=%.6f beta_z=%.6f beta_r=%.6f HR=%.6f '
            'jackknife SE=%.6f HR CI=[%.6f, %.6f]' % (
                niv, len(des), O, E, beta[0], beta[5], math.exp(beta[0]), se,
                math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)))


def voice_events(ivs, by_voice):
    if not by_voice:
        return risk_pairs(ivs)
    for iv in ivs:
        iv['tag_frozen'] = iv['tag']
        iv['tag'] = '%s#%s' % (iv['tag'], '|'.join(iv['voice']))
    evs = risk_pairs(ivs)
    for e in evs:
        e['tag'] = ivs[e['i']]['tag_frozen']
    for iv in ivs:
        iv['tag'] = iv['tag_frozen']
    return evs


def voice_fits(rows, dates, drop, label):
    saved = {}
    for r in rows:
        if r.line in drop:
            saved[r.line] = r.focal
            r.focal = 'x'
    try:
        T, ivs, _, _, _ = build(rows, dates)
        for by_voice, own, name in ((True, False, 'voice strata'),
                                    (False, True, 'tag strata + own rate'),
                                    (True, True, 'voice strata + own rate')):
            evs = voice_events(ivs, by_voice)
            if own:
                print('POST HOC %s, %s:' % (name, label), report6(design_own(evs, ivs, T), evs, len(ivs)))
            else:
                print('POST HOC %s, %s:' % (name, label), report(design(evs, ivs, T), evs, len(ivs)))
    finally:
        for r in rows:
            if r.line in saved:
                r.focal = saved[r.line]


def near_rows(T):
    near = set()
    for tag in sorted(T):
        sig_v = sorted(r.ipi for r in T[tag]['rows']
                       if r.focal == '1' and not r.flag and r.ipi is not None)
        h = len(sig_v) // 2
        if len(sig_v) < 10:
            continue
        sig = sig_v[h] if len(sig_v) % 2 else (sig_v[h - 1] + sig_v[h]) / 2
        for r in T[tag]['rows']:
            if r.focal == '0' and r.ipi is not None and abs(r.ipi - sig) <= Fraction(1, 10):
                near.add(r.line)
    return near


def posthoc_main(D, what):
    rows, dates = read_inputs(D)
    T, ivs, excl, _, _ = build(rows, dates)   # sets duplicate flags
    if what == 'voice':
        near = near_rows(T)
        voice_fits(rows, dates, set(), 'frozen cohort')
        voice_fits(rows, dates, near, 'IPI-near rows removed (%d)' % len(near))
        return
    if what == 'ipi':
        near, rest = set(), set()
        for tag in sorted(T):
            sig_v = sorted(r.ipi for r in T[tag]['rows']
                           if r.focal == '1' and not r.flag and r.ipi is not None)
            h = len(sig_v) // 2
            sig = None
            if len(sig_v) >= 10:
                sig = sig_v[h] if len(sig_v) % 2 else (sig_v[h - 1] + sig_v[h]) / 2
            for r in T[tag]['rows']:
                if r.focal != '0':
                    continue
                if sig is not None and r.ipi is not None and abs(r.ipi - sig) <= Fraction(1, 10):
                    near.add(r.line)
                else:
                    rest.add(r.line)
        print('POST HOC IPI: near rows=%d, other rows not near=%d' % (len(near), len(rest)))
        print('  IPI-near removed:', posthoc_fit(rows, dates, near))
        print('  IPI-near alone:  ', posthoc_fit(rows, dates, rest))
    else:
        # tag x activity-cluster strata (cluster of the origin row A)
        for iv in ivs:
            iv['tag_frozen'] = iv['tag']
            iv['tag'] = '%s#%d' % (iv['tag'], iv['A'].cluster)
        evs = risk_pairs(ivs)
        for e in evs:
            e['tag'] = ivs[e['i']]['tag_frozen']
        for iv in ivs:
            iv['tag'] = iv['tag_frozen']
        des = design(evs, ivs, T)
        print('POST HOC strata tag x cluster:', report(des, evs, len(ivs)))


def main():
    for flag, what in (('--posthoc-ipi', 'ipi'), ('--posthoc-strata', 'strata'),
                       ('--posthoc-voice', 'voice')):
        if flag in sys.argv:
            posthoc_main(sys.argv[1], what)
            return
    selftests()
    global TSV_OUT
    D = sys.argv[1]
    if '--cases' in sys.argv:
        TSV_OUT = sys.argv[sys.argv.index('--cases') + 1]
    rows, dates = read_inputs(D)
    print('tag dates:')
    for t in sorted(dates):
        print('  %s %s' % (t, dates[t]))
    T, ivs, excl, dup_excl, dup_cens = build(rows, dates)
    print('flagged rows:', sum(1 for r in rows if r.flag))
    nother = sum(1 for r in rows if r.focal != '1')
    order = ['focal unknown', 'unknown end', 'duplicate flag', 'own overlap', 'origin blocked',
             'no follow-up', 'retained']
    print('exclusions:', ', '.join('%s=%d' % (k, excl[k]) for k in order),
          '| total=%d of other-voice/unknown-focal rows=%d' % (sum(excl.values()), nother))
    assert sum(excl.values()) == nother
    print('duplicate rule: excluded=%d censored=%d' % (dup_excl, dup_cens))
    nev = sum(iv['ev'] for iv in ivs)
    print('retained=%d events=%d censored=%d' % (len(ivs), nev, len(ivs) - nev))
    print('censor reasons:', dict(Counter(iv['reason'] for iv in ivs)))
    evs = risk_pairs(ivs)
    print('risk pairs:', sum(len(e['mem']) for e in evs))
    des = design(evs, ivs, T)
    O = sum(1 for xe, mem in des if xe[0] == 1)
    E_own = sum(sum(n for k, n in mem if k[0] == 1) / sum(n for k, n in mem) for xe, mem in des)
    beta, dfull = analysis_core(des, evs)
    names = ['z', 'c', 'w', 'o', 'q']
    print('O=%d E_own=%.6f' % (O, E_own))
    print('betas:', ' '.join('%s=%.6f' % (n, b) for n, b in zip(names, beta)))
    print('HR(cue)=%.6f' % math.exp(beta[0]))
    tagev = Counter(e['tag'] for e in evs)
    print('events by tag:', dict(sorted(tagev.items())))

    # TSV
    zev = {e['i']: des[k][0][0] for k, e in enumerate(evs)}
    with open(TSV_OUT or os.devnull, 'w') as f:
        f.write('tag\tvoice\torigin_line\tE_s\tfollowup_s\tevent\ttarget_line\tz_at_event\n')
        for j, iv in enumerate(ivs):
            f.write('%s\t%s\t%d\t%s\t%s\t%d\t%s\t%s\n' % (
                iv['tag'], '|'.join(iv['voice']), iv['A'].line, fstr(iv['E']), fstr(iv['fu']),
                iv['ev'], str(iv['B'].line) if iv['B'] is not None else '',
                str(zev[j]) if iv['ev'] else ''))

    gain, per, jk = heldout(des, evs)
    print('held-out gain (nats/event, all events)=%.6f' % gain)
    for d in sorted(per):
        n, g = per[d]
        print('  date %s events=%d gain=%.6f%s' % (d, n, g, ' (scored)' if n >= 10 else ''))
    jb = [jk[d][0] for d in sorted(jk)]
    nd = len(jb)
    mb = sum(jb) / nd
    se = math.sqrt((nd - 1) / nd * sum((b - mb) ** 2 for b in jb))
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    print('jackknife: dates=%d SE=%.6f HR CI=[%.6f, %.6f]' % (nd, se, lo, hi))
    evd = Counter(e['date'] for e in evs)
    mx = max(evd.values())
    dom = min(d for d, v in evd.items() if v == mx)
    bdom = jk[dom]
    print('dominant date %s (events=%d): beta_cue refit=%.6f' % (dom, mx, bdom[0]))
    domtags = Counter(e['tag'] for e in evs if e['date'] == dom)
    print('  dominant tag events:', tagev.most_common(1))

    # rotations
    other = []
    for e in evs:
        info = T[e['tag']]
        other.append([cov_other(info, ivs[j]['voice'], t) for j, t in e['mem']])
    draws = make_draws(T, R_ROT)
    G.update(evs=evs, ivs=ivs, T=T, other=other, draws=draws)
    # check zero shift reproduces observed
    G['draws'] = [{}] + draws
    b0, O0 = rot_worker(0)
    assert O0 == O and abs(b0 - beta[0]) < 1e-9
    G['draws'] = draws
    try:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(min(os.cpu_count() or 1, 16)) as pool:
            res = pool.map(rot_worker, range(R_ROT), chunksize=4)
    except Exception as ex:
        print('multiprocessing failed (%s); serial' % ex)
        res = [rot_worker(r) for r in range(R_ROT)]
    rb = [b for b, o in res]
    E_rot = sum(o for b, o in res) / len(res)
    p_up, p_lo = pvals(beta[0], rb)
    print('rotations R=%d E_rot=%.6f O/E_rot=%.6f O/E_own=%.6f' % (R_ROT, E_rot, O / E_rot, O / E_own))
    print('mean beta_rot=%.6f p_upper=%.6f p_lower=%.6f' % (sum(rb) / len(rb), p_up, p_lo))
    v = verdict(nev, O, E_rot, beta[0], R_ROT, p_up, p_lo, gain, per, bdom[0], hi)
    print('VERDICT (H_join):', v)

    # sensitivity
    print('sensitivity:')
    for zw, lab in ((SEC // 2, '0.5 s'), (2 * SEC, '2 s')):
        d2 = design(evs, ivs, T, zwin=zw, other_cache=other)
        b2 = fit(prep(d2, FULL), 5)
        O2 = sum(1 for xe, mem in d2 if xe[0] == 1)
        print('  cue window %s: beta_z=%.6f HR=%.6f O=%d' % (lab, b2[0], math.exp(b2[0]), O2))
    b3 = fit_subset(des, evs, lambda e: e['tag'] != 'sw061b')
    print('  without sw061b: beta_z=%.6f HR=%.6f events=%d' % (
        b3[0], math.exp(b3[0]), sum(1 for e in evs if e['tag'] != 'sw061b')))
    evs4 = risk_pairs(ivs, clock='start')
    d4 = design(evs4, ivs, T)
    b4 = fit(prep(d4, FULL), 5)
    print('  own clock from last start: beta_z=%.6f HR=%.6f events=%d' % (b4[0], math.exp(b4[0]), len(evs4)))
    ivs5 = []
    nsh = 0
    for iv in ivs:
        iv2 = dict(iv)
        if iv['ev']:
            wc = T[iv['tag']]['wclicks']
            if any(cnt(wc, c - MS - 1, c + MS) > 0 for c in iv['B'].clicks):
                iv2['ev'] = 0
                nsh += 1
        ivs5.append(iv2)
    evs5 = risk_pairs(ivs5)
    d5 = design(evs5, ivs5, T)
    b5 = fit(prep(d5, FULL), 5)
    O5 = sum(1 for xe, mem in d5 if xe[0] == 1)
    print('  shared-click events censored (%d): beta_z=%.6f HR=%.6f events=%d O=%d' % (
        nsh, b5[0], math.exp(b5[0]), len(evs5), O5))


if __name__ == '__main__':
    main()
