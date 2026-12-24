"""Did taking fish from longlines spread outward from one place? Rules are in plan.md.

python3 -I spread.py extract station_rows.csv < Longline_Sablefish_Survey_ID_17218.csv
python3 -I spread.py selftest S1.docx station_rows.csv REPORT_DIR [worlds] [seed]
python3 -I spread.py demo     S1.docx station_rows.csv REPORT_DIR fixed|spread   (whole program on made-up whales)
python3 -I spread.py score    S1.docx station_rows.csv REPORT_DIR

Standard library only. REPORT_DIR holds 2017.pdf ... 2023.pdf and 2025.pdf; pdftotext must be installed.
"""
import collections, csv, hashlib, io, math, random, re, subprocess, sys, xml.etree.ElementTree as ET, zipfile

GULF = list(range(62, 109)) + list(range(120, 140)) + [142, 143, 144, 145, 148, 149]  # 73 stations
COMMON = set(GULF) - set(range(122, 128))                                            # sampled every year to 2023
YEARS = list(range(1998, 2024))
CUT, SHUFFLES, CAP = .015, 1999, 200000
T05 = {3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201}
SHA = {'S1.docx': '590148d46f8db71d9f00dbd086a994abbb7800772e43e282cb06c84bdbfc4128',
       'station_rows.csv': 'bcf5d1b9a4cb2b27f807423692d2444f2d2d8a4559322e83bd6f24409dda8083',
       '2017.pdf': '0c080c77c138c61fceeb9480f7f9f9536e4753b92cbc8fcabe9eb02f31c6fc7c',
       '2018.pdf': 'ab548ea585cf1eb1de871fea4ffc8b582c67c3adae3bc2ad1e5d1bad2054f410',
       '2019.pdf': '35164442231e7199476761557941e3190aa6ac98841e0f76577a31bb31baf1d4',
       '2020.pdf': '6dffefee4ef9198f6a25bfedd3febfca5489b7ea396b5c7a210bae4d8c972995',
       '2021.pdf': '658e96b76c48c51330be8bfed136132d51acc547682763a2cd43a6188105cfd7',
       '2022.pdf': 'f66dd0704a778b939d5bc6a773a45ed58386e33a002ce2020d1b06e56fb8e68d',
       '2023.pdf': '72b0917c34a8255dfc43bfb5d43946e729f600c693d9bfeb6337ec9629fcfd98',
       '2025.pdf': 'e1d124ea5d7deebc1d70f914534958ae973f9180ce09d4badc079611b004197b'}
mean = lambda v: sum(v) / len(v)


# ---------- inputs ----------
def extract(out):
    """Keep one row per distinct station-level record of the 853 MB NOAA file read from stdin."""
    md5 = hashlib.md5()

    class Tap(io.RawIOBase):
        def readable(self): return True
        def readinto(self, b):
            d = sys.stdin.buffer.read(len(b)); b[:len(d)] = d; md5.update(d); return len(d)
    rd = csv.reader(io.TextIOWrapper(io.BufferedReader(Tap(), 1 << 20), encoding='utf-8', newline=''))
    head = next(rd)
    keep = ['cruise_number', 'vessel_number', 'station_number', 'country', 'year', 'haul_date', 'station_type',
            'council_sablefish_management_area', 'geographic_area_name', 'depredation_flag', 'haul', 'rpn_filter',
            'mammal_sighting', 'location_1']
    ix = [head.index(k) for k in keep]
    rows = collections.Counter(tuple(r[i] for i in ix) for r in rd)
    with open(out, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(keep + ['rows'])
        for k in sorted(rows): w.writerow(k + (rows[k],))
    print('source md5', md5.hexdigest(), 'expected af2bdb90e49fc665c1508f038d5bea6c')


def check(path, name):
    if hashlib.sha256(open(path, 'rb').read()).hexdigest() != SHA[name]: sys.exit('checksum differs: ' + name)


def supplement(path):
    W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    body = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml'))[0]
    tab = [[[''.join(x.text or '' for x in c.iter(W + 't')) for c in r.findall(W + 'tc')] for r in t.findall(W + 'tr')]
           for t in body if t.tag == W + 'tbl']
    pos = {int(r[2]): (float(r[3]), float(r[4])) for r in tab[0][1:]}
    hits = {int(r[0]): {int(q) for q in re.findall(r'\d+', re.sub(r'\(\d+\)', '', r[1]))} for r in tab[1]}
    return pos, hits


def report(path):
    text = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True).stdout
    L = text.replace('\f', '\n').split('\n')
    i = max(k for k, l in enumerate(L) if re.match(r'\s*Table \d+\. -- Stations that had sperm whale', l))
    present, hit = set(), set()
    for l in L[i + 1:]:
        if present and re.match(r'\s*(Table \d+\.? --|Appendix)', l): break
        m = re.match(r'^\s*(\d{1,3})\s+(Aleutian Islands|Bering Sea|Western Gulf of Alaska|Central Gulf of Alaska|'
                     r'West Yakutat|East Yakutat/ ?Southeast)\s+(?:(Yes|No)\s+)?(Yes|No)\s*$', l)
        if m:
            present.add(int(m[1]))
            if m[4] == 'Yes': hit.add(int(m[1]))
    return present, hit


def load(a):
    check(a[0], 'S1.docx'); check(a[1], 'station_rows.csv')
    pos, s2 = supplement(a[0])
    present, flag = collections.defaultdict(set), collections.defaultdict(set)
    for r in csv.DictReader(open(a[1])):
        y, s = int(r['year']), int(r['station_number'])
        if r['country'] != 'United States' or y < 1998: continue
        if r['mammal_sighting'] == 'S': present[y].add(s)
        if r['depredation_flag'] == '1': flag[y].add(s)
    rep = {}
    for y in (2017, 2018, 2019, 2020, 2021, 2022, 2023, 2025):
        check(f'{a[2]}/{y}.pdf', f'{y}.pdf'); rep[y] = report(f'{a[2]}/{y}.pdf')
        if y > 2017: present[y], flag[y] = rep[y][0], rep[y][1]
    return pos, s2, present, flag, rep


# ---------- measures ----------
def km(a, b):
    la, lo, lb, l2 = map(math.radians, (*a, *b))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la - lb) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin((lo - l2) / 2) ** 2))


class Map:
    def __init__(self, pos):
        self.pos = {s: pos[s] for s in GULF}; self.memo = {}
        self.coast = sorted(GULF, key=lambda s: pos[s][1]); self.rank = {s: i for i, s in enumerate(self.coast)}

    def away(self, first):
        """Distance of every station from the midpoint of the first year's stations."""
        k = tuple(sorted(first))
        if k not in self.memo:
            c = (mean([self.pos[s][0] for s in k]), mean([self.pos[s][1] for s in k]))
            if len(self.memo) > 5000: self.memo.clear()
            self.memo[k] = {s: km(self.pos[s], c) for s in GULF}
        return self.memo[k]


def line(x, y):
    mx, my = mean(x), mean(y); sx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sx
    sst = sum((c - my) ** 2 for c in y); sse = max(sst - b * b * sx, 1e-9)
    return b, (1 - sse / sst if sst else 0), b / math.sqrt(sse / (len(x) - 2) / sx), my - b * mx


def published(M, H, new=True):
    """The 2014 test: distance of the year's farthest new station from the first year's midpoint, against year."""
    d = M.away(H[0]); seen = set(); x, y = [], []
    for t, h in enumerate(H):
        n = [d[s] for s in h if not (new and s in seen)]; seen |= set(h)
        if n: x.append(t); y.append(max(n))
    if len(x) < 5: return 0, 0, False, len(x), 0, y
    b, r2, t, a = line(x, y)
    return b, r2, b > 0 and abs(t) > T05.get(len(x) - 2, 2.2), len(x), a, y


def yearly(M, H, ref=0):
    d = M.away(H[ref]); return [mean(v) if (v := [d[s] for s in h if s in COMMON]) else None for h in H]


def later_minus_early(m):
    """Mean of 2011-2023 minus mean of 1999-2004; m starts with 1998, which defines the centre and is not used."""
    e = [v for v in m[1:7] if v is not None]; l = [v for v in m[13:26] if v is not None]
    return mean(l) - mean(e)


def other(m):
    n = [(t, v) for t, v in enumerate(m) if t and v is not None]
    return {'2011-2023 minus 1999-2010': mean([v for t, v in n if t > 12]) - mean([v for t, v in n if t <= 12]),
            'slope over 1999-2023, km a year': line(*zip(*n))[0]}


def shuffled(M, H, R, stat, need=SHUFFLES, cap=CAP, alike=True, new=True):
    """Orders of the same yearly sets; with alike, only orders whose first 13 years pass the 2014 test."""
    out = []; tried = 0
    while len(out) < need and tried < cap:
        tried += 1; h = R.sample(H, len(H))
        if alike and not published(M, h[:13], new)[2]: continue
        out.append(stat(h))
    return out, tried


def p_of(real, null): return (1 + sum(v >= real for v in null)) / (len(null) + 1)


# ---------- made-up whales ----------
class Worlds:
    """Uses the real table only blind to order: hits per station over all years, hits per year, clumping."""
    def __init__(self, M, H, R):
        self.M, self.R, self.N = M, R, [len(h) for h in H]; self.c = collections.Counter(s for h in H for s in h)
        self.D = {s: km(M.pos[s], (59.2, -143.8)) for s in GULF}

    def weight(self, open_=None):
        O = self.M.coast; w = {}
        for i, s in enumerate(O):
            nb = O[max(0, i - 2):i + 3]; e = 1
            if open_: e = sum(n * open_(s, t) for t, n in enumerate(self.N)) / sum(self.N)
            w[s] = (self.c[s] + .15 * mean([self.c[q] for q in nb]) + .02) / max(e, .15)
        return w

    def year(self, q, n, clump=1.3):
        q = dict(q); out = []; O = self.M.coast
        while len(out) < n:
            i = self.M.rank[self.R.choices(list(q), q.values())[0]]; L = 1
            while self.R.random() < 1 - 1 / clump: L += 1
            for s in O[i:i + L]:
                if s in q and len(out) < n: out.append(s); del q[s]
        return out

    def fixed(self, clump=1.3):
        w = self.weight(); return [self.year(w, n, clump) for n in self.N]

    def wander(self, keep, size=.7):
        w = self.weight(); O = self.M.coast; z = [0] * len(O); out = []
        for n in self.N:
            a = 0; f = []
            for _ in O: a += self.R.gauss(0, 1); f.append(a)
            m = mean(f); sd = mean([(x - m) ** 2 for x in f]) ** .5
            z = [keep * u + math.sqrt(1 - keep * keep) * (x - m) / sd for u, x in zip(z, f)]
            out.append(self.year({s: w[s] * math.exp(size * u) + 1e-12 for s, u in zip(O, z)}, n))
        return out

    def spread(self, speed, start, soft):
        o = lambda s, t: 1 / (1 + math.exp(max(-50, min(50, (self.D[s] - start - speed * t) / soft))))
        w = self.weight(o); return [self.year({s: w[s] * o(s, t) + 1e-12 for s in GULF}, n) for t, n in enumerate(self.N)]


def selftest(M, H, n, seed):
    R = random.Random(seed); W = Worlds(M, H, R)
    print('worlds per line', n, 'seed', seed, '; real table used blind to the order of years')
    main = lambda h: later_minus_early(yearly(M, h))
    makers = [('no spread: fixed map', W.fixed), ('no spread: fixed map, more clumped', lambda: W.fixed(2)),
              ('no spread: map wanders, forgets at once', lambda: W.wander(0)),
              ('no spread: map wanders, keeps 0.6 a year', lambda: W.wander(.6)),
              ('no spread: map wanders, keeps 0.85 a year', lambda: W.wander(.85))] + \
             [(f'spread {v} km a year from {a} km, edge {e} km', lambda v=v, a=a, e=e: W.spread(v, a, e))
              for v, a, e in ((60, 150, 60), (81.3, 150, 60), (81.3, 150, 120), (120, 100, 60))]
    for name, mk in makers:
        got = []; tried = 0
        while len(got) < n and tried < 400 * n:
            tried += 1; h = mk(); b = published(M, h[:13])
            if not b[2]: continue
            v = main(h); null, _ = shuffled(M, h, R, main, 299, 12000)
            back = yearly(M, h, 25)
            mir = lambda q: mean([x for x in q[1:13] if x is not None]) - mean([x for x in q[13:25] if x is not None])
            nb = [mir(R.sample(back[:25], 25)) for _ in range(199)]
            got.append((b[0], v, p_of(v, null), p_of(mir(back), nb)))
        k = len(got); q = sorted(g[1] for g in got)
        print(f'{name}: 2014 result in {k / tried:.3f}, its slope median {sorted(g[0] for g in got)[k // 2]:.0f}; given it, '
              f'later minus early p10 {q[k // 10]:.0f} median {q[k // 2]:.0f} p90 {q[9 * k // 10]:.0f} km; '
              f'p <= .05/.015/.01: {"/".join("%.3f" % (sum(g[2] <= c for g in got) / k) for c in (.05, .015, .01))}; '
              f'yes: {sum(g[2] <= CUT and g[3] > .05 for g in got) / k:.3f}', flush=True)


def demo(data, kind):
    pos, _, present, flag, rep = data; M = Map(pos); R = random.Random(77); H = [sorted(flag[y] & present[y] & set(GULF)) for y in YEARS]
    W = Worlds(M, H, R); mk = W.fixed if kind == 'fixed' else lambda: W.spread(81.3, 150, 60); h = mk()
    while not published(M, h[:13])[2]: h = mk()
    f = {y: set(v) for y, v in zip(YEARS, h)}; f[2025] = set(R.sample(sorted(COMMON), 6))
    pr = {y: f[y] | set(R.sample(sorted(COMMON), 6)) for y in f}
    print('MADE-UP WHALES,', kind); score(pos, {y: f[y] for y in range(1998, 2011)}, pr, f, {2017: (pr[2017], f[2017])})


def score(pos, s2, present, flag, rep):
    M = Map(pos); R = random.Random(20261224); G = set(GULF)
    hits = {y: sorted(flag[y] & present[y] & G) for y in YEARS + [2025]}
    H = [hits[y] for y in YEARS]; S2 = [sorted(s2[y] & G) for y in range(1998, 2011)]
    print('1. THE 2014 TEST AGAIN (paper: slope 81.3 km a year, r2 0.55, p 0.003)')
    for name, h in (('supplement', S2), ('NOAA archive', H[:13])):
        for new in (True, False):
            b, r2, ok, n, a, y = published(M, h, new)
            print(f'  {name}, {"stations not hit before" if new else "farthest hit of each year"}: slope {b:.1f}, r2 {r2:.2f}, '
                  f'years {n}, passes {ok}; km {[round(v) for v in y]}')
    print('  backwards from 2010:', [round(v, 2) for v in published(M, S2[::-1])[:3]])
    b0 = published(M, S2)[0]; null, _ = shuffled(M, S2, R, lambda h: (published(M, h)[0], published(M, h)[2]), 9999, alike=False)
    print(f'  shuffled years: {mean([v[1] for v in null]):.3f} pass the 2014 test; slope as large in {p_of(b0, [v[0] for v in null]):.4f}')
    m = yearly(M, S2); x = list(range(12)); s = line(x, m[1:])[0]
    print(f'  all hits, 1999-2010: mean distance slope {s:.1f} km a year, shuffled years p = '
          f'{p_of(s, [line(x, R.sample(m[1:], 12))[0] for _ in range(9999)]):.4f}')

    print('2. MAIN TEST'); m = yearly(M, H)
    for y, h, v in zip(YEARS, H, m): print(f'  {y}: {len(h):2d} stations, mean distance {v:.0f} km' if v is not None else f'  {y}: none')
    e, mid, l = ([v for v in m[a:b] if v is not None] for a, b in ((1, 7), (7, 13), (13, 26)))
    print(f'  mean of years: 1999-2004 {mean(e):.0f}, 2005-2010 {mean(mid):.0f}, 2011-2023 {mean(l):.0f} km')
    alike = published(M, H[:13])[2]; print('  the first 13 years pass the 2014 test:', alike)

    def main(h, name, al=alike, need=SHUFFLES):
        f = lambda q: later_minus_early(yearly(M, q)); v = f(h); null, tried = shuffled(M, h, R, f, need, alike=al)
        print(f'  {name}: later minus early {v:.0f} km; shuffled median {sorted(null)[len(null) // 2]:.0f}, '
              f'95th {sorted(null)[int(.95 * len(null))]:.0f}; p = {p_of(v, null):.4f} ({len(null)} orders of {tried})')
        return v, p_of(v, null)
    v, p = main(H, 'main')
    for k in other(m):
        null, _ = shuffled(M, H, R, lambda q: other(yearly(M, q))[k], alike=alike); print(f'  {k}: {other(m)[k]:.1f}, p = {p_of(other(m)[k], null):.4f}')
    back = yearly(M, H, 25); mir = lambda q: mean([x for x in q[1:13] if x is not None]) - mean([x for x in q[13:25] if x is not None])
    pm = p_of(mir(back), [mir(R.sample(back[:25], 25)) for _ in range(9999)])
    print(f'  mirror, centre of 2023, earlier minus later years: {mir(back):.0f} km, p = {pm:.4f}')

    print('3. HOW MUCH SPREAD WOULD GIVE'); W = Worlds(M, H, random.Random(5)); q = []
    while len(q) < 400:
        h = W.spread(81.3, 150, 60)
        if published(M, h[:13])[2]: q.append(later_minus_early(yearly(M, h)))
    q.sort(); print(f'  given a pass in 2014: 10th percentile {q[40]:.0f}, median {q[200]:.0f} km; below the real value: {mean([z < v for z in q]):.3f}')
    print('VERDICT:', 'THE OUTWARD SHIFT LASTS' if p <= CUT and pm > .05 else 'WANDERING MAP' if p <= CUT else
          'NO LASTING SHIFT' if v < q[40] else 'UNDECIDED')

    print('4. PLANNED CHECKS')
    main(S2 + H[13:], 'supplement for 1998-2010')
    main([sorted(flag[y] & G) for y in YEARS], 'damage flag alone')
    main([rep[2017][1] & G if y == 2017 else hits[y] for y in YEARS], '2017 from the report')
    f = lambda q: mean([v for v in yearly(M, q)[13:19] if v is not None]) - mean([v for v in yearly(M, q)[1:7] if v is not None])
    h16 = H[:19]; null, _ = shuffled(M, h16, R, f, alike=alike); print(f'  2011-2016 only: {f(h16):.0f} km, p = {p_of(f(h16), null):.4f}')
    seen = set().union(*H[:13]); d = M.away(H[0]); a = published(M, S2)
    for y in YEARS[13:]:
        n = [s for s in hits[y] if s not in seen]; seen |= set(hits[y])
        print(f'  {y}: line of 2014 says {a[4] + a[0] * (y - 1998):.0f} km; farthest new station {max((d[s] for s in n), default=0):.0f} km ({len(n)} new)')
    print('  outside the Gulf (stations 1-61):', {y: len(flag[y] - G) for y in YEARS if flag[y] - G})
    print('  2025, 49 stations only:', len(hits[2025]), 'hits, mean distance', round(mean([d[s] for s in hits[2025]])))

    print('5. WHALES PRESENT, WITH OR WITHOUT DAMAGE'); P = [sorted(present[y] & G) for y in YEARS]
    print('  1998: present at', len(P[0]), 'stations; km from the 2014 centre', sorted(round(d[s]) for s in P[0]))
    pm_ = [mean([d[s] for s in h if s in COMMON]) for h in P]; v = later_minus_early(pm_)
    print(f'  same centre: 1999-2004 {mean(pm_[1:7]):.0f}, 2005-2010 {mean(pm_[7:13]):.0f}, 2011-2023 {mean(pm_[13:]):.0f} km; later minus early {v:.0f}, '
          f'p = {p_of(v, [later_minus_early([None] + R.sample(pm_[1:], 25)) for _ in range(9999)]):.4f}')
    mid_d = sorted(d[s] for h in P for s in h if s in COMMON); mid_d = mid_d[len(mid_d) // 2]

    def share(ys, far):
        k = [(s in hits[y]) for y in ys for s in present[y] & COMMON if (d[s] > mid_d) == far]; return sum(k), len(k)
    print(f'  stations with whales that had damage, near or far of {mid_d:.0f} km')
    for nm, ys in (('1999-2004', range(1999, 2005)), ('2005-2010', range(2005, 2011)), ('2011-2023', range(2011, 2024))):
        print(f'   {nm}: near %d of %d, far %d of %d' % (*share(ys, False), *share(ys, True)))

    def did(order):
        r = lambda ys, far: (lambda a: a[0] / max(1, a[1]))(share(ys, far)); return (r(order[12:], True) - r(order[:6], True)) - (r(order[12:], False) - r(order[:6], False))
    ys = YEARS[1:]; v = did(ys[:6] + ys[6:]); print(f'  rise far minus rise near, late against early: {v:+.2f}, shuffled years p = {p_of(v, [did(R.sample(ys, 25)) for _ in range(1999)]):.4f}')


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'extract': extract(sys.argv[2])
    else:
        data = load(sys.argv[2:5])
        if sys.argv[1] == 'score': score(*data)
        elif sys.argv[1] == 'demo': demo(data, sys.argv[5])
        else:
            M = Map(data[0]); H = [sorted(data[3][y] & data[2][y] & set(GULF)) for y in YEARS]
            selftest(M, H, int((sys.argv[5:] or ['100'])[0]), int((sys.argv[6:] or ['1'])[0]))
