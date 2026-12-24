"""Second count, written apart from follow.py, standard library only. python3 -I check.py TABLE REPORT_DIR"""
import csv, datetime, math, re, subprocess, sys
D, W, P = {}, set(), {}
for r in csv.reader(open(sys.argv[1])):
    if r[3] != 'United States' or not 1998 <= int(r[4]) <= 2017 or not 76 <= int(r[2]) <= 108: continue
    k = int(r[4]), int(r[2]); D[k] = datetime.datetime.strptime(r[5][:10], '%Y-%m-%d'); P.setdefault(k[1], []).append([float(v) for v in re.findall(r"'(-?[\d.]+)'", r[13])])
    if r[12] == 'S': W.add(k)
for y in (2018, 2019, 2020, 2021, 2022, 2023, 2025):
    t = subprocess.run(['pdftotext', '-layout', f'{sys.argv[2]}/{y}.pdf', '-'], capture_output=True, text=True).stdout
    body = t[t.rindex('Stations that had sperm whale'):]; body = re.split(r'\n\s*(?:Appendix|Table \d+)', body)[0]
    al = {int(m[1]) for m in re.finditer(r'^[ \f]*(\d{1,3}) +(?:Aleut|Bering|West|Central|East).*(?:Yes|No)\s*$', body, re.M)}
    said = re.findall(r'[Ss]perm\s+whales\s+were\s+(?:observed|present)[^.]{0,80}?at\s+(\w+)\s+stations', t)
    print(y, 'stations with whales in the table', len(al), '| the text says', said)
    for m in re.finditer(r'^[ \f]*(\d{2,3})\*{0,3} +\d+ +(\d\d?)(?:/(\d\d?)|-(\w{3})) ', t.split('Appendix Table')[0] if y != 2025 else t, re.M):
        s = int(m[1])
        if 76 <= s <= 108:
            d = datetime.datetime(y, int(m[2]), int(m[3])) if m[3] else datetime.datetime.strptime(f'{y} {m[2]} {m[4]}', '%Y %d %b')
            D[y, s] = min(D.get((y, s), d), d)
            if s in al: W.add((y, s))
med = lambda v: (sorted(v)[len(v) // 2] + sorted(v)[(len(v) - 1) // 2]) / 2
pos = {s: [math.radians(med([p[i] for p in v])) for i in (0, 1)] for s, v in P.items()}
def km(a, b): (p, q), (u, v) = pos[a], pos[b]; return 6371 * math.acos(math.sin(p) * math.sin(u) + math.cos(p) * math.cos(u) * math.cos(q - v))
at = {108: 0.}
for s in range(107, 75, -1): at[s] = at[s + 1] + km(s, s + 1)
n = len(W); ys = {y: sum(k[0] == y for k in W) for y, _ in D}; ss = {s: sum(k[1] == s for k in W) for _, s in D}
def r(k): p = min(.95, ys[k[0]] * ss[k[1]] / n); return ((k in W) - p) / math.sqrt(max(p * (1 - p), .03))
print('station-days', len(D), 'with whales', n)
A = [[0.] * 5 for _ in range(4)]; c = {}
for (y, a) in D:
    for b in range(76, a):
        if (y, b) not in D or at[b] - at[a] >= 220: continue
        g = abs((D[y, a] - D[y, b]).days); d = at[b] - at[a]; z = r((y, a)) * r((y, b)); x = [1, math.exp(-d / 40), math.exp(-d / 120), .5 ** min(g, 60), z]
        for i in range(4):
            for j in range(5): A[i][j] += x[i] * x[j]
        if a == b + 1:
            q = c.setdefault('1 day' if g == 1 else '2 days' if g == 2 else '3 or more', [0, 0, 0, 0, 0.]); w = (y, a) in W; q[0 if w else 2] += (y, b) in W; q[1 if w else 3] += 1; q[4] += z
for i in range(4):
    for j in range(4):
        if j != i:
            f = A[j][i] / A[i][i]; A[j] = [u - f * v for u, v in zip(A[j], A[i])]
for k in sorted(c): q = c[k]; print(k, f'after whales {q[0]} of {q[1]}, after none {q[2]} of {q[3]}, mean product {q[4] / (q[1] + q[3]):.3f}')
print(f'day link {A[3][4] / A[3][3] / 2:.3f}')
