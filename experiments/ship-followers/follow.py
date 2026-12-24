"""Do sperm whales go along with the survey ship from one station to the next? Rules are in plan.md.

python3 -I follow.py schedule TABLE REPORT_DIR            days and distances only, no whale column is read
python3 -I follow.py selftest TABLE REPORT_DIR [n] [part]  made-up whales on the real schedule
python3 -I follow.py demo     TABLE REPORT_DIR none|follow whole program on made-up whales
python3 -I follow.py score    TABLE REPORT_DIR             the real whales

TABLE is station_rows.csv of T-2624 (made by its spread.py extract from the NOAA file).
REPORT_DIR holds the cruise reports 2018.pdf ... 2023.pdf and 2025.pdf. Needs numpy and pdftotext.
"""
import ast, csv, collections, datetime as dt, hashlib, math, re, subprocess, sys
import numpy as np

SHA = {'table': 'bcf5d1b9a4cb2b27f807423692d2444f2d2d8a4559322e83bd6f24409dda8083',
       2018: 'ab548ea585cf1eb1de871fea4ffc8b582c67c3adae3bc2ad1e5d1bad2054f410',
       2019: '35164442231e7199476761557941e3190aa6ac98841e0f76577a31bb31baf1d4',
       2020: '6dffefee4ef9198f6a25bfedd3febfca5489b7ea396b5c7a210bae4d8c972995',
       2021: '658e96b76c48c51330be8bfed136132d51acc547682763a2cd43a6188105cfd7',
       2022: 'f66dd0704a778b939d5bc6a773a45ed58386e33a002ce2020d1b06e56fb8e68d',
       2023: '72b0917c34a8255dfc43bfb5d43946e729f600c693d9bfeb6337ec9629fcfd98',
       2025: 'e1d124ea5d7deebc1d70f914534958ae973f9180ce09d4badc079611b004197b'}
ST = list(range(108, 75, -1))                    # 33 stations on the slope, in the usual order of visit, east first
YEARS = list(range(1998, 2024)) + [2025]
SECTION = np.array([0 if s >= 97 else 1 if s >= 89 else 2 if s >= 82 else 3 for s in ST])   # port calls lie between them
YES, LOW, KEEP = .20, .10, .10                   # decision limits, see plan.md
FAR = 220.                                       # km, longest pair used
MON = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}


# ---------- inputs ----------
def text(d, y):
    p = f'{d}/{y}.pdf'
    if hashlib.sha256(open(p, 'rb').read()).hexdigest() != SHA[y]: sys.exit(f'checksum differs: {y}.pdf')
    return subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True, check=True).stdout.replace('\f', '\n').split('\n')


def km(a, b):
    la, lo, lb, l2 = map(math.radians, (*a, *b))
    return 12742 * math.asin(math.sqrt(math.sin((la - lb) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin((lo - l2) / 2) ** 2))


def load(table, d, whales=False):
    if hashlib.sha256(open(table, 'rb').read()).hexdigest() != SHA['table']: sys.exit('checksum differs: table')
    day = np.full((len(YEARS), len(ST)), -1); S = np.zeros(day.shape); H = np.zeros(day.shape); P = collections.defaultdict(list)
    for r in csv.DictReader(open(table)):
        y, s = int(r['year']), int(r['station_number'])
        if r['country'] != 'United States' or y not in YEARS or s not in ST: continue
        a = YEARS.index(y), ST.index(s)
        day[a] = dt.date.fromisoformat(r['haul_date'][:10]).toordinal()
        p = ast.literal_eval(r['location_1']); P[s].append((float(p['latitude']), float(p['longitude'])))
        if whales and r['mammal_sighting'] == 'S':
            S[a] = 1
            if r['depredation_flag'] == '1': H[a] = 1
    for y in YEARS:
        if y < 2018: continue
        L = text(d, y); on = False; k = YEARS.index(y)
        for l in L:
            if 'Set information by station' in l and '...' not in l: on = 'Appendix' not in l
            elif re.match(r'\s*(Appendix )?Table', l) and 'Cont' not in l: on = False
            m = on and re.match(r'\s*(\d{1,4})\*{0,3}\s+(\d+)\s+(\d\d?-[A-Z][a-z]{2}|\d\d?/\d\d?)\s', l)
            if m and int(m[1]) in ST:
                a = m[3]; t = dt.date(y, MON[a.split('-')[1]], int(a.split('-')[0])) if '-' in a else dt.date(y, *map(int, a.split('/')))
                i = ST.index(int(m[1])); day[k, i] = t.toordinal() if day[k, i] < 0 else min(day[k, i], t.toordinal())
        if whales:
            i = max(q for q, l in enumerate(L) if re.match(r'\s*Table \d+\. -- Stations that had sperm whale', l)); seen = False
            for l in L[i + 1:]:
                if seen and re.match(r'\s*(Table \d+\.? --|Appendix)', l): break
                m = re.match(r'^\s*(\d{1,3})\s+(Aleutian Islands|Bering Sea|Western Gulf|Central Gulf|West Yakutat|East Yakutat).*?(Yes|No)\s*$', l)
                if m:
                    seen = True
                    if int(m[1]) in ST: S[k, ST.index(int(m[1]))] = 1; H[k, ST.index(int(m[1]))] = m[3] == 'Yes'
    pos = {s: (float(np.median([a for a, _ in v])), float(np.median([b for _, b in v]))) for s, v in P.items()}
    if (S[day < 0] > 0).any(): sys.exit('whales at a station without a date')
    return day, S, H, pos


# ---------- measure ----------
class Survey:
    def __init__(self, day, pos):
        self.day, self.ok = day, day > 0
        self.step = np.array([km(pos[a], pos[b]) for a, b in zip(ST, ST[1:])]); self.x = np.r_[0, np.cumsum(self.step)]
        D = np.abs(self.x[:, None] - self.x[None])
        self.i, self.j = map(np.array, zip(*[(i, j) for i in range(len(ST)) for j in range(i + 1, len(ST)) if D[i, j] < FAR]))
        self.d = D[self.i, self.j]; self.gap = np.abs(day[:, self.j] - day[:, self.i]).astype(float)
        self.v = self.ok[:, self.i] & self.ok[:, self.j]
        self.order = [[int(i) for i in np.argsort(day[k], kind='stable') if self.ok[k, i]] for k in range(len(day))]
        self.near = self.j == self.i + 1                                  # next to each other along the slope
        self.full = self.solver(self.v)

    def solver(self, v):
        c = [np.ones_like(self.gap), np.broadcast_to(np.exp(-self.d / 40), self.gap.shape),
             np.broadcast_to(np.exp(-self.d / 120), self.gap.shape), .5 ** np.minimum(self.gap, 60)]
        return v, np.linalg.pinv(np.stack([q[v] for q in c], 1))[3] * .5

    def products(self, S):
        """product of the two surprises of each pair of stations in one year"""
        s, y, t = S.sum(0), S.sum(1), max(S.sum(), 1)
        p = np.clip(np.outer(y, s) / t, 0, .95); r = (S - p) / np.sqrt(np.maximum(p * (1 - p), .03)) * self.ok
        return r[:, self.i] * r[:, self.j]

    def link(self, S, fit=None):
        v, w = fit or self.full
        return float(w @ self.products(S)[v])

    def simple(self, S):
        z = self.products(S); a = self.v & self.near
        return tuple(float(z[a & m].mean()) for m in (self.gap == 1, self.gap == 2, self.gap >= 3))

    def drops(self):
        """solvers without one year, without one section of the coast"""
        if not hasattr(self, '_d'):
            Y = []; C = []
            for k in range(len(self.day)):
                v = self.v.copy(); v[k] = False; Y.append(self.solver(v))
            for c in range(4): C.append(self.solver(self.v & (SECTION[self.i] != c) & (SECTION[self.j] != c)))
            self._d = Y, C, self.solver(self.v & (SECTION[self.i] == SECTION[self.j]))
        return self._d

    def verdict(self, S):
        b = self.link(S); Y, C, inside = self.drops()
        y = [self.link(S, f) for f in Y]; c = [self.link(S, f) for f in C]; e = self.link(S, inside)
        name = 'YES' if b >= YES and min(y) > KEEP and min(c) > 0 else 'NO' if b < LOW else 'UNDECIDED'
        return name, b, y, c, e


# ---------- made-up whales ----------
def Phi(z): return .5 * (1 + math.erf(z / 2 ** .5))


class Sea:
    """Whales roam round their own centre on a line along the slope. The real schedule. From the real survey only two
    margins: how many years each station had whales, and how many stations each year."""
    def __init__(self, V, S, rng):
        self.V, self.R = V, rng; self.share = S.sum() / V.ok.sum()
        self.lam = -np.log(1 - np.clip(S.sum(0) / V.ok.sum(0), .03, .95)); self.yf = S.sum(1) / V.ok.sum(1); self.yf = self.yf / self.yf.mean()
        self.grid = np.arange(-200, V.x[-1] + 200, 5.); self.dens = np.interp(self.grid, V.x, self.lam)

    def year(self, k, scale, f=0, who=1., port=1., roam=60, days=5, reach=15, group=1, observer=0, spell=0, habit=0, blocks=None):
        R, V = self.R, self.V; dens = self.dens
        if blocks is not None:
            dens = dens * np.exp(R.normal(0, 1, len(blocks) + 1))[np.searchsorted(blocks, self.grid)] / math.exp(.5)
        n = R.poisson(dens.sum() * 5 / (2 * reach) * self.yf[k] * scale / group); c = np.repeat(R.choice(self.grid, n, p=dens / dens.sum()), group)
        n = len(c); c = c + (R.normal(0, 10, n) if group > 1 else 0)
        dev = R.normal(0, roam, n); w = np.zeros(n, bool); goes = R.random(n) < who; a = math.exp(-1 / days)
        obs = R.normal(0, 1, 40); wx = R.normal(); lg = 0; pv = None; out = {}
        for i in V.order[k]:
            if pv is not None:
                g = int(V.day[k, i] - V.day[k, pv]); w &= goes & (R.random(n) < f ** g * (port if g > 3 else 1))
                r = a ** g; dev = dev * r + R.normal(0, roam * math.sqrt(1 - r * r), n)
                wx = wx * math.exp(-g / 2) + R.normal(0, math.sqrt(1 - math.exp(-g))); lg += SECTION[pv] != SECTION[i]
            at = w | (np.abs(c + dev - V.x[i]) < reach); c = np.where(w, V.x[i], c); dev = np.where(w, 0, dev); w = at
            see = at.any()
            if observer: see = see and R.random() < Phi(1 + observer * obs[lg])
            if spell: see = see and R.random() < Phi(1 + spell * wx)
            if habit and pv is not None and out[pv] and g == 1: see = see or R.random() < habit
            out[i] = see; pv = i
        return out

    def survey(self, scale, **w):
        S = np.zeros(self.V.day.shape)
        for k in range(len(S)):
            for i, q in self.year(k, scale, **w).items(): S[k, i] = q
        return S

    def tune(self, **w):
        s = 1.
        for _ in range(12):
            m = np.mean([self.survey(s, **w).sum() for _ in range(6)]) / self.V.ok.sum()
            s *= (math.log(1 - self.share) / math.log(1 - m)) ** .8
        return s


def worlds(V):
    ports = V.x[[ST.index(97), ST.index(89), ST.index(82)]] + 20
    return [[('roam 60 km', {}), ('stay within 25 km', dict(roam=25)), ('groups of 3', dict(group=3)), ('groups of 6', dict(group=6)),
             ('groups of 6, roam 100 km in 10 days', dict(group=6, roam=100, days=10)), ('groups of 6, 100 km in 3 days', dict(group=6, roam=100, days=3)),
             ('good and bad blocks, five borders anywhere', dict(blocks='random')),
             ('ARTEFACT blocks end at the ports', dict(blocks=ports)), ('ARTEFACT eager and slack observers', dict(observer=1.)),
             ('ARTEFACT spells of 2 days', dict(spell=1.)),
             ('ARTEFACT strong spells of 2 days', dict(spell=2.)), ('ARTEFACT yes written after a yes, 1 in 5', dict(habit=.2))],
            [('follow: 40% of whales, .9 a day', dict(f=.9, who=.4)), ('follow: 40%, .9, lost in port', dict(f=.9, who=.4, port=0)),
             ('follow: 30%, .9, lost in port', dict(f=.9, who=.3, port=0)), ('the same, groups of 3', dict(f=.9, who=.3, port=0, group=3)),
             ('follow: 20%, .9, lost in port', dict(f=.9, who=.2, port=0)), ('follow: all, .5 a day', dict(f=.5)),
             ('follow: all, .4 a day', dict(f=.4)), ('follow: all, .3 a day', dict(f=.3)), ('follow: all, .2 a day', dict(f=.2))]]


def selftest(V, S, n, part):
    print('made-up whales'.ljust(44), 'share  z:1d   2d  3d+   link   sd  q95 | yes  no  undecided | within sections')
    for nm, w in worlds(V)[part]:
        R = np.random.default_rng(abs(hash_(nm))); sea = Sea(V, S, R); rnd = w.get('blocks') is not None and isinstance(w['blocks'], str)
        pick = lambda: dict(w, blocks=np.sort(R.uniform(0, V.x[-1], 5))) if rnd else w
        s = sea.tune(**pick()); q = []; e = []; c = collections.Counter(); m = []; t = []
        for _ in range(n):
            X = sea.survey(s, **pick()); a = V.verdict(X); q.append(a[1]); e.append(a[4]); c[a[0]] += 1; m.append(X.sum() / V.ok.sum()); t.append(V.simple(X))
        t = np.mean(t, 0)
        print(f"{nm:44s} {np.mean(m):.2f} {t[0]:5.2f} {t[1]:5.2f} {t[2]:5.2f}  {np.mean(q):5.2f} {np.std(q):.2f} {np.quantile(q, .95):.2f} | "
              f"{c['YES'] / n:.3f} {c['NO'] / n:.3f} {c['UNDECIDED'] / n:.3f} | {np.mean(e):5.2f} sd {np.std(e):.2f}", flush=True)


def hash_(s): return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16)


def schedule(V):
    print('years', len(YEARS), 'stations', len(ST), 'station-days', int(V.ok.sum()), 'missing', [(YEARS[k], ST[i]) for k, i in zip(*np.where(~V.ok))])
    print('all pairs of stations in one year, less than', int(FAR), 'km apart:', int(V.v.sum()))
    a = V.v & V.near
    print('neighbours along the slope, pair-years by days between:', {k: int((a & m).sum()) for k, m in (('1', V.gap == 1), ('2', V.gap == 2), ('3', V.gap == 3), ('4-6', (V.gap > 3) & (V.gap < 7)), ('7+', V.gap > 6))})
    print('west after east', sum(int((V.day[k, i + 1] > V.day[k, i])) for k in range(len(YEARS)) for i in range(len(ST) - 1) if V.ok[k, i] and V.ok[k, i + 1]),
          'east after west', sum(int((V.day[k, i + 1] < V.day[k, i])) for k in range(len(YEARS)) for i in range(len(ST) - 1) if V.ok[k, i] and V.ok[k, i + 1]),
          'of these in 2025', sum(int((V.day[-1, i + 1] < V.day[-1, i])) for i in range(len(ST) - 1) if V.ok[-1, i] and V.ok[-1, i + 1]))
    print('pair      km  days between (years)')
    for q in np.where(V.near)[0]:
        g = collections.Counter(int(x) for x in V.gap[V.v[:, q], q]); print(f"{ST[V.i[q]]}-{ST[V.j[q]]:<4d} {V.d[q]:4.0f} ", ', '.join(f'{k}: {n}' for k, n in sorted(g.items())))


def show(V, S):
    name, b, y, c, e = V.verdict(S); z = V.simple(S); k = V.v & V.near
    print('station-days', int(V.ok.sum()), 'with whales', int(S.sum()), f'({S.sum() / V.ok.sum():.2f})')
    print(f'mean product of surprises, neighbours: 1 day apart {z[0]:.3f}, 2 days {z[1]:.3f}, 3 or more {z[2]:.3f}')
    print(f'day link {b:.3f}  (yes from {YES}, no below {LOW})')
    print(f'without one year: {min(y):.3f} (without {YEARS[int(np.argmin(y))]}) to {max(y):.3f} (without {YEARS[int(np.argmax(y))]})')
    print('without one section, east to west:', ' '.join(f'{q:.3f}' for q in c)); print(f'only pairs inside a section {e:.3f}')
    A = S[:, V.i]; B = S[:, V.j]
    for nm, m in (('1 day', V.gap == 1), ('2 days', V.gap == 2), ('3 or more', V.gap >= 3)):
        f = k & m; a1 = f & (A == 1); a0 = f & (A == 0)
        print(f'neighbours {nm:9s} pairs {int(f.sum()):4d}: whales at the western one after whales at the eastern one {int(B[a1].sum())} of {int(a1.sum())} ({B[a1].mean():.2f}), after none {int(B[a0].sum())} of {int(a0.sum())} ({B[a0].mean():.2f})')
    P = V.products(S); print('neighbour pair, days between most often, mean product')
    print('  '.join(f"{ST[V.i[q]]}-{ST[V.j[q]]}:{int(np.median(V.gap[V.v[:, q], q]))}d {P[V.v[:, q], q].mean():.2f}" for q in np.where(V.near)[0]))
    print('VERDICT:', name)


if __name__ == '__main__':
    mode, table, d = sys.argv[1:4]
    day, S, H, pos = load(table, d, mode != 'schedule'); V = Survey(day, pos)
    if mode == 'schedule': schedule(V)
    elif mode == 'selftest': selftest(V, S, int(sys.argv[4]) if len(sys.argv) > 4 else 400, int(sys.argv[5]) if len(sys.argv) > 5 else 0)
    elif mode == 'demo':
        sea = Sea(V, S, np.random.default_rng(5)); w = dict(f=.9, who=.4, port=0) if sys.argv[4] == 'follow' else {}
        show(V, sea.survey(sea.tune(**w), **w))
    elif mode == 'score':
        show(V, S); b = V.verdict(H)
        print(f'check, only stations with damaged fish ({int(H.sum())}): day link {b[1]:.3f}, inside sections {b[4]:.3f}')
