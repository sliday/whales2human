"""Second count of the main number, written apart from spread.py. python3 -I check.py S1.docx station_rows.csv REPORT_DIR [shuffles] [seed]"""
import csv, math, random, re, subprocess, sys, xml.etree.ElementTree as ET, zipfile
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
doc = ET.fromstring(zipfile.ZipFile(sys.argv[1]).read('word/document.xml'))
cells = [[''.join(t.text or '' for t in c.iter(W + 't')) for c in r.iter(W + 'tc')] for r in doc.iter(W + 'tr')]
P = {int(r[2]): (float(r[3]), float(r[4])) for r in cells if len(r) == 6 and r[2].isdigit() and int(r[2]) >= 62}
hit = {y: set() for y in range(1998, 2024)}
for r in csv.reader(open(sys.argv[2])):
    if r[3] == 'United States' and 1998 <= int(r[4]) < 2018 and r[9] == '1' and r[12] == 'S' and int(r[2]) in P: hit[int(r[4])].add(int(r[2]))
for y in range(2018, 2024):
    t = subprocess.run(['pdftotext', '-layout', f'{sys.argv[3]}/{y}.pdf', '-'], capture_output=True, text=True).stdout
    t = t[t.rindex('-- Stations that had sperm whale'):]; t = re.split(r'[\n\f]\s*(?:Table \d+\.? --|Appendix)', t)[0]
    hit[y] = {int(m) for m in re.findall(r'(?m)^\s*(\d+)\s+[A-Z].*\bYes\s*$', t) if int(m) in P}
H = [sorted(hit[y]) for y in sorted(hit)]
avg = lambda v: sum(v) / len(v)


def far(first):
    la, lo = avg([P[s][0] for s in first]), avg([P[s][1] for s in first]); r = math.radians
    return {s: 6371 * math.acos(min(1, math.sin(r(la)) * math.sin(r(a)) + math.cos(r(la)) * math.cos(r(a)) * math.cos(r(lo - b)))) for s, (a, b) in P.items()}


def passes(h, d):
    seen, x, y = set(), [], []
    for t, q in enumerate(h[:13]):
        new = set(q) - seen; seen |= new
        if new: x.append(t); y.append(max(d[s] for s in new))
    n = len(x); mx, my = avg(x), avg(y); sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    if n < 5 or sxy <= 0: return False
    r2 = sxy ** 2 / sum((a - mx) ** 2 for a in x) / sum((b - my) ** 2 for b in y)
    return math.sqrt(r2 * (n - 2) / (1 - r2)) > {5: 3.182, 6: 2.776, 7: 2.571, 8: 2.447, 9: 2.365, 10: 2.306, 11: 2.262, 12: 2.228, 13: 2.201}[n]


def shift(h, d):
    m = [avg([d[s] for s in q if not 122 <= s <= 127]) for q in h]; return avg(m[13:]) - avg(m[1:7])


real = shift(H, far(H[0])); N = int((sys.argv[4:] or [20000])[0]); R = random.Random(int((sys.argv[5:] or [9])[0])); n = k = 0
while n < N:
    h = R.sample(H, 26); d = far(h[0])
    if passes(h, d): n += 1; k += shift(h, d) >= real - 1e-6
print(f'hits {sum(map(len, H))}; later minus early {real:.1f} km; {k} of {n} shuffles as large, p = {(1 + k) / (n + 1):.4f}')
