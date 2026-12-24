"""Do sperm whale calls of different lengths share a style within a day, beyond the group's other days?

See plan.md for every rule in words. Standard library only.

  python3 -I day_style.py PACIFIC.csv CARIBBEAN.xlsx MEDITERRANEAN.csv --count
  python3 -I day_style.py ... --control SEED WORLDS NAME [NAME ...]
  python3 -I day_style.py ... --rehearse
  python3 -I day_style.py ... --score

--count, --control and --rehearse never pair two lengths of one day: each length is dealt out to other days first.
--rehearse prints what --score prints, for one such dealt-out table.
"""
import collections
import csv
import datetime
import hashlib
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

SHA = ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")
LENGTHS = range(3, 11)
LEAST, SHRINK, APART, SAME, JOIN, NEAR = 3, 4., 2, .002, 2, 2
SEED, DRAWS = 20261224, 9999
SEAS = "PACIFIC", "CARIBBEAN", "GREECE"
WEST = "CARIBBEAN", "GREECE"          # the seas where groups have names

Call = collections.namedtuple("Call", "sea group date order gaps kind")


# ---------------------------------------------------------------- reading

def fits(gaps, n):
    return min(gaps[:n - 1]) > 0 and not any(g > 0 for g in gaps[n - 1:])


def pacific(path, out):
    rows = []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        out["PACIFIC", "all rows"] += 1
        n = int(r["nclicks"])
        try:
            date = datetime.date.fromisoformat(r["date"])
        except ValueError:
            out["PACIFIC", "no full date"] += 1
            continue
        if r["clan_name"] == "#N/A":
            out["PACIFIC", "no clan"] += 1
            continue
        if n not in LENGTHS:
            out["PACIFIC", "other length"] += 1
            continue
        gaps = [float(r[f"ICI{i}"]) for i in range(1, 31)]
        if not fits(gaps, n):
            out["PACIFIC", "gaps do not fit the count"] += 1
            continue
        code = r["coda_number"]
        order = re.sub(r"\d", "", code), int(re.sub(r"\D", "", code) or 0)
        rows.append(Call("PACIFIC", (r["clan_name"], r["loc"]), date, order, gaps[:n - 1], r["coda_type"]))
    return rows


def caribbean(path, out):
    z, ns = zipfile.ZipFile(path), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    text = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    head, rows = None, []
    for _, el in ET.iterparse(z.open("xl/worksheets/sheet2.xml")):
        if el.tag != ns + "row":
            continue
        v = {}
        for c in el:
            x = c.find(ns + "v")
            if x is not None:
                v[re.match("[A-Z]+", c.get("r"))[0]] = text[int(x.text)] if c.get("t") == "s" else x.text
        el.clear()
        if head is None:
            head = {name: k for k, name in v.items()}
            continue
        get = lambda name: v.get(head[name], "")
        out["CARIBBEAN", "all rows"] += 1
        unit = get("FVUnit")
        if unit in ("", "UNK"):
            out["CARIBBEAN", "group unknown"] += 1
            continue
        n = int(float(get("NumClicks")))
        if n not in LENGTHS:
            out["CARIBBEAN", "other length"] += 1
            continue
        gaps = [float(get(f"ICI{i}") or 0) for i in range(1, 41)]
        if not fits(gaps, n):
            out["CARIBBEAN", "gaps do not fit the count"] += 1
            continue
        date = datetime.date(*(int(float(get(k))) for k in ("Year", "Month", "Day")))
        rows.append(Call("CARIBBEAN", (unit,), date, ("", int(float(get("coda#")))), gaps[:n - 1], ""))
    return rows


def greece(path, out):
    rows = []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        out["GREECE", "all rows"] += 1
        n, unit = int(r["nclicks"]), r["socunit"]
        if r["loc"] != "HEL" or not unit or "UNK" in unit or r["dialectname"] == "NA":
            out["GREECE", "not a named Greek family with a named dialect"] += 1
            continue
        if n not in LENGTHS:
            out["GREECE", "other length"] += 1
            continue
        gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, 10)]
        if not fits(gaps, n):
            out["GREECE", "gaps do not fit the count"] += 1
            continue
        date = datetime.date(int(r["year"]), int(r["month"]), int(r["day"]))
        rows.append(Call("GREECE", (unit, r["dialectname"]), date, (r["file"], int(r["codanum"])), gaps[:n - 1], ""))
    return rows


def once(rows, out):
    """Leave out a call whose every gap is within 2 ms of an earlier kept call of the same sea, date and length."""
    kept, seen = [], collections.defaultdict(list)
    for r in rows:
        k = r.sea, r.date, len(r.gaps)
        if any(all(abs(a - b) <= SAME for a, b in zip(r.gaps, g)) for g in seen[k]):
            out[r.sea, "second copy"] += 1
            continue
        seen[k].append(r.gaps)
        kept.append(r)
    return kept


def load(paths):
    for p, s in zip(paths, SHA):
        if hashlib.sha256(open(p, "rb").read()).hexdigest() != s:
            sys.exit(f"{p.split('/')[-1]}: not the version of the plan")
    out = collections.Counter()
    return once(pacific(paths[0], out) + caribbean(paths[1], out) + greece(paths[2], out), out), out


def days(rows):
    """{block: [day]}, a day is (date, {length: [calls in order]}). A block holds days of one group close in time."""
    by = collections.defaultdict(list)
    for r in rows:
        by[r.sea, r.group, r.date].append(r)
    blocks, last, run = collections.defaultdict(list), {}, collections.Counter()
    for (sea, group, date), calls in sorted(by.items()):
        k = sea, group
        if sea == "PACIFIC":
            if k not in last or (date - last[k]).days > JOIN:
                run[k] += 1
            last[k] = date
            b = sea, group, run[k]
        else:
            b = sea, group, date.year
        d = collections.defaultdict(list)
        for c in sorted(calls, key=lambda c: c.order):
            d[len(c.gaps) + 1].append(c.gaps)
        blocks[b].append((date, dict(d)))
    return dict(blocks)


# ---------------------------------------------------------------- the measure

def lean(g):
    """Log of the last gap over the mean of the earlier gaps."""
    return math.log(g[-1] / (sum(g[:-1]) / (len(g) - 1)))


def mean(v):
    return sum(v) / len(v)


def values(table):
    """{block: [{length: value}]}: a day's mean lean against the block's other days, shrunk by its number of calls,
    in units of the usual size of such a value for that sea and length."""
    X = {}
    for b, ds in table.items():
        m = [{n: (mean([lean(g) for g in v]), len(v)) for n, v in d.items() if n != "half" and len(v) >= LEAST}
             for _, d in ds]
        new = [{} for _ in ds]
        for n in LENGTHS:
            at = [i for i, d in enumerate(m) if n in d]
            if len(at) < 2:
                continue
            mid = mean([m[i][n][0] for i in at])
            for i in at:
                a, k = m[i][n]
                new[i][n] = (a - mid) * k / (k + SHRINK)
        X[b] = new
    scale(X)
    return X


def scale(X):
    for sea in SEAS:
        for n in LENGTHS:
            at = [d for b, ds in X.items() if b[0] == sea for d in ds if n in d]
            s = math.sqrt(mean([d[n] ** 2 for d in at])) if at else 0
            for d in at:
                d[n] = d[n] / s if s else 0.


def inner(table):
    """The same calls without their first and last click. Only calls of five clicks or more keep two gaps."""
    return {b: [(date, {**{n: [g[1:-1] for g in d[n]] for n in d if n != "half" and n >= 5}, "half": d["half"]})
                for date, d in ds] for b, ds in table.items()}


def pairs(X, near=False):
    """[(block, day, a, b)] of lengths at least two clicks apart (near=True: exactly one apart)."""
    return [(b, i, p, q) for b, ds in X.items() for i, d in enumerate(ds) for p in sorted(d) for q in sorted(d)
            if (q - p == 1 if near else q - p >= APART)]


def link(X, P):
    """Correlation over all pairs, and the share of each day in it."""
    size = sum(X[b][i][p] ** 2 + X[b][i][q] ** 2 for b, i, p, q in P) / 2
    part = collections.Counter()
    for b, i, p, q in P:
        part[b, i] += X[b][i][p] * X[b][i][q] / size
    return sum(part.values()), part


def test(X, rng, draws=DRAWS, near=False, keep=lambda b: True):
    """Link and two-sided p. Chance: each length is dealt out again among the days of the block that have it."""
    X = {b: [dict(d) for d in ds] for b, ds in X.items() if keep(b)}
    P = pairs(X, near)
    if not P:
        return 0., 1., 0, 0
    r, _ = link(X, P)
    size = sum(X[b][i][p] ** 2 + X[b][i][q] ** 2 for b, i, p, q in P) / 2
    flat = [(X[b][i], p, q) for b, i, p, q in P]
    used = {(b, n) for b, i, p, q in P for n in (p, q)}
    cols = []
    for b, n in sorted(used, key=str):
        at = [d for d in X[b] if n in d]
        cols.append((n, at, [d[n] for d in at]))
    hit = 0
    for _ in range(draws):
        for n, at, v in cols:
            rng.shuffle(v)
            for d, a in zip(at, v):
                d[n] = a
        hit += abs(sum(d[p] * d[q] for d, p, q in flat) / size) >= abs(r) - 1e-12
    return r, (hit + 1) / (draws + 1), len({(b, i) for b, i, _, _ in P}), len({b for b, _, _, _ in P})


def without(X, b, i=None):
    """The values without one day, or without one block. The means of the others stay as they are."""
    return {k: [d for j, d in enumerate(ds) if not (k == b and (i is None or j == i))] for k, ds in X.items()}


def judge(X, rng, draws=DRAWS):
    """All numbers of the main rule."""
    P = pairs(X)
    r, part = link(X, P)
    whole = collections.Counter()
    for (b, i), v in part.items():
        whole[b] += v
    top = max(part, key=lambda k: part[k])
    group = max(whole, key=lambda k: whole[k])
    res = {"all": test(X, rng, draws)}
    if res["all"][0] <= 0 or res["all"][1] > .05:
        res["short"] = True                     # the rest cannot change a "no yes" and is skipped in made-up worlds
    res["top day"], res["top block"] = (top, part[top] / r if r else 0), (group, whole[group] / r if r else 0)
    if "short" not in res or draws == DRAWS:
        res["without top day"] = test(without(X, *top), rng, draws)
        res["without top block"] = test(without(X, group), rng, draws)
        res["PACIFIC"] = test(X, rng, draws, keep=lambda b: b[0] == "PACIFIC")
        res["WEST"] = test(X, rng, draws, keep=lambda b: b[0] in WEST)
    return res


def yes(res):
    ok = lambda k, p: k in res and res[k][0] > 0 and res[k][1] <= p
    return ok("all", .01) and ok("without top day", .05) and ok("without top block", .05) and ok("PACIFIC", .2) and ok("WEST", .2)


# ---------------------------------------------------------------- first half of a day against the second

def halves(table):
    """[(block, day, {length: change of lean from the first to the second half of the day})]."""
    H = []
    for b, ds in table.items():
        for i, (date, d) in enumerate(ds):
            h = {n: v for n, v in split(d).items() if len(v[0]) >= LEAST and len(v[1]) >= LEAST}
            H.append((b, i, {n: (mean(x[1]) - mean(x[0])) * size(x) for n, x in h.items()}))
    for sea in SEAS:
        for n in LENGTHS:
            at = [h for b, _, h in H if b[0] == sea and n in h]
            s = math.sqrt(mean([h[n] ** 2 for h in at])) if at else 0
            for h in at:
                h[n] = h[n] / s if s else 0.
    return H


def size(x):
    k = 1 / (1 / len(x[0]) + 1 / len(x[1]))
    return k / (k + SHRINK / 2)


def split(d):
    """{length: (leans in the first half, leans in the second)}. Halves hold equal numbers of the day's calls."""
    marks = d.get("half")
    out = {}
    for n in LENGTHS:
        if n in d:
            out[n] = [lean(g) for g, h in zip(d[n], marks[n]) if not h], [lean(g) for g, h in zip(d[n], marks[n]) if h]
    return out


def mark_halves(rows, table):
    """Adds to each day which calls of each length belong to its second half."""
    by = collections.defaultdict(list)
    for r in rows:
        by[r.sea, r.group, r.date].append(r)
    for b, ds in table.items():
        for date, d in ds:
            calls = sorted(by[b[0], b[1], date], key=lambda c: c.order)
            marks = collections.defaultdict(list)
            for j, c in enumerate(calls):
                marks[len(c.gaps) + 1].append(j >= len(calls) // 2)
            d["half"] = dict(marks)


def move(H, rng, draws=DRAWS, keep=lambda b: True):
    """Do the changes of two lengths go together? Chance: the sign of each change is drawn again."""
    use = [h for b, _, h in H if keep(b)]
    P = [(h, p, q) for h in use for p in sorted(h) for q in sorted(h) if q - p >= APART]
    if not P:
        return 0., 1., 0
    s = sum(h[p] ** 2 + h[q] ** 2 for h, p, q in P) / 2
    r = sum(h[p] * h[q] for h, p, q in P) / s
    cells = sorted({(id(h), n) for h, p, q in P for n in (p, q)})
    at = {c: j for j, c in enumerate(cells)}
    flat = [(h[p] * h[q], at[id(h), p], at[id(h), q]) for h, p, q in P]
    hit = 0
    for _ in range(draws):
        bits = rng.getrandbits(len(cells))
        t = 0.
        for v, a, c in flat:
            t += -v if (bits >> a ^ bits >> c) & 1 else v
        hit += abs(t / s) >= abs(r) - 1e-12
    return r, (hit + 1) / (draws + 1), len({id(h) for h, _, _ in P})


def across(table, rng, draws=DRAWS):
    """Link between a length in one half of a day and another length in the other half, against other days.

    Chance: the pair of halves of each length is dealt out among the days of the block that have it."""
    X = {}
    for b, ds in table.items():
        m = []
        for _, d in ds:
            m.append({n: v for n, v in split(d).items() if len(v[0]) >= LEAST and len(v[1]) >= LEAST})
        new = [{} for _ in ds]
        for n in LENGTHS:
            at = [i for i, d in enumerate(m) if n in d]
            if len(at) < 2:
                continue
            mid = mean([(mean(m[i][n][0]) + mean(m[i][n][1])) / 2 for i in at])
            for i in at:
                new[i][n] = tuple((mean(v) - mid) * len(v) / (len(v) + SHRINK) for v in m[i][n])
        X[b] = new
    for sea in SEAS:
        for n in LENGTHS:
            at = [d for b, ds in X.items() if b[0] == sea for d in ds if n in d]
            s = math.sqrt(mean([(d[n][0] ** 2 + d[n][1] ** 2) / 2 for d in at])) if at else 0
            for d in at:
                d[n] = tuple(a / s if s else 0. for a in d[n])
    P = [(X[b][i], p, q) for b, i, p, q in pairs(X)]
    if not P:
        return 0., 0., 1., 0
    s = sum(d[p][0] ** 2 + d[p][1] ** 2 + d[q][0] ** 2 + d[q][1] ** 2 for d, p, q in P) / 2
    cross = lambda: sum(d[p][0] * d[q][1] + d[p][1] * d[q][0] for d, p, q in P) / s
    r = cross()
    same = sum(d[p][0] * d[q][0] + d[p][1] * d[q][1] for d, p, q in P) / s
    cols = []
    for b, ds in X.items():
        for n in LENGTHS:
            at = [d for d in ds if n in d]
            if len(at) > 1:
                cols.append((n, at, [d[n] for d in at]))
    hit = 0
    for _ in range(draws):
        for n, at, v in cols:
            rng.shuffle(v)
            for d, a in zip(at, v):
                d[n] = a
        hit += abs(cross()) >= abs(r) - 1e-12
    return r, same, (hit + 1) / (draws + 1), len({id(d) for d, _, _ in P})


def carry(table, X, rng, draws=DRAWS, keep=lambda b: True):
    """Is a length on one day closer to another length on a day at most NEAR days away than on a later day?

    Chance: whole days, all lengths together, change places inside their block. Returns the difference of the mean
    products, in the units of the link, its p, and the numbers of near and far pairs of days."""
    B = []
    for b, ds in X.items():
        date = [d for d, _ in table[b]]
        n = len(ds)
        near = [(i, j) for i in range(n) for j in range(i) if abs((date[i] - date[j]).days) <= NEAR]
        far = [(i, j) for i in range(n) for j in range(i) if abs((date[i] - date[j]).days) > NEAR]
        if not near or not far or not keep(b):
            continue
        M = [[None] * n for _ in ds]
        for i in range(n):
            for j in range(i):
                v = [ds[i][p] * ds[j][q] for p in ds[i] for q in ds[j] if abs(p - q) >= APART]
                M[i][j] = M[j][i] = (sum(v), len(v))
        B.append((n, near, far, M))
    if not B:
        return 0., 1., 0, 0

    def gap(orders):
        s = [0., 0, 0., 0]
        for (n, near, far, M), o in zip(B, orders):
            for k, P in ((0, near), (2, far)):
                for i, j in P:
                    a, c = M[o[i]][o[j]]
                    s[k] += a
                    s[k + 1] += c
        return s[0] / max(s[1], 1) - s[2] / max(s[3], 1)

    orders = [list(range(n)) for n, _, _, _ in B]
    r, hit = gap(orders), 0
    for _ in range(draws):
        for o in orders:
            rng.shuffle(o)
        hit += abs(gap(orders)) >= abs(r) - 1e-12
    return r, (hit + 1) / (draws + 1), sum(len(b[1]) for b in B), sum(len(b[2]) for b in B)


# ---------------------------------------------------------------- made-up worlds

def spread(table):
    """{(sea, length): (real, seen)}: variance between days of a block, sampling noise taken off, and as seen."""
    t = {}
    for sea in SEAS:
        for n in LENGTHS:
            inside = df = seen = free = noise = 0
            for b, ds in table.items():
                cells = [[lean(g) for g in d[n]] for _, d in ds if b[0] == sea and len(d.get(n, ())) >= LEAST]
                if len(cells) < 2:
                    continue
                for v in cells:
                    inside += sum((x - mean(v)) ** 2 for x in v)
                    df += len(v) - 1
                m = [mean(v) for v in cells]
                seen += sum((x - mean(m)) ** 2 for x in m)
                free += len(m) - 1
                noise += sum(1 / len(v) for v in cells) * (1 - 1 / len(cells))
            if free:
                v = seen / free
                t[sea, n] = max(v - inside / df * noise / free, 0), v
    return t


def extra(g, where, rng):
    if where == "any":
        i, u = rng.randrange(len(g)), rng.random()
        return g[:i] + [g[i] * u, g[i] * (1 - u)] + g[i + 1:]
    if where == "earlier":
        i, u = rng.randrange(max(1, len(g) - 1)), rng.random()
        return g[:i] + [g[i] * u, g[i] * (1 - u)] + g[i + 1:]
    if where == "echo":
        i = rng.randrange(len(g))
        e = min(rng.uniform(.005, .03), g[i] / 2)
        return g[:i] + [e, g[i] - e] + g[i + 1:]
    new = mean(g) * rng.uniform(.7, 1.3)
    return [new] + g if where == "before" else g + [new]


def missed(g, where, rng):
    if where == "first missed":
        return g[1:]
    if where == "last missed":
        return g[:-1]
    i = rng.randrange(len(g) - 1)
    return g[:i] + [g[i] + g[i + 1]] + g[i + 2:]


def deal(table, rng):
    """Each length of a block is handed out again among its days, the calls of one day and length staying together."""
    new = {}
    for b, ds in table.items():
        nd = [(date, {"half": {}}) for date, _ in ds]
        for n in LENGTHS:
            has = [i for i, (_, d) in enumerate(ds) if n in d]
            for at in ([i for i in has if len(ds[i][1][n]) >= LEAST], [i for i in has if len(ds[i][1][n]) < LEAST]):
                src = list(at)
                rng.shuffle(src)
                for i, j in zip(at, src):
                    nd[i][1][n] = ds[j][1][n]
                    h = ds[j][1]["half"][n]
                    nd[i][1]["half"][n] = [not x for x in h] if rng.random() < .5 else h
        new[b] = nd
    return new


def world(table, S, rng, day=0., half=0., drift=None, where=None, rate=0., bunch=1, late=False, offset=0., first=0.,
          lasting=False, middle=False):
    """A made-up world. day: true correlation of the lengths' day values. half: the same for the change inside a day.
    middle: both act on the second to last gap and not on the last.

    drift: every length wanders over the days on its own ("walk") or jumps once ("jump"). where, rate: wrong click
    counts, in a share 1/bunch of the days with bunch times the rate, late: only in the second half of the day.
    lasting: the shared day value wanders over the days instead of starting anew. offset, first: the last (first) click of all
    calls of a day is put too early or late by up to so many seconds."""
    new = deal(table, rng)
    look = (lambda g: lean(g[1:-1])) if middle else lean
    for b, ds in new.items():
        if day or drift:
            f = wander(len(ds), "walk", rng) if lasting else [rng.gauss(0, 1) for _ in ds]
            for n in LENGTHS:
                real, seen = S.get((b[0], n), (0, 1))
                at = [i for i, (_, d) in enumerate(ds) if len(d.get(n, ())) >= LEAST]
                if len(at) < 2 or not real:
                    continue
                if drift:
                    share, x = 1., wander(len(ds), drift, rng)
                else:
                    share, x = day, f
                m = {i: mean([look(g) for g in ds[i][1][n]]) for i in at}
                mid, a = mean(list(m.values())), math.sqrt((seen - share * real) / seen)
                for i in at:
                    push(ds[i][1], n, (a - 1) * (m[i] - mid) + math.sqrt(share * real) * x[i], False, middle)
        for i, (date, d) in enumerate(ds):
            if half:
                x = rng.gauss(0, 1)
                for n in LENGTHS:
                    real = S.get((b[0], n), (0, 1))[0]
                    if n in d and real:
                        push(d, n, math.sqrt(half * real) * x, True, middle)
            if offset or first:
                e, e1 = rng.uniform(-offset, offset), rng.uniform(-first, first)
                for n in LENGTHS:
                    if n in d:
                        d[n] = [[max(.005, g[0] + e1)] + g[1:-1] + [max(.005, g[-1] + e)] if len(g) > 1 else g for g in d[n]]
            if where:
                miscount(d, where, rate if bunch == 1 else rate * bunch * (rng.random() < 1 / bunch), rng, late)
    return new


def wander(n, kind, rng):
    if kind == "jump":
        cut, a, b = rng.randrange(n + 1), rng.gauss(0, 1), rng.gauss(0, 1)
        return [a if i < cut else b for i in range(n)]
    x = [rng.gauss(0, 1)]
    while len(x) < n:
        x.append(.8 * x[-1] + .6 * rng.gauss(0, 1))
    return x


def push(d, n, by, second=False, middle=False):
    k, at = math.exp(by), n - 3 if middle else n - 2
    d[n] = [g[:at] + [g[at] * k] + g[at + 1:] if not second or h else g for g, h in zip(d[n], d["half"][n])]


def miscount(d, where, rate, rng, late=False):
    """Calls with a wrong count join the next length. The day keeps its number of calls of each length."""
    step = -1 if "missed" in where else 1
    old = {n: d[n] for n in LENGTHS if n in d}
    if not rate:
        return
    for n, v in old.items():
        src = old.get(n - step)
        if src:
            share = min(1., rate * len(src) / len(v))
            hit = missed if step < 0 else extra
            d[n] = [hit(rng.choice(src), where, rng) if (h or not late) and rng.random() < share * (1 + late) else g
                    for g, h in zip(v, d["half"][n])]


WORLDS = {"nolink": {}, "day.2": dict(day=.2), "day.3": dict(day=.3), "day.4": dict(day=.4), "day.5": dict(day=.5),
          "day.4 lasting": dict(day=.4, lasting=True), "middle.3": dict(day=.3, middle=True), "middle.4": dict(day=.4, middle=True), "middle.5": dict(day=.5, middle=True),
          "walk": dict(drift="walk"), "jump": dict(drift="jump"),
          "half.2": dict(half=.2), "half.4": dict(half=.4), "half.6": dict(half=.6),
          "last10": dict(offset=.010), "last20": dict(offset=.020), "last30": dict(offset=.030), "first20": dict(first=.020)}
for w in ("any", "earlier", "echo", "before", "after", "first missed", "last missed", "inner missed"):
    for q in (2.7, 4.8):
        WORLDS[f"{w} {q}%"] = dict(where=w, rate=q / 100)
        WORLDS[f"{w} {q}% bunched"] = dict(where=w, rate=q / 100, bunch=5)
    WORLDS[f"{w} 4.8% bunched late"] = dict(where=w, rate=.048, bunch=5, late=True)


def control(table, seed, count, names):
    S, T = spread(table), spread(inner(table))
    for name in names:
        rng = random.Random(f"{seed} {name}")
        r, held, parts, moved, crossed, carried, deep = [], [], collections.Counter(), [], [], [], []
        for _ in range(count):
            w = world(table, T if WORLDS[name].get("middle") else S, rng, **WORLDS[name])
            X = values(w)
            res = judge(X, rng, 299)
            r.append(res["all"][0])
            held.append(yes(res))
            parts["p<=.05"] += res["all"][0] > 0 and res["all"][1] <= .05
            parts["p<=.01"] += res["all"][0] > 0 and res["all"][1] <= .01
            m = move(halves(w), rng, 299)
            moved.append((m[0], m[0] > 0 and m[1] <= .05))
            c = across(w, rng, 99)
            crossed.append((c[0], c[0] > 0 and c[2] <= .05))
            c = carry(w, X, rng, 99)
            carried.append((c[0], c[0] > 0 and c[1] <= .05))
            c = test(values(inner(w)), rng, 199)
            deep.append((c[0], c[0] > 0 and c[1] <= .05))
        r.sort()
        print(f"{name:24s} link {mean(r):+.3f} (5% {r[int(.05 * count)]:+.3f}, 95% {r[int(.95 * count)]:+.3f}) "
              f"p<=.05 {parts['p<=.05'] / count:.1%} p<=.01 {parts['p<=.01'] / count:.1%} YES {mean(held):.1%} | "
              f"halves move together {mean([a for a, _ in moved]):+.3f} yes {mean([b for _, b in moved]):.1%} | "
              f"across halves {mean([a for a, _ in crossed]):+.3f} yes {mean([b for _, b in crossed]):.1%} | "
              f"next days {mean([a for a, _ in carried]):+.3f} yes {mean([b for _, b in carried]):.1%} | "
              f"inner {mean([a for a, _ in deep]):+.3f} yes {mean([b for _, b in deep]):.1%}  ({count} worlds)", flush=True)


def count(rows, out, table):
    print("LEFT OUT")
    for k, v in sorted(out.items()):
        print("  ", *k, v)
    X, H = values(table), halves(table)
    print("USED BY THE MAIN TEST (days with two lengths at least two clicks apart, in a block of two such days or more)")
    for sea in SEAS:
        P = [p for p in pairs(X) if p[0][0] == sea]
        D = {(b, i) for b, i, _, _ in P}
        calls = sum(len(table[b][i][1][n]) for b, i in D for n in X[b][i])
        print(f"   {sea}: blocks {len({b for b, _ in D})}, days {len(D)}, pairs {len(P)}, calls {calls}")
        Q = [h for b, _, h in H if b[0] == sea and any(q - p >= APART for p in h for q in h)]
        print(f"   {sea}: days that can be cut in halves {len(Q)}")
    c = carry(table, {b: [{n: 1. for n in d} for d in ds] for b, ds in X.items()}, random.Random(1), 0)
    print(f"   pairs of days in blocks with near and far days: at most {NEAR} days apart {c[2]}, farther {c[3]}")
    S = spread(table)
    print("SPREAD BETWEEN DAYS OF A BLOCK, each length alone: real part of the standard deviation, share of the variance")
    for sea in SEAS:
        print("  ", sea, " ".join(f"{n}: {math.sqrt(S[sea, n][0]):.2f} ({S[sea, n][0] / S[sea, n][1]:.0%})" for n in LENGTHS if (sea, n) in S))
    T, P = spread(inner(table)), pairs(values(inner(table)))
    print(f"INNER CLICKS ONLY: blocks {len({b for b, *_ in P})}, days {len({p[:2] for p in P})}, pairs {len(P)}, by sea", dict(collections.Counter(p[0][0] for p in P)))
    for sea in SEAS:
        print("  ", sea, " ".join(f"{n}: {math.sqrt(T[sea, n][0]):.2f} ({T[sea, n][0] / T[sea, n][1]:.0%})" for n in LENGTHS if (sea, n) in T))
    g = collections.defaultdict(list)
    for r in rows:
        g[len(r.gaps) + 1].append(r.gaps[-1])
    print("MEDIAN LAST GAP, ms:", " ".join(f"{n}: {sorted(v)[len(v) // 2] * 1000:.0f}" for n, v in sorted(g.items())))


PLAUSIBLE_LOW = .09  # 95% of made-up worlds with a true link of .3 give more, see control.txt


def name(b):
    return " ".join(map(str, (b[0].title(), *b[1], *b[2:])))


def interval(X, rng, draws=2000):
    """95% range of the link when whole blocks are drawn again."""
    P = pairs(X)
    top, low = collections.Counter(), collections.Counter()
    for b, i, p, q in P:
        top[b] += X[b][i][p] * X[b][i][q]
        low[b] += (X[b][i][p] ** 2 + X[b][i][q] ** 2) / 2
    B = sorted(low, key=str)
    r = []
    for _ in range(draws):
        d = [rng.choice(B) for _ in B]
        r.append(sum(top[b] for b in d) / sum(low[b] for b in d))
    r.sort()
    return r[int(.025 * draws)], r[int(.975 * draws)]


def moved_by(rows, f):
    """The same calls with the last gap changed so that their lean is f(call)."""
    out = []
    for r in rows:
        g = r.gaps
        out.append(r._replace(gaps=g[:-1] + [mean(g[:-1]) * math.exp(f(r))]))
    return out


def tables(rows):
    t = days(rows)
    mark_halves(rows, t)
    return t


def score(rows, table, rng):
    X = values(table)
    res = judge(X, rng)
    show = lambda k, t: print(f"   {k:44s} {t[0]:+.3f}  p {t[1]:.4f}  days {t[2]}" + (f"  blocks {t[3]}" if len(t) > 3 else ""))
    print("MAIN RULE")
    for k in ("all", "without top day", "without top block", "PACIFIC", "WEST"):
        show(k, res[k])
    (b, i), share = res["top day"]
    print(f"   day with most weight: {name(b)}, {table[b][i][0]}, {share:.0%} of the link; "
          f"block with most weight: {name(res['top block'][0])}, {res['top block'][1]:.0%}")
    lo, hi = interval(X, rng)
    print(f"   95% range over blocks {lo:+.3f} to {hi:+.3f}")
    r = res["all"][0]
    print("VERDICT", "YES" if yes(res) else "NO" if r < PLAUSIBLE_LOW and (r <= 0 or res["all"][1] > .01) else "UNDECIDED")

    print("CAUSE")
    I = values(inner(table))
    show("inner clicks only", test(I, rng))
    for sea in SEAS:
        show("  " + sea, test(I, rng, keep=lambda b: b[0] == sea))
    H = halves(table)
    show("halves of a day move together", move(H, rng))
    for sea in SEAS:
        show("  " + sea, move(H, rng, keep=lambda b: b[0] == sea))
    part = [(sum(h[p] * h[q] for p in h for q in h if q - p >= APART), j) for j, (_, _, h) in enumerate(H)]
    b, i, _ = H[max(part)[1]]
    show(f"  without {name(b)}, {table[b][i][0]}", move([h for j, h in enumerate(H) if j != max(part)[1]], rng))
    a = across(table, rng)
    print(f"   {'one half of a day with the other half':44s} {a[0]:+.3f}  p {a[2]:.4f}  days {a[3]}  (same half {a[1]:+.3f})")
    c = carry(table, X, rng)
    print(f"   {'other days: near minus far':44s} {c[0]:+.3f}  p {c[1]:.4f}  pairs of days {c[2]} near, {c[3]} far")

    print("SHOWN WITHOUT A VOTE")
    for sea in SEAS:
        show(sea, test(X, rng, keep=lambda b: b[0] == sea))
    for clan in sorted({b[1][0] for b in X if b[0] == "PACIFIC"}):
        show("Pacific clan " + clan, test(X, rng, keep=lambda b: b[0] == "PACIFIC" and b[1][0] == clan))
    show("Pacific without Galapagos", test(X, rng, keep=lambda b: b[0] == "PACIFIC" and b[1][1] != "GAL"))
    show("lengths one click apart", test(X, rng, near=True))
    m = collections.defaultdict(list)
    for q in rows:
        if q.sea == "PACIFIC":
            m[q.group[0], q.kind].append(lean(q.gaps))
    m = {k: mean(v) for k, v in m.items()}
    P = [q for q in rows if q.sea == "PACIFIC"]
    show("Pacific, mean of the clan's call type taken off", test(values(tables(moved_by(P, lambda q: lean(q.gaps) - m[q.group[0], q.kind]))), rng))
    show("speed (log mean gap)", test(values(tables(moved_by(rows, lambda q: math.log(mean(q.gaps))))), rng))
    show("first gap over the mean of the later gaps", test(values(tables(moved_by(rows, lambda q: math.log(q.gaps[0] / mean(q.gaps[1:]))))), rng))
    print("   each pair of lengths:", " ".join(f"{p}-{q} {two(X, p, q)}" for p in LENGTHS for q in LENGTHS if q > p))
    print("EVERY DAY OF THE MAIN TEST: share of the link, value of each length")
    _, part = link(X, pairs(X))
    for (b, i), v in sorted(part.items(), key=lambda t: -t[1]):
        print(f"   {v / r:+.1%} {name(b)} {table[b][i][0]} " + " ".join(f"{n}:{x:+.1f}({len(table[b][i][1][n])})" for n, x in sorted(X[b][i].items())))


def two(X, p, q):
    v = [(d[p], d[q]) for ds in X.values() for d in ds if p in d and q in d]
    return f"{sum(a * b for a, b in v) / (sum(a * a + b * b for a, b in v) / 2):+.2f}({len(v)})" if v else "-"


if __name__ == "__main__":
    rows, out = load(sys.argv[1:4])
    table = tables(rows)
    if sys.argv[4] == "--count":
        count(rows, out, table)
    elif sys.argv[4] == "--control":
        control(table, sys.argv[5], int(sys.argv[6]), sys.argv[7:] or list(WORLDS))
    elif sys.argv[4] == "--rehearse":
        rng, fake = random.Random(SEED), []
        for b, ds in deal(table, rng).items():
            for date, d in ds:
                calls = [(h, n, g) for n in LENGTHS if n in d for g, h in zip(d[n], d["half"][n])]
                for j, (_, _, g) in enumerate(sorted(calls, key=lambda c: c[0])):
                    fake.append(Call(b[0], b[1], date, ("", j), g, len(g)))
        score(fake, tables(fake), rng)
    elif sys.argv[4] == "--score":
        score(rows, table, random.Random(SEED))
