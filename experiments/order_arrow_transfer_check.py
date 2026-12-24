"""Separate recount for order_arrow_transfer.py. Shares no code with it, standard library only.

python3 -I experiments/order_arrow_transfer_check.py mediterranean|caribbean FILE [WITHOUT_YEARS_FROM]
"""
import csv
import hashlib
import html
import random
import re
import sys
import zipfile
from collections import defaultdict

kind, path = sys.argv[1:3]
want = {"mediterranean": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
        "caribbean": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"}[kind]
raw = open(path, "rb").read()
if hashlib.sha256(raw).hexdigest() != want:
    sys.exit("refused: not the pinned table")
print("input SHA-256 verified")


def workbook():
    z = zipfile.ZipFile(path)
    words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", x))) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    head = {}
    for line in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet2.xml").decode(), re.S):
        got = {c: words[int(v)] if 't="s"' in o else v for c, o, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)><v>([^<]*)</v>', line)}
        if head:
            yield {name: got.get(c, "") for c, name in head.items()}
        else:
            head = got


def kind_of(g):
    lo, hi = min(g), max(g)
    if len(g) > 9:
        return "many"
    if hi < 1.5 * lo:
        return len(g), "even"
    return len(g), tuple(x * x > lo * hi for x in g)


files = defaultdict(list)
if kind == "caribbean":
    for r in workbook():
        y, n = int(r["Year"]), int(r["NumClicks"])
        g = [float(r["ICI%d" % k] or 0) for k in range(1, n)]
        if (y < 1996 or y > 2017) and n > 2 and all(x > 0 for x in g):
            files["all", (y, r["Month"], r["Day"]), r["REC"]].append((int(r["coda#"]), n, kind_of(g)))
else:
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        files[r["loc"], r["date"], r["file"]].append((int(r["codanum"]), int(r["nclicks"]), r["codatype"]))

rng = random.Random(3)
falls = lambda v: sum(b < a for a, b in zip(v, v[1:]))
steps, left = defaultdict(lambda: defaultdict(lambda: defaultdict(int))), 0     # (group, pair) -> date -> file -> net
size = defaultdict(lambda: defaultdict(int))
for (group, date, rec), v in files.items():
    v.sort(key=lambda x: x[0])
    n = [x[1] for x in v]
    if len(n) >= 10 and len(set(n)) > 1 and falls(n) < .5 * sum(falls(rng.sample(n, len(n))) for _ in range(300)) / 300:
        left += 1
        continue
    for (_, _, a), (_, _, b) in zip(v, v[1:]):
        if a != b:
            pair = group, *sorted((a, b), key=str)
            steps[pair][date][group, date, rec] += 1 if a == pair[1] else -1
            size[pair][date] += 1
used = [p for p in size if len(size[p]) > 1]
print(len(files) - left, "files,", left, "left out as sorted,", sum(sum(size[p].values()) for p in used), "neighbors")


def right(sign):
    net = whole = 0
    for p in used:
        D = {d: sum(sign[f] * x for f, x in steps[p][d].items()) for d in size[p]}
        sd, sm = sum(D.values()), sum(size[p].values())
        for d, m in size[p].items():
            lean = (sd - D[d]) / (sm - m + 4)
            net += D[d] * lean
            whole += m * abs(lean)
    return 50 + 50 * net / whole


names = {f for p in used for d in steps[p].values() for f in d}
real = right(dict.fromkeys(names, 1))
null = sorted(right({f: rng.choice((-1, 1)) for f in sorted(names, key=str)}) for _ in range(1000))
print(f"{real:.1f}% right, coin upper 5% {null[949]:.1f}, p {(1 + sum(x >= real - 1e-9 for x in null)) / 1001:.3f}")
