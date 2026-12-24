"""Check B of plan.md (first half of a day against the second) for lengths ONE click apart. Chosen AFTER the score,
asked for by @solucas1 in the review of #2617. Standard library only, fixed seeds, the same output in every run.

  python3 -I halves.py PACIFIC.csv CARIBBEAN.xlsx MEDITERRANEAN.csv
"""
import collections, csv, math, os, random, re, sys, zipfile
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day_style as d  # noqa: E402

DRAWS = 9999
clan = lambda b: (b[0], b[1][0]) if b[0] == "PACIFIC" else (b[0],)


def cut(table, least=d.LEAST):
    """[(block, day, {length: (leans of the first half, leans of the second)})], lengths with enough calls in both."""
    return [(b, i, {n: v for n, v in d.split(day).items() if min(map(len, v)) >= least})
            for b, ds in table.items() for i, (_, day) in enumerate(ds)]


def change(C, own=False):
    """Check B: change of the mean lean from half to half, weighed and scaled as in the plan (own: by clan, not by sea)."""
    H = [(b, i, {n: (d.mean(v[1]) - d.mean(v[0])) * d.size(v) for n, v in h.items()}) for b, i, h in C]
    unit(H, clan if own else lambda b: b[0], lambda x: x * x, lambda x, s: x / s)
    return [(b, i, {n: (0., x) for n, x in h.items()}) for b, i, h in H]


def level(C):
    """The daily values of the plan for each half by itself: first halves against the first halves of the block's other days,
    second against second. A length needs two such days in the block."""
    H = [(b, i, dict(h)) for b, i, h in C]
    at = collections.defaultdict(list)
    for b, _, h in H:
        for n in h:
            at[b, n].append(h)
    for (b, n), days in at.items():
        if len(days) < 2:
            del days[0][n]
            continue
        mid = [d.mean([d.mean(h[n][k]) for h in days]) for k in (0, 1)]
        for h in days:
            h[n] = tuple((d.mean(v) - m) * len(v) / (len(v) + d.SHRINK) for v, m in zip(h[n], mid))
    unit(H, lambda b: b[0], lambda x: (x[0] ** 2 + x[1] ** 2) / 2, lambda x, s: (x[0] / s, x[1] / s))
    return H


def unit(H, key, square, over):
    at = collections.defaultdict(list)
    for b, _, h in H:
        for n in h:
            at[key(b), n].append(h)
    for (_, n), days in at.items():
        s = math.sqrt(d.mean([square(h[n]) for h in days])) or 1.
        for h in days:
            h[n] = over(h[n], s)


def test(H, rng, near=True, draws=DRAWS):
    """Same half minus different halves; for changes this is the link of check B. Chance: halves of each length change places."""
    P = [(j, p, q) for j, (_, _, h) in enumerate(H) for p in sorted(h) for q in sorted(h) if (q - p == 1 if near else q - p >= d.APART)]
    if not P:
        return dict(r=0., p=1., days=0, pairs=0)
    v = lambda j, n: H[j][2][n]
    s = sum(sum(x * x for x in v(j, p) + v(j, q)) for j, p, q in P) / 2
    same = sum(v(j, p)[0] * v(j, q)[0] + v(j, p)[1] * v(j, q)[1] for j, p, q in P) / s
    other = sum(v(j, p)[0] * v(j, q)[1] + v(j, p)[1] * v(j, q)[0] for j, p, q in P) / s
    r, cells, flat = same - other, {}, []
    part, low = collections.Counter(), collections.Counter()
    for j, p, q in P:
        x = (v(j, p)[0] - v(j, p)[1]) * (v(j, q)[0] - v(j, q)[1]) / s
        flat.append((x, cells.setdefault((j, p), len(cells)), cells.setdefault((j, q), len(cells))))
        part[j] += x
        low[j] += sum(x * x for x in v(j, p) + v(j, q)) / 2 / s
    hit = up = 0
    for _ in range(draws):
        bits = rng.getrandbits(len(cells))
        t = sum(-x if (bits >> a ^ bits >> c) & 1 else x for x, a, c in flat)
        hit += abs(t) >= abs(r) - 1e-12
        up += t >= r - 1e-12
    return dict(r=r, p=(hit + 1) / (draws + 1), up=(up + 1) / (draws + 1), same=same, other=other, days=len(part), pairs=len(P), part=part, low=low)


def through(H, rng, draws=DRAWS):
    """Does the link hold from one half to the other? Chance: each length, both halves together, goes to another day of the block."""
    H = [(b, i, dict(h)) for b, i, h in H]
    P = [(h, p, p + 1) for _, _, h in H for p in sorted(h) if p + 1 in h]
    s = sum(sum(x * x for x in h[p] + h[q]) for h, p, q in P) / 2
    now = lambda: sum(h[p][0] * h[q][1] + h[p][1] * h[q][0] for h, p, q in P) / s
    r, hit, at = now(), 0, collections.defaultdict(list)
    for b, _, h in H:
        for n in h:
            at[b, n].append(h)
    cols = [(n, days, [h[n] for h in days]) for (_, n), days in at.items()]
    for _ in range(draws):
        for n, days, v in cols:
            rng.shuffle(v)
            for h, x in zip(days, v):
                h[n] = x
        hit += abs(now()) >= abs(r) - 1e-12
    return r, (hit + 1) / (draws + 1)


def spread(H, t, rng, draws=4000):
    """95% range when whole blocks are drawn again."""
    a, c = collections.Counter(), collections.Counter()
    for j in t["part"]:
        a[H[j][0]] += t["part"][j]
        c[H[j][0]] += t["low"][j]
    B, r = sorted(c, key=str), []
    for _ in range(draws):
        k = [rng.choice(B) for _ in B]
        r.append(sum(a[b] for b in k) / sum(c[b] for b in k))
    r.sort()
    return r[int(.025 * draws)], r[int(.975 * draws)], len(B)


def show(name, H, rng, near=True, full=False):
    t = test(H, rng, near)
    if not t["pairs"]:
        return print(f"   {name}: none")
    lo, hi, blocks = spread(H, t, rng)
    print(f"   {name:46s} {t['r']:+.3f} ({lo:+.3f} to {hi:+.3f})  p {t['p']:.4f}, one-sided {t['up']:.4f}  days {t['days']} blocks {blocks} pairs {t['pairs']}"
          + (f"  same half {t['same']:+.3f}, other half {t['other']:+.3f}" if full else ""), flush=True)
    return t


def miscount(table, where, rate, rng, bunch=1):
    """No link, then wrong click counts: a call joins the next length with the rhythm of a call of the SAME half of that day.
    (The made-up worlds of day_style.py take the call from the whole day, so they cannot make a link inside a day.)"""
    W, step = d.deal(table, rng), -1 if "missed" in where else 1
    change_ = d.missed if step < 0 else d.extra
    for ds in W.values():
        for _, day in ds:
            q = rate * bunch * (rng.random() < 1 / bunch) if bunch > 1 else rate
            old = {(n, k): [g for g, h in zip(day[n], day["half"][n]) if h == k] for n in d.LENGTHS if n in day for k in (False, True)}
            for n in d.LENGTHS:
                if n in day:
                    new = []
                    for g, k in zip(day[n], day["half"][n]):
                        src = old.get((n - step, k))
                        share = min(1., q * len(src) / len(old[n, k])) if src else 0
                        new.append(change_(rng.choice(src), where, rng) if rng.random() < share else g)
                    day[n] = new
    return W


def caribbean_recordings(path):
    """{number of the call: name of the recording}, sheet FULL."""
    z, ns = zipfile.ZipFile(path), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    text = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    out, head = {}, None
    for _, el in ET.iterparse(z.open("xl/worksheets/sheet2.xml")):
        if el.tag == ns + "row":
            v = {re.match("[A-Z]+", c.get("r"))[0]: (text[int(x.text)] if c.get("t") == "s" else x.text) for c in el for x in [c.find(ns + "v")] if x is not None}
            el.clear()
            if head is None:
                head = {name: k for k, name in v.items()}
            else:
                out[int(float(v[head["coda#"]]))] = v.get(head["REC"], "")
    return out


def main():
    rows, _ = d.load(sys.argv[1:4])
    table = d.tables(rows)
    rng, C = random.Random(2617), cut(table)
    sea = lambda H, s: [h for h in H if h[0][0] == s]

    print("1. CHECK B FOR LENGTHS ONE CLICK APART: do the changes from the first to the second half of a day go together?")
    B = change(C)
    t = show("all seas", B, rng)
    for s in d.SEAS:
        show("  " + s, sea(B, s), rng)
    show("two clicks apart or more, as in result.txt", B, rng, near=False)
    where = lambda j: f"{d.name(B[j][0])} {table[B[j][0]][B[j][1]][0]}"
    top = t["part"].most_common(3)
    for j, x in top[:2]:
        show(f"  without {where(j)} ({x / t['r']:.0%})", [h for k, h in enumerate(B) if k != j], rng)
    show("  without the three days that add most", [h for k, h in enumerate(B) if k not in dict(top)], rng)
    runs = collections.Counter()
    for j, x in t["part"].items():
        runs[B[j][0]] += x
    b, x = runs.most_common(1)[0]
    show(f"  without block {d.name(b)} ({x / t['r']:.0%})", [h for h in B if h[0] != b], rng)
    show("  each clan by its own spread", change(C, True), rng)
    for c in sorted({clan(b) for b, _, _ in B if b[0] == "PACIFIC"}):
        show("  Pacific clan " + c[1], [h for h in B if clan(h[0]) == c], rng)
    show("  five calls or more in each half", change(cut(table, 5)), rng)

    # The plan says "in the order of the table", the program sorts by the number of the call.
    byrow = d.tables([r._replace(order=(j,)) for j, r in enumerate(rows)])
    R = cut(byrow)
    differ = sum(x[1]["half"] != y[1]["half"] for b in table for x, y in zip(table[b], byrow[b]))
    print(f"   halves by the row of the table and not by the number of the call; days cut differently: {differ} of {sum(map(len, table.values()))}")
    show("  all seas", change(R), rng)
    show("  two clicks apart or more", change(R), rng, near=False)

    print("2. THE SAME AS @solucas1 DID IT: daily values of each half; same half minus different halves")
    L = level(C)
    show("all seas", L, rng, full=True)
    for s in d.SEAS:
        t = show("  " + s, sea(L, s), rng, full=True)
        if s == "PACIFIC":
            H = sea(L, s)
            top = [j for j, _ in t["part"].most_common(3)]
            for k in (1, 3):
                show(f"    without the {k} day(s) that add most", [h for j, h in enumerate(H) if j not in top[:k]], rng, full=True)
    show("two clicks apart or more", L, rng, near=False, full=True)
    for name, H in [("all seas", L)] + [("  " + s, sea(L, s)) for s in d.SEAS]:
        print(f"   {name}: link of one half with the OTHER half, one click apart %+.3f, p %.4f (days dealt out)" % through(H, rng), flush=True)
    alone = random.Random(3)                       # its own numbers, so that this line changes no other
    t = test(L, alone, near=False)
    j, x = t["part"].most_common(1)[0]
    show(f"two or more apart, without {d.name(L[j][0])} {table[L[j][0]][L[j][1]][0]} ({x / t['r']:.0%})", [h for k, h in enumerate(L) if k != j], alone, near=False, full=True)
    show("Pacific, halves by the row of the table", sea(level(R), "PACIFIC"), rng, full=True)

    print("3. CAN WRONG CLICK COUNTS MAKE IT? made-up days without any link, or with one, 200 each; check B, one click apart, all seas")
    S = d.spread(table)
    plant = lambda half: lambda: d.world(table, S, rng, half=half)
    wrong = lambda w, q, k: lambda: miscount(table, w, q, rng, k)
    worlds = [("no link, counts right", plant(0.)), ("true change of .2 inside the day", plant(.2)), ("true change of .4 inside the day", plant(.4))]
    for w in ("any", "before", "echo", "first missed"):
        for q, k in ((.048, 1), (.048, 5), (.2, 1)):
            worlds.append((f"no link, {w} in {q:.1%} of calls{', on one day in five' if k > 1 else ''}", wrong(w, q, k)))
    for name, make in worlds:
        r, yes = [], 0
        for _ in range(200):
            q = test(change(cut(make())), rng, draws=199)
            r.append(q["r"])
            yes += q["r"] > 0 and q["p"] <= .05
        r.sort()
        print(f"   {name:58s} mean {d.mean(r):+.3f}, 5% to 95% {r[10]:+.3f} to {r[189]:+.3f}, highest {r[-1]:+.3f}; p <= .05 in {yes / 200:.1%}", flush=True)

    print("4. WHAT THE PACIFIC TABLE KNOWS ABOUT RECORDINGS (all dated rows)")
    raw = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
    print("   columns that are not gaps:", ", ".join(k for k in raw[0] if not k.startswith("ICI")))
    day = collections.defaultdict(list)
    for r in raw:
        if len(r["date"]) == 10:
            c = r["coda_number"]
            day[r["date"], r["loc"]].append((re.sub(r"\d", "", c), int(re.sub(r"\D", "", c) or 0), r["latitude"], r["longitude"]))
    many = whole = calls = 0
    jumps = set()
    for k, v in day.items():
        v.sort()
        p = [x[2:] for x in v]
        if len(set(p)) > 1:
            many += 1
            calls += len(v)
            whole += 1 + sum(a != b for a, b in zip(p, p[1:])) == len(set(p))
        if any(a[0] != b[0] or b[1] - a[1] > 1000 for a, b in zip(v, v[1:])):
            jumps.add(k)
    print(f"   days {len(day)}; with more than one position {many} ({calls} of {sum(map(len, day.values()))} calls); of these, in number order each position is one unbroken stretch on {whole}")
    print(f"   days whose numbers jump by more than 1,000 or change their letters: {len(jumps)}")
    J = lambda h: (str(table[h[0]][h[1]][0]), h[0][1][1]) in jumps
    show("Pacific, check B, days without such a jump", [h for h in sea(B, "PACIFIC") if not J(h)], rng)
    show("Pacific, check B, days with such a jump", [h for h in sea(B, "PACIFIC") if J(h)], rng)
    at = {(k, x[:2]): x[2:] for k, v in day.items() for x in v}
    rec = caribbean_recordings(sys.argv[2])
    part = {"PACIFIC": ("positions", lambda r: at[(str(r.date), r.group[1]), r.order]),
            "CARIBBEAN": ("recordings (column REC)", lambda r: rec[r.order[1]]), "GREECE": ("recordings (column file)", lambda r: r.order[0])}
    print("   days of one group on which two lengths one click apart have 3 calls each in two parts of the day or more:")
    for s, (name, f) in part.items():
        n = collections.Counter(((r.group, r.date), f(r), len(r.gaps)) for r in rows if r.sea == s)
        good = collections.Counter((k, m) for (k, x, m), v in n.items() if v >= d.LEAST and n[k, x, m + 1] >= d.LEAST)
        print(f"     {s}, parts are {name}: {len({k for (k, _), v in good.items() if v > 1})}")


if __name__ == "__main__":
    main()
