"""Fresh reviewer's recount, written from plan.md (not from spread.py or check.py).
python3 -I review.py S1.docx station_rows.csv REPORT_DIR [kept shuffles] [seed]     about three minutes"""
import collections, csv, math, random, re, subprocess, sys, zipfile
S1, ROWS, REP = sys.argv[1:4]; KEEP = int((sys.argv[4:] or [20000])[0]); R = random.Random(int((sys.argv[5:] or [2624])[0]))
YEARS = range(1998, 2024); GULF = {*range(62, 109), *range(120, 140), *range(142, 146), 148, 149}; COMMON = GULF - set(range(122, 128))
avg = lambda v: sum(v) / len(v)

# --- inputs
xml = zipfile.ZipFile(S1).read('word/document.xml').decode()
rows = [[''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', c)) for c in re.findall(r'<w:tc[ >].*?</w:tc>', r, re.S)] for r in re.findall(r'<w:tr[ >].*?</w:tr>', xml, re.S)]
POS = {int(r[2]): (float(r[3]), float(r[4])) for r in rows if len(r) == 6 and r[2].strip().isdigit()}
seen_, dam_, fished = (collections.defaultdict(set) for _ in range(3))
for r in csv.DictReader(open(ROWS)):
    if r['country'] != 'United States' or not 1998 <= int(r['year']) <= 2017: continue
    y, s = int(r['year']), int(r['station_number']); fished[y].add(s)
    if r['mammal_sighting'] == 'S': seen_[y].add(s)
    if r['depredation_flag'] == '1': dam_[y].add(s)
for y in range(2018, 2024):
    t = subprocess.run(['pdftotext', '-layout', f'{REP}/{y}.pdf', '-'], capture_output=True, text=True).stdout.splitlines()
    k = [i for i, l in enumerate(t) if 'Stations that had sperm whale' in l][-1]
    for l in t[k + 1:]:
        if re.search(r'Table \d+\.? --|Appendix', l): break
        w = l.split()
        if len(w) > 2 and w[0].isdigit() and w[-1] in ('Yes', 'No'):
            seen_[y].add(int(w[0])); dam_[y] |= {int(w[0])} if w[-1] == 'Yes' else set()
HIT = [seen_[y] & dam_[y] & GULF for y in YEARS]; SEEN = [seen_[y] & GULF for y in YEARS]


# --- geometry: chord to arc
def vec(p): a, o = map(math.radians, p); return math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)
def dist(first):
    c = vec((avg([POS[s][0] for s in first]), avg([POS[s][1] for s in first])))
    return {s: 12742 * math.asin(math.dist(c, vec(POS[s])) / 2) for s in GULF}


TC = dict(zip(range(3, 12), (3.1824, 2.7764, 2.5706, 2.4469, 2.3646, 2.3060, 2.2622, 2.2281, 2.2010)))
def fit(x, y):
    mx, my = avg(x), avg(y); xx = sum((a - mx) ** 2 for a in x); yy = sum((b - my) ** 2 for b in y); xy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return xy / xx, xy * xy / xx / yy if yy else 0
def ok(b, r2, n): return b > 0 and n >= 5 and r2 * (n - 2) / max(1 - r2, 1e-12) >= TC[n - 2] ** 2


class Table:
    """Years as sets; slots hold year numbers, None = left out."""
    def __init__(s, sets, use=COMMON):
        s.H = sets; s.D = [dist(h) if h else None for h in sets]
        s.M = [[(avg([d[q] for q in h & use]) if h & use else None) for h in sets] if d else None for d in s.D]
    def front(s, o, new=True, n=13):
        d = s.D[o[0]]; got = set(); x, y = [], []
        for t, i in enumerate(o[:n]):
            if i is None: continue
            h = s.H[i] - got if new else s.H[i]; got |= s.H[i]
            if h: x.append(t); y.append(max(d[q] for q in h))
        return (*fit(x, y), len(x)) if len(x) > 4 else (0, 0, len(x))
    def means(s, o): m = s.M[o[0]]; return [None if i is None else m[i] for i in o]


def gap(m, a=(1, 7), b=(13, 26)): return avg([v for v in m[slice(*b)] if v is not None]) - avg([v for v in m[slice(*a)] if v is not None])


def test(T, keep, drop=None):
    """share of allowed orders with a gap at least as large; drop = a year index left out (its slot stays empty)"""
    real = [None if i == drop else i for i in range(26)]; v = gap(T.means(real)); idx = [i for i in range(26) if i != drop]; n = k = 0
    while n < keep:
        o = R.sample(idx, len(idx)); o = o if drop is None else o[:drop] + [None] + o[drop:]
        if ok(*T.front(o)): n += 1; k += gap(T.means(o)) >= v - 1e-9
    return v, (k + 1) / (n + 1)


T = Table(HIT); I = list(range(26)); m = T.means(I); g = gap(m); F = T.front(I); d = T.D[0]
print('1. COUNTS'); print('  hits', sum(map(len, HIT)), 'by year', [len(h) for h in HIT], '; stations ever hit', len(set().union(*HIT)))
print('  Gulf stations fished by year, 1998-2017', [len(fished[y] & GULF) for y in range(1998, 2018)], '; the 67 common ones', [len(fished[y] & COMMON) for y in range(1998, 2018)])
print('  yearly means', [round(v) for v in m]); print(f'  1999-2004 {avg(m[1:7]):.1f}, 2005-2010 {avg(m[7:13]):.1f}, 2011-2023 {avg(m[13:]):.1f}, later minus early {g:.1f} km')
print(f'  2014 test, archive: new {F[0]:.1f} km a year, r2 {F[1]:.2f}, {F[2]} points; any {T.front(I, False)[0]:.1f}')
print(f'  farthest Gulf station from the 1998 centre: {max(d.values()):.0f} km; stations beyond 1000 km: {sum(v > 1000 for v in d.values())}, farther than 1100: {sum(v > 1100 for v in d.values())}')

print('2. MAIN COMPARISON, one run of shuffles, several readings')
n = 0; c = collections.Counter(); tot = collections.Counter(); FA = T.front(I, False); L = gap(m, (7, 13)); tried = 0
while n < KEEP:
    o = R.sample(I, 26); f = T.front(o); tried += 1
    if not ok(*f): continue
    n += 1; q = T.means(o); a = gap(q); up = a >= g - 1e-9; c['planned: first 13 years pass'] += up; tot['planned: first 13 years pass'] += 1
    for name, cond in (('first 13 years pass with r2 at least the real .54', f[1] >= F[1] - 1e-9), ('pass with new stations and with any station, as the real ones do', ok(*T.front(o, False)))):
        if cond: tot[name] += 1; c[name] += up
    c['2011-2023 minus 2005-2010'] += gap(q, (7, 13)) >= L - 1e-9; tot['2011-2023 minus 2005-2010'] += 1
for k in tot: print(f'  {k}: p = {(c[k] + 1) / (tot[k] + 1):.4f} of {tot[k]}')
print(f'  ({tried} orders tried; 2011-2023 minus 2005-2010 is {L:.0f} km)')
b = T.M[25]; mir = lambda q: avg(q[1:13]) - avg(q[13:25]); w = b[:25]; v = mir(w); print(f'  mirror {v:.0f} km, p = {(1 + sum(mir(R.sample(w, 25)) >= v for _ in range(20000))) / 20001:.3f}')

print('3. ONE YEAR LEFT OUT, its slot kept empty: gap, p')
z = []
for i in range(1, 26): a, p = test(T, 10000, i); z.append((p, 1998 + i, round(a)))
print('  ', ' '.join(f'{y}:{a}/{p:.3f}' for p, y, a in sorted(z, key=lambda t: t[1]))); print('   over the limit .015 in', sum(p > .015 for p, *_ in z), 'of 25, over .02 in', sum(p > .02 for p, *_ in z), f'; largest p {max(z)[0]:.3f}')

print('4. ONE STATION LEFT OUT (centre unchanged unless it is a 1998 station)')
z = []
for s in sorted(set().union(*HIT)):
    q = Table([h - {s} for h in HIT]); z.append((gap(q.means(I)), s))
print('   smallest', [(s, round(a)) for a, s in sorted(z)[:4]], 'largest', [(s, round(a)) for a, s in sorted(z)[-2:]])
for a, s in sorted(z)[:4]:
    q = Table([h - {s} for h in HIT]); print(f'   without station {s} ({d[s]:.0f} km from the centre; hit in {[1998 + i for i, h in enumerate(HIT) if s in h]}): first 13 pass {ok(*q.front(I))}, gap and p', '%.0f %.4f' % test(q, 10000))

print('5. FAR STATIONS (over 400 km), year by year'); far = {s for s in COMMON if d[s] > 400}
print('   stations', len(far)); print('   whales at', [len(h & far) for h in SEEN]); print('   damage  ', [len(h & far) for h in HIT])
P = [len(h & far) for h in SEEN]; print('   whales 1999-2004, 2005-2010, 2011-2023 per year', [round(avg(P[a:b]), 1) for a, b in ((1, 7), (7, 13), (13, 26))])
print('   whales a year at the 28 nearer stations', [round(avg([len(h & (COMMON - far)) for h in SEEN[a:b]]), 1) for a, b in ((1, 7), (7, 13), (13, 26))])
print('6. "DAMAGE ALONE": damage rows without a whale seen, by year', {y: len(dam_[y] & GULF - seen_[y]) for y in YEARS if dam_[y] & GULF - seen_[y]})
no = [len(a - h) for a, h in zip(SEEN, HIT)]; print('7. WHALES SEEN BUT NO DAMAGE, Gulf stations by year', dict(zip(YEARS, no)))
t = subprocess.run(['pdftotext', '-layout', f'{REP}/2017.pdf', '-'], capture_output=True, text=True).stdout.splitlines(); k = [i for i, l in enumerate(t) if 'Stations that had sperm whale' in l][-1]; a = [set(), set()]
for l in t[k + 1:]:
    if re.search(r'Table \d+\.? --|Appendix', l): break
    w = l.split()
    if len(w) > 2 and w[0].isdigit() and w[-1] in ('Yes', 'No') and int(w[0]) in GULF: a[w[-1] == 'Yes'].add(int(w[0]))
print('  2017 report: damage', len(a[1]), 'no damage', len(a[0]), '; archive: damage', len(HIT[19]), 'no damage', no[19], '; damage in one source only', sorted(a[1] ^ HIT[19]))
