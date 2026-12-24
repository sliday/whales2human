"""Second program: own reader (plain text search), exact fractions, no code shared with score.py.
python3 -I check.py FILE.xlsx"""
import html, re, sys, zipfile
from collections import defaultdict
from fractions import Fraction as F

z = zipfile.ZipFile(sys.argv[1])
words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
sheet = z.read("xl/worksheets/sheet1.xml").decode()
cell = {}
for ref, attrs, body in re.findall(r'<c r="([A-Z]+\d+)"([^>]*?)(?:/>|>(.*?)</c>)', sheet, re.S):
    m = re.search(r"<v>([^<]*)</v>", body or "")
    if m:
        cell[ref] = words[int(m[1])] if 't="s"' in attrs else m[1]
groups = ["CEB PAS PON", "DEE MOG DNG", "FRE RID BIG NAT WAB", "SMO", "COO", "URC"]
same, listen, first = defaultdict(lambda: ([], [])), defaultdict(lambda: ([], [])), defaultdict(lambda: ([], []))
plain = ([], [])
for r in range(2, 42):
    sec = cell.get(f"L{r}", "NA").strip()
    if sec == "NA":
        continue
    v = F(sec); k = 1 if cell[f"P{r}"].strip() == "third" else 0
    plain[k].append(v); same[cell[f"B{r}"].strip()][k].append(v)
    if cell[f"G{r}"].strip() == "1":
        first[cell[f"B{r}"].strip()][k].append(v)
    inside = [g for g in groups if set(cell[f"D{r}"].split()) & set(g.split())]
    if len(inside) == 1:
        listen[inside[0]][k].append(v)
avg = lambda x: sum(x, F(0)) / len(x)
print("plain", float(avg(plain[0])), float(avg(plain[1])), len(plain[0]), len(plain[1]))
for name, table in (("same whistle", same), ("same listeners", listen), ("first of the day", first)):
    d = [avg(a) - avg(b) for a, b in table.values() if a and b]
    sums = {F(0): 1}
    for x in d:
        new = defaultdict(int)
        for total, ways in sums.items():
            new[total + x] += ways; new[total - x] += ways
        sums = new
    ways = sum(w for total, w in sums.items() if total >= sum(d))
    print(f"{name}: n {len(d)}, mean {float(avg(d)):+.3f}, p = {ways}/{2 ** len(d)} = {ways / 2 ** len(d):.4f}")
cap = [[min(60, float(v)) for v in side] for side in plain]
var = [sum((v - sum(s) / len(s)) ** 2 for v in s) / (len(s) - 1) for s in cap]
gap = sum(cap[0]) / len(cap[0]) - sum(cap[1]) / len(cap[1]); sd2 = sum(var) / 2
print(f"trials of each kind for 80% power, two-sided 5%, independent trials: seconds (at most 60) {2 * 2.8016 ** 2 * sd2 / gap ** 2:.1f}; turning, 90% against 60%: {(1.96 * (2 * .75 * .25) ** .5 + .8416 * (.09 + .24) ** .5) ** 2 / .09:.1f}")
