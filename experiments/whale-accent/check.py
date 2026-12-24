"""Second program for plan.md, written from the plan alone. Standard library only.

python3 -I check.py DominicaCodas.csv Results.xlsx
"""
import csv, math, random, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

rng = random.Random(77003)
DRAWS, N, D2_SHUFFLES, D3_SHUFFLES, BOOT = 200, 10, 2000, 10000, 5000


def ks(x, y):
    """Two-sample KS distance. Ties: compare only after all equal values are counted."""
    n, m = len(x), len(y)
    pooled = sorted([(v, m) for v in x] + [(v, -n) for v in y])
    run = best = 0
    for i, (v, step) in enumerate(pooled):
        run += step
        if i + 1 == n + m or pooled[i + 1][0] != v:
            best = max(best, abs(run))
    return best / (n * m)


def p_limit(d, n, m):
    """Asymptotic p: the Kolmogorov limit at sqrt(nm/(n+m)) * D."""
    z = d * math.sqrt(n * m / (n + m))
    if z < 0.3:
        return 1.0
    return min(1.0, 2 * sum((-1) ** (k - 1) * math.exp(-2 * (k * z) ** 2) for k in range(1, 101)))


@cache
def p_finite(d, n):
    """Kolmogorov p at finite n (Marsaglia, Tsang and Wang 2003); recent SciPy calls this 'asymp' with n = nm/(n+m)."""
    k = int(n * d) + 1
    m, h = 2 * k - 1, k - n * d
    H = [[float(i - j + 1 >= 0) for j in range(m)] for i in range(m)]
    for i in range(m):
        H[i][0] -= h ** (i + 1)
        H[m - 1][i] -= h ** (m - i)
    H[m - 1][0] += max(0, 2 * h - 1) ** m
    for i in range(m):
        for j in range(m):
            if i - j + 1 > 0:
                H[i][j] /= math.factorial(i - j + 1)
    row = [float(j == k - 1) for j in range(m)]
    for i in range(1, n + 1):
        row = [sum(a * H[r][j] for r, a in enumerate(row)) * i / n for j in range(m)]
    return 1 - row[k - 1]


def mean(v):
    v = list(v)
    return sum(v) / len(v)


def grouped(pairs):
    """Mean of group means, from (group, value)."""
    g = defaultdict(list)
    for key, value in pairs:
        g[key].append(value)
    return {key: mean(v) for key, v in g.items()}


def interval(sample):
    s = sorted(sample)
    return s[int(.025 * len(s))], s[int(.975 * len(s))]


def recordings(path):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    rel = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with zipfile.ZipFile(path) as z:
        shared = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rid = next(s.get(rel) for s in ET.fromstring(z.read("xl/workbook.xml")).iter(ns + "sheet") if s.get("name") == "allcodas")
        target = next(r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")) if r.get("Id") == rid)
        out, head = {}, None
        for _, row in ET.iterparse(z.open("xl/" + target)):
            if row.tag != ns + "row":
                continue
            cells = {}
            for c in row:
                v = c.find(ns + "v")
                if v is not None:
                    cells[re.sub(r"\d", "", c.get("r"))] = shared[int(v.text)] if c.get("t") == "s" else v.text
            if head is None:
                head = {name: col for col, name in cells.items()}
            elif cells.get(head["codaNUM2018"]) and cells.get(head["REC"]):
                out[int(float(cells[head["codaNUM2018"]]))] = cells[head["REC"]]
            row.clear()
    return out


# ---- data
raw = []
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        ici = [r[f"ICI{i}"] for i in range(1, 10)]
        if r["CodaType"] == "1+1+3" and int(r["nClicks"]) == 5 and all(float(v) > 0 for v in ici[:4]) and not any(map(float, ici[4:])):
            d, m, y = map(int, re.split("[/-]", r["Date"]))
            raw.append(dict(key=int(r["codaNUM2018"]), date=f"{y}-{m:02}-{d:02}", text=tuple(ici[:4]), unit=r["Unit"],
                            whale=r["IDN"], gaps=tuple(map(float, ici[:4]))))
rec = recordings(sys.argv[2])
seen, kept = set(), []
for r in sorted(raw, key=lambda r: r["key"]):
    if (r["date"], r["text"]) not in seen:
        seen.add((r["date"], r["text"]))
        kept.append(r)
named = [r for r in kept if r["whale"] not in ("0", "9999")]
cells, unit, late, parts = defaultdict(list), {}, {}, defaultdict(lambda: defaultdict(list))
for r in named:
    c = r["whale"], r["date"]
    cells[c].append(r["gaps"])
    unit[r["whale"]] = r["unit"]
    late[c] = r["key"] > 4930
    if not late[c]:
        parts[c][rec.get(r["key"])].append(r["gaps"])
cells = {c: v for c, v in sorted(cells.items()) if len(v) >= N}


def flat(codas):
    return [g for c in codas for g in c]


# ---- pairs: class -> list of (averaging group, side 1, side 2, name)
pairs = {k: [] for k in ("H", "R", "A", "B", "late B", "C", "X")}
for c, v in cells.items():
    if len(v) >= 2 * N:
        pairs["H"].append((c[0], v, None, c))
    big = [(k, w) for k, w in sorted(parts[c].items(), key=str) if k and len(w) >= N]
    pairs["R"] += [(c[0], v1, v2, (c, k1, k2)) for (k1, v1), (k2, v2) in combinations(big, 2)]
for a, b in combinations(cells, 2):
    if a[0] == b[0]:
        kind, group = "A", a[0]
    elif unit[a[0]] != unit[b[0]]:
        kind, group = "X", (a[0], b[0])
    elif a[1] != b[1]:
        kind, group = "C", (a[0], b[0])
    else:
        kind, group = ("late B" if late[a] or late[b] else "B"), a[1]
    pairs[kind].append((group, cells[a], cells[b], (a, b)))

print("1. COUNTS")
print(f"rows {len(raw)}, after duplicates {len(kept)}, named {len(named)} (named before duplicates "
      f"{sum(r['whale'] not in ('0', '9999') for r in raw)}), cells {len(cells)} ({sum(late[c] for c in cells)} late), "
      f"whales in cells {len({c[0] for c in cells})}")
print("pairs:", ", ".join(f"{k} {len(v)} in {len({p[0] for p in v})} groups" for k, v in pairs.items()))
print("cells:", "; ".join(f"{unit[w]} {w} {d} n={len(v)}" for (w, d), v in cells.items()))

print("\n2. PUBLISHED COMPARISONS (all 1+1+3 rows, duplicates kept, gaps ICI1-ICI4)")
top = [w for w, _ in Counter(r["whale"] for r in raw if r["whale"]).most_common(4)]
pool = {w: flat(r["gaps"] for r in raw if r["whale"] == w) for w in top}
for a, b in combinations(top, 2):
    d = ks(pool[a], pool[b])
    print(f"{a:>5} {b:>5}  gaps {len(pool[a])} {len(pool[b])}  D {d:.10f}  p {p_limit(d, len(pool[a]), len(pool[b])):.3g}")

print("\n3. WHOLE CELLS")
for kind in ("A", "B", "late B"):
    ps = []
    for _, x, y, (a, b) in pairs[kind]:
        d = ks(flat(x), flat(y))
        ps.append(p_limit(d, 4 * len(x), 4 * len(y)))
        print(f"{kind:>6} {a[0]} {a[1]} n={len(x):<3} | {b[0]} {b[1]} n={len(y):<3} D {d:.10f} p {ps[-1]:.3g}")
    print(f"{kind:>6} total {len(ps)}: p<.05 {sum(p < .05 for p in ps)}, p<.001 {sum(p < .001 for p in ps)}")

print(f"\n4. CLASS MEANS OF T ({DRAWS} draws of {N} codas a side)")


def score(x, y):
    """T, then the shares of draws with p<.05 and p<.001 under the limit and the finite-n p."""
    out = [0] * 5
    for _ in range(DRAWS):
        if y is None:
            s = rng.sample(x, 2 * N)
            d = ks(flat(s[:N]), flat(s[N:]))
        else:
            d = ks(flat(rng.sample(x, N)), flat(rng.sample(y, N)))
        p, q = p_limit(d, 4 * N, 4 * N), p_finite(d, 2 * N)
        for i, v in enumerate((d, p < .05, p < .001, q < .05, q < .001)):
            out[i] += v / DRAWS
    return out


scores = {k: [score(x, y) for _, x, y, _ in v] for k, v in pairs.items()}
group_T = {k: grouped((p[0], s[0]) for p, s in zip(pairs[k], scores[k])) for k in pairs}
for k in pairs:
    if pairs[k]:
        s = [mean(grouped((p[0], v[i]) for p, v in zip(pairs[k], scores[k])).values()) for i in range(5)]
        print(f"{k:>6} T {s[0]:.4f}  p<.05 {s[1]:.3f}  p<.001 {s[2]:.3f}   (finite-n p: {s[3]:.3f}, {s[4]:.3f})")

print("\n5. TESTS")
H, A, B = group_T["H"], group_T["A"], group_T["B"]
diff = {w: A[w] - H[w] for w in sorted(A) if w in H}
lo, hi = interval(mean(rng.choices(list(diff.values()), k=len(diff))) for _ in range(BOOT))
print("D1 per whale A - H:", ", ".join(f"{w} {A[w]:.4f}-{H[w]:.4f}={v:+.4f}" for w, v in diff.items()))
print(f"D1 mean {mean(diff.values()):+.4f}, 95% [{lo:+.4f}, {hi:+.4f}], {len(diff)} whales, {BOOT} resamples")

# D2: per date and unit, labels move over the codas of the whales that have a cell there
blocks = defaultdict(list)
for c, v in cells.items():
    if not late[c]:
        blocks[c[1], unit[c[0]]].append(v)
blocks = {k: v for k, v in blocks.items() if len(v) > 1}


def d2(world):
    return mean(grouped((date, ks(flat(x), flat(y))) for (date, _), vs in world for x, y in combinations(vs, 2)).values())


def shuffled(vs):
    codas = [c for v in vs for c in v]
    rng.shuffle(codas)
    it = iter(codas)
    return [[next(it) for _ in v] for v in vs]


obs = d2(blocks.items())
null = [d2([(k, shuffled(v)) for k, v in blocks.items()]) for _ in range(D2_SHUFFLES)]
print(f"D2 statistic {obs:.10f}, p {(1 + sum(v >= obs - 1e-12 for v in null)) / (1 + D2_SHUFFLES):.5f}, "
      f"{len({k[0] for k in blocks})} dates, null mean {mean(null):.4f}, {D2_SHUFFLES} shuffles")

# D3: labels move over cells within a unit; T of a pair of cells does not change
T = {p[3]: s[0] for k in ("A", "B", "late B", "C") for p, s in zip(pairs[k], scores[k])}


def d3(cs, labels):
    a, c = [], []
    for (i, x), (j, y) in combinations(enumerate(cs), 2):
        if labels[i] == labels[j]:
            a.append((labels[i], T[x, y]))
        elif x[1] != y[1]:
            c.append((tuple(sorted((labels[i], labels[j]))), T[x, y]))
    return mean(grouped(c).values()) - mean(grouped(a).values())


def relabel(cs):
    labels = [c[0] for c in cs]
    while True:
        rng.shuffle(labels)
        if len({(w, c[1]) for w, c in zip(labels, cs)}) == len(cs):
            return labels


FJ = {u: [c for c in cells if unit[c[0]] == u] for u in "FJ"}
each = {u: d3(cs, [c[0] for c in cs]) for u, cs in FJ.items()}
obs = mean(each.values())
null = [mean(d3(cs, relabel(cs)) for cs in FJ.values()) for _ in range(D3_SHUFFLES)]
print(f"D3 statistic {obs:+.4f} ({', '.join(f'{u} {v:+.4f}' for u, v in each.items())}), "
      f"p {(1 + sum(v >= obs - 1e-12 for v in null)) / (1 + D3_SHUFFLES):.4f}, {D3_SHUFFLES} shuffles")

a, b = list(A.values()), list(B.values())
lo, hi = interval(mean(rng.choices(a, k=len(a))) - mean(rng.choices(b, k=len(b))) for _ in range(BOOT))
print(f"D4 A - B {mean(a) - mean(b):+.4f}, 95% [{lo:+.4f}, {hi:+.4f}], {len(a)} whales, {len(b)} dates, {BOOT} resamples")
