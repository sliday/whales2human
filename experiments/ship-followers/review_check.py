"""Reviewer's recount, written from the text of plan.md. No line of follow.py, after.py or the author's check.py is used.

python3 -I review_check.py TABLE REPORT_DIR        standard library and pdftotext only

TABLE is station_rows.csv, REPORT_DIR holds 2018.pdf ... 2023.pdf and 2025.pdf, as in plan.md.
Part 1 repeats the planned score. Part 2 asks what the page does not say: how sure the numbers are.
"""
import ast, csv, datetime as dt, math, random, re, statistics as st, subprocess, sys

TABLE, REPORTS = sys.argv[1:3]
SLOPE = range(76, 109)
MONTH = dict(Jan=1, Feb=2, Mar=3, Apr=4, May=5, Jun=6, Jul=7, Aug=8, Sep=9, Oct=10, Nov=11, Dec=12)

# ---- inputs: when[(year, station)] = date, seen = set of (year, station) with whales ----
when, seen, places = {}, set(), {}
with open(TABLE) as f:
    for row in csv.DictReader(f):
        y, s = int(row['year']), int(row['station_number'])
        if row['country'] != 'United States' or not 1998 <= y <= 2017 or s not in SLOPE:
            continue
        d = dt.date.fromisoformat(row['haul_date'][:10])
        when.setdefault((y, s), set()).add(d)
        loc = ast.literal_eval(row['location_1'])
        places.setdefault(s, []).append((float(loc['latitude']), float(loc['longitude'])))
        if row['mammal_sighting'] == 'S':
            seen.add((y, s))
two_dates = sum(len(v) > 1 for v in when.values())
when = {k: min(v) for k, v in when.items()}
for y in (2018, 2019, 2020, 2021, 2022, 2023, 2025):
    page = subprocess.run(['pdftotext', '-layout', f'{REPORTS}/{y}.pdf', '-'], capture_output=True, text=True, check=True).stdout
    part = None
    for line in page.replace('\f', '\n').splitlines():
        head = re.match(r'\s*(Appendix )?Table [A-Z]?\d+', line)
        if head and 'Cont' in line:
            pass                                      # the same table goes on
        elif head and '....' not in line:
            part = 'sets' if 'Set information by station' in line and not head[1] else 'whales' if 'Stations that had sperm whale' in line else None
        elif head:
            part = None
        w = line.split()
        if not w or not re.fullmatch(r'\d{2,3}[*+]*', w[0]) or int(w[0].strip('*+')) not in SLOPE:
            continue
        s = int(w[0].strip('*+'))
        if part == 'whales' and w[-1] in ('Yes', 'No'):
            seen.add((y, s))
        if part == 'sets' and len(w) > 3:
            a, b = re.fullmatch(r'(\d\d?)-([A-Z][a-z]{2})', w[2]), re.fullmatch(r'(\d\d?)/(\d\d?)', w[2])
            if a or b:
                d = dt.date(y, MONTH[a[2]], int(a[1])) if a else dt.date(y, int(b[1]), int(b[2]))
                when[y, s] = min(when.get((y, s), d), d)
assert seen <= set(when)
YEARS = sorted({y for y, _ in when})

def sphere(a, b):
    (p, l), (q, m) = [(math.radians(u), math.radians(v)) for u, v in (a, b)]
    h = math.sin((p - q) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin((l - m) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))
spot = {s: (st.median(a for a, _ in v), st.median(b for _, b in v)) for s, v in places.items()}
along = {108: 0.0}
for s in range(107, 75, -1):
    along[s] = along[s + 1] + sphere(spot[s + 1], spot[s])

# ---- the measure ----
def surprises(seen):
    by_y = {y: 0 for y in YEARS}; by_s = {s: 0 for s in SLOPE}
    for y, s in seen:
        by_y[y] += 1; by_s[s] += 1
    out = {}
    for y, s in when:
        p = min(.95, by_y[y] * by_s[s] / len(seen))
        out[y, s] = (((y, s) in seen) - p) / math.sqrt(max(.03, p * (1 - p)))
    return out

pairs = [(y, a, b, along[b] - along[a], abs((when[y, a] - when[y, b]).days))
         for y in YEARS for a in SLOPE for b in SLOPE
         if a > b and (y, a) in when and (y, b) in when and along[b] - along[a] < 220]

def solve(A, v):
    n = len(v); M = [r[:] + [x] for r, x in zip(A, v)]
    for i in range(n):
        k = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[k] = M[k], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]; M[r] = [x - f * z for x, z in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]

COL = [(1.0, math.exp(-d / 40), math.exp(-d / 120), .5 ** min(g, 60)) for _, _, _, d, g in pairs]
def link(z, weight=None):
    A = [[0.0] * 4 for _ in range(4)]; v = [0.0] * 4
    for (y, a, b, _, _), c in zip(pairs, COL):
        w = 1 if weight is None else weight.get(y, 0)
        if w:
            q = z[y, a] * z[y, b] * w
            for i in range(4):
                v[i] += c[i] * q
                for j in range(4):
                    A[i][j] += w * c[i] * c[j]
    return solve(A, v)[3] / 2

kind = lambda g: 0 if g == 1 else 1 if g == 2 else 2
near = [p for p in pairs if p[1] == p[2] + 1]
z = surprises(seen)
print('1. THE PLANNED SCORE')
print('station-days', len(when), 'with whales', len(seen), '; pairs under 220 km', len(pairs), '; station-days with two haul dates', two_dates)
table = []
for k, name in enumerate(('1 day', '2 days', '3 or more')):
    q = [p for p in near if kind(p[4]) == k]
    c = [sum(((y, a) in seen) == i and ((y, b) in seen) == j for y, a, b, _, _ in q) for i, j in ((1, 1), (1, 0), (0, 1), (0, 0))]
    like = [z[y, a] * z[y, b] for y, a, b, _, _ in q]
    table.append((name, c, like))
    print(f'{name:9s} {len(q)} pairs: after whales {c[0]} of {c[0] + c[1]}, after none {c[2]} of {c[2] + c[3]}, likeness {st.mean(like):.3f}')
real = link(z)
print(f'day link {real:.3f} ->', 'YES?' if real >= .2 else 'NO' if real < .1 else 'UNDECIDED')
drop = {y: link(z, {q: 1 for q in YEARS if q != y}) for y in YEARS}
print(f'without one year {min(drop.values()):.3f} to {max(drop.values()):.3f}')

print('\n2. HOW SURE')
for name, c, like in table:
    a, b, d, e = c; lo = math.log(a * e / (b * d)); se = math.sqrt(sum(1 / x for x in c)); gap = a / (a + b) - d / (d + e)
    print(f'{name:9s} plain: whales {100 * gap:.0f} points more common after whales; odds ratio {math.exp(lo):.2f} ({math.exp(lo - 1.96 * se):.2f} to {math.exp(lo + 1.96 * se):.2f})')
R = random.Random(2692); boot = []; b1 = []; b3 = []; bd = []; pts = []
for _ in range(400):
    w = {}
    for y in R.choices(YEARS, k=len(YEARS)): w[y] = w.get(y, 0) + 1
    boot.append(link(z, w)); m = []; t = []
    for k in (0, 2):
        q = [(p, w.get(p[0], 0)) for p in near if kind(p[4]) == k]; m.append(sum(z[p[0], p[1]] * z[p[0], p[2]] * n for p, n in q) / sum(n for _, n in q))
        r = [sum(n for p, n in q if ((p[0], p[1]) in seen) == i and (j is None or (p[0], p[2]) in seen)) for i, j in ((1, 1), (1, None), (0, 1), (0, None))]
        t.append(r[0] / r[1] - r[2] / r[3])
    b1.append(m[0]); b3.append(m[1]); bd.append(m[0] - m[1]); pts.append(t[0] - t[1])
def span(v): v = sorted(v); return f'{v[int(.025 * len(v))]:.2f} to {v[int(.975 * len(v))]:.2f}'
print('whole years drawn again, 400 times, middle 95%:')
print('  day link', span(boot), '; share at or above 0.10:', sum(q >= .1 for q in boot) / len(boot))
print('  likeness 1 day apart', span(b1), '; 3 or more', span(b3), '; difference', span(bd))
print('  plain table, extra points 1 day apart less extra points 3 or more', span(pts))
