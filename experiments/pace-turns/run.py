"""Rebuild the role-labelled samples from the pinned external inputs."""
from collections import Counter, defaultdict, namedtuple
import csv
from datetime import date, timedelta
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from math import log, fsum
from pathlib import Path
from statistics import mean, median
import sys

import xlrd


def verified(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check input version of {path.name}")
    return path


tags = {2014: "sw106a sw114b sw119a", 2015: "sw061b sw078a sw085a sw090a sw091b sw097a sw100b",
        2016: "sw103a sw115b sw133a sw134a", 2018: "sw140b sw143a"}
days = {t: date(y, 1, 1) + timedelta(days=int(t[2:5])-1) for y, s in tags.items() for t in s.split()}
Call = namedtuple("Call", "day unit rec row role start span n shape label")
root = Path(sys.argv[1])
stats = defaultdict(Counter)
pool = defaultdict(list)


def tick(x):
    return round(D(str(x))*10**7)


def enter(src, day, unit, rec, index, role, start, n, gaps, label=""):
    if not (3 <= n <= 10 and unit and rec) or (src == "S19A" and not label):
        stats[src]["metadata or count"] += 1
        return
    g = [tick(x) for x in gaps]
    if len(g) != n-1 or min(g) <= 0:
        stats[src]["gaps"] += 1
        return
    shape = tuple(2*x >= 3*median(g[:j]+g[j+1:]) for j, x in enumerate(g))
    call = Call(day, unit, rec, index, role, start, sum(g), n, shape, label)
    pool[src, day, tuple(g)].append(call)


def tags_and_sheets():
    src = "S19A"
    table = verified(root/src/"roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            stats[src]["rows"] += 1
            t = r["Tag"]
            if t not in days:
                stats[src]["off panel"] += 1
                continue
            w = int(r["Whale"] or 0)
            ok = (w == 1 and r["Focal"] == "1.0") or (w > 1 and r["Focal"] == "0.0")
            n = int(r["nClicks"])
            enter(src, days[t], r["Unit"], r["REC"], i, w if ok else 0, tick(r["TsTo"]), n,
                  (r.get("ICI"+str(j)) or 0 for j in range(1, n)), r["guy_coda_type"])
    src = "S04"
    manifest = Path("experiments/inputs.sha256").read_text(encoding="utf-8")
    rows = sorted(s for s in manifest.splitlines() if "  S04/" in s and s.endswith(".xls"))
    digest = sha256(("\n".join(rows) + "\n").encode()).hexdigest()
    if len(rows) != 27 or digest != "31d2cf60bea1a9126b5db85d24fadb79bc371c70f48be9350a849ca5fc216f8a":
        raise ValueError("Check the S04 workbook list")
    sheets = [s.split() for s in rows]
    for h, name in sheets:
        path = verified(root/name, h)
        rec = path.stem
        t = rec[:6]
        clip = int(rec.split("_")[-1])
        ws = xlrd.open_workbook(str(path)).sheet_by_name("Sheet1")
        stats[src]["rows"] += ws.nrows-1
        if t not in days or clip in ({7, 8, 27, 28, 30, 31, 33, 36, 38} if t == "sw140b" else {8}):
            stats[src]["off panel"] += ws.nrows-1
            continue
        stats[src]["sheets"] += 1
        for i in range(1, ws.nrows):
            count, focal, _, _, *cells = ws.row_values(i)
            n = int(count)
            times = [D(str(x)) for x in cells[:n]]
            assert n == count and len(times) == n
            enter(src, days[t], t, rec, i+1, {0: 2, 1: 1}.get(focal, 0), tick(times[0]), n,
                  (b-a for a, b in zip(times, times[1:])))


def clean():
    result = []
    for (src, day, gaps), group in pool.items():
        call = group[0]
        if len(group) != 1:
            stats[src]["duplicates"] += len(group)
        elif not call.role:
            stats[src]["unassigned"] += 1
        else:
            stats[src]["calls"] += 1
            stats[src]["clicks"] += call.n
            result.append(call)
    for src, counts in stats.items():
        print(src, counts, "dates", len({d for s, d, g in pool if s == src}))
    return sorted(result)

def triples(streams, reverse, horizon, strict, year):
    screen = Counter()
    blocks = defaultdict(list)
    for (d, unit, rec), rows in streams.items():
        if year == "tags" and d.year == 2018 or year == "May" and d.year != 2018:
            continue
        roles = sorted({r.role for r in rows if r.role > 1})
        for a in rows:
            if (a.role == 1) != reverse:
                continue
            for b in roles if reverse else [1]:
                screen["candidates"] += 1
                close = [r for r in rows if r.role == b and r.n == a.n
                         and abs(r.start-a.start) <= horizon*10**7]
                left = [r for r in close if r.start < a.start]
                right = [r for r in close if r.start > a.start]
                if not left or not right:
                    screen["missing flank"] += 1
                    continue
                first = max(left, key=lambda c: c.start)
                last = min(right, key=lambda c: c.start)
                if sum(r.start in (first.start, a.start, last.start) for r in close) != 2:
                    screen["ties"] += 1
                    continue
                if first.start+first.span >= a.start or a.start+a.span >= last.start:
                    screen["overlap"] += 1
                    continue
                if strict and not (first.shape == a.shape == last.shape):
                    screen["different form"] += 1
                    continue
                key = d, unit, rec, a.role, b, a.n, a.shape if strict else None
                blocks[key].append((first, a, last))
    print(year, "reverse", int(reverse), horizon, "shape", int(strict), screen)
    return blocks


def gain(u, v, anchor):
    return abs(log(u.span/anchor.span))-abs(log(v.span/anchor.span))


def daily(rows):
    return [mean(values) for values in rows.values()]


def evaluate(blocks):
    raw, actual, decoy, delta, improve = [defaultdict(list) for _ in range(5)]
    paired = set()
    for group in blocks.values():
        for u, a, v in group:
            d = a.day
            change = gain(u, v, a)
            raw[d].append(change)
            if len(group) < 2:
                continue
            paired.update([u, a, v])
            other = mean(gain(u, v, c) for _, c, _ in group if c != a)
            actual[d].append(change)
            decoy[d].append(other)
            delta[d].append(change-other)
            improve[d].append(0.5 if change == 0 else int(change > 0))
            if "--cases" in sys.argv:
                print("case", d, a.rec, u.row, a.row, v.row, u.span, a.span, v.span, change, other)
    if not raw:
        print("empty")
        return
    print("all", len(raw), sum(map(len, raw.values())), mean(daily(raw)),
          "groups", len(blocks), "comparable", sum(len(g) >= 2 for g in blocks.values()))
    if not delta:
        print("no controls")
        return
    for d in sorted(delta):
        print("day", d, len(raw[d]), len(delta[d]),
              *("%.9f" % mean(t[d]) for t in (actual, decoy, delta, improve)))
    vals = daily(delta)
    tail = sum(fsum(s*x for s, x in zip(sign, vals)) >= fsum(vals)-1e-12
               for sign in product((-1, 1), repeat=len(vals)))
    leave = [mean(vals[:i]+vals[i+1:]) for i in range(len(vals)) if len(vals) > 1]
    print("matched", len(vals), sum(map(len, delta.values())), "calls", len(paired),
          "clicks", sum(a.n for a in paired), "closer", Counter(x for row in improve.values() for x in row))
    print("observed control difference closer pooled-difference",
          *("%.9f" % mean(daily(t)) for t in (actual, decoy, delta, improve)),
          "%.9f" % mean(x for row in delta.values() for x in row))
    print("omit", min(leave, default=None), max(leave, default=None), "flips", tail, 2**len(vals))


tags_and_sheets()
streams = defaultdict(list)
for call in clean():
    streams[call.day, call.unit, call.rec].append(call)
for mode in [(False, 10, False, "all"), (False, 10, False, "tags"), (False, 10, False, "May"),
             (True, 10, False, "tags"), (False, 5, False, "all"), (False, 10, True, "all")]:
    evaluate(triples(streams, *mode))
