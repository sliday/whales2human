"""Rebuild from CSV columns, enumerate maximum chains and classify section cuts."""

import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import challenge as ch
import turns as t


def enumerate_paths(n, m, links):
    # Suffix grid. Enumerate choices for the next A, never order skips.
    grid = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            grid[i][j] = max(
                grid[i + 1][j],
                grid[i][j + 1],
                grid[i + 1][j + 1] + int((i, j) in links),
            )
    stack = [(0, 0, ())]
    found = []
    while stack:
        i, j, path = stack.pop()
        target = grid[i][j]
        if not target:
            found.append(path)
            continue
        if grid[i + 1][j] == target:
            stack.append((i + 1, j, path))
        for k in range(j, m):
            if (i, k) in links and grid[i + 1][k + 1] + 1 == target:
                stack.append((i + 1, k + 1, path + ((i, k),)))
    assert len(set(found)) == len(found)
    return sorted(found)


OPPOSITE = ("sw100b", 1, 2, 19095873200, 19095365800, 19100435600, 19100354800)


def individual(track, plain):
    # Integral spans, direct pairwise donor comparison instead of mean products.
    values = {}
    for i in range(1, len(track)):
        prev, cur = track[i - 1 : i + 1]
        dt = cur[0] - prev[0]
        g, h = prev[3], cur[3]
        if (
            len(g + h) != 4
            or min(g + h) < 20000
            or max(g + h) > 600000
            or dt > 8000000
            or dt <= sum(g)
        ):
            continue
        ratio = F(sum(h), sum(g))
        label = 1 if ratio >= F(11, 10) else -1 if ratio <= F(10, 11) else 0
        values[i] = (label, None if plain else (sum(g) >= 300000, dt > 3000000))
    return {
        i: (s, tuple(v for v, k in values.values() if k == cell))
        for i, (s, cell) in values.items()
    }


def direct(rows, rec="", width=1500000, check=None, plain=False, veto=False):
    ordered = sorted(rows)
    roles = Counter(x[1] for x in ordered)
    if len(roles) < 2:
        return 0, 0, False
    which = tuple(
        sorted(r for _, r in sorted((-num, r) for r, num in roles.items())[:2])
    )
    a, b = ([x for x in ordered if x[1] == r] for r in which)
    edges = {}
    for j, y in enumerate(b):
        for i, x in enumerate(a):
            gap = abs(x[0] - y[0])
            if gap <= 20000 or gap > width:
                continue
            if (
                veto
                and gap <= 100000
                and len(x[3] + y[3]) == 4
                and max(abs(x[3][h] - y[3][h]) for h in [0, 1]) <= 1000
            ):
                continue
            edges[i, j] = gap
    paths = enumerate_paths(len(a), len(b), edges)
    best = min(paths, key=lambda path: (sum(map(edges.get, path)), path))
    u, v = individual(a, plain), individual(b, plain)
    data = {}
    targets = set()
    for (i, (sx, dx)), (j, (sy, dy)) in product(u.items(), v.items()):
        if (i, j) not in edges or (i - 1, j - 1) not in edges:
            continue
        if (
            a[i - 1][0] + sum(a[i - 1][3]) >= b[j][0]
            or b[j - 1][0] + sum(b[j - 1][3]) >= a[i][0]
        ):
            continue
        counts = Counter(q * h for q, h in product(dx, dy))
        data[i, j] = (
            sx * sy,
            F(counts[1] - counts[-1], counts.total()),
            len(counts) > 1,
        )
        if (rec[:6], *which, a[i - 1][0], b[j - 1][0], a[i][0], b[j][0]) == OPPOSITE:
            targets.add((i, j))

    def retained(path):
        return {
            curr
            for prev, curr in pairwise(path)
            if curr in data and prev == (curr[0] - 1, curr[1] - 1)
        }

    def total(keys):
        return sum((data[e][0] - data[e][1] for e in keys), F())

    if check is not None:
        assert check.roles == which and edges == check.links
        for track, orig in ((a, check.a), (b, check.b)):
            assert [(x[0], x[2], x[3]) for x in track] == [
                (y.t, y.row, y.gaps) for y in orig
            ]
        assert data == {e: (x.obs, x.ref, x.move) for e, x in check.data.items()}
        z = check.answer
        uses = list(map(retained, paths))
        vals = list(map(total, uses))
        assert (len(paths), best, min(vals), max(vals)) == (
            z.count,
            z.path,
            z.low,
            z.high,
        )
        assert {e: sum(e in keys for keys in uses) for e in data} == z.use
        taken = []
        for i in range(len(a)):
            candidates = [
                (d, j)
                for (h, j), d in edges.items()
                if i == h and (not taken or j > taken[-1][1])
            ]
            if candidates:
                taken.append((i, min(candidates)[1]))
        for name, items in [
            ("local", set(data)),
            ("whole", retained(best)),
            ("greedy", retained(taken)),
        ]:
            ns = Counter(data[e][0] for e in items)
            assert check.scores[name] == (
                ns[1],
                ns[-1],
                ns[0],
                sum(data[e][1] for e in items),
                sum(data[e][2] for e in items),
            )
    return len(data), total(retained(best)), bool(targets & retained(best))


def pivots(table):
    out = []
    for j in range(len(next(iter(table)))):
        down = up = change = 0
        for mask, (x, hit) in table.items():
            if mask[j]:
                continue
            y, h = table[(*mask[:j], True, *mask[j + 1 :])]
            down += int(y < 0 < x)
            up += int(y > 0 > x)
            change += int(h != hit)
        out.append((down, up, change))
    return out


def classify(raw):
    tags = {f"sw{d}": g for g in t.LATE for d in g.split("+")}
    labels = []
    items = {}
    for rec, seq in sorted(raw.items()):
        if rec[:6] not in tags:
            continue
        rows = sorted(seq)
        cuts = [i for i in range(1, len(rows)) if rows[i][0] - rows[i - 1][0] > 8000000]
        lookup = {}
        for mask in product([False, True], repeat=len(cuts)):
            stops = (
                [0]
                + [idx for idx, apply in zip(cuts, mask, strict=True) if apply]
                + [len(rows)]
            )
            lookup[mask] = [direct(rows[u:v], rec) for u, v in pairwise(stops)]
        items[rec] = (len(labels), len(cuts), lookup)
        labels.extend(
            (rec, rows[i - 1][2], rows[i][2], rows[i][0] - rows[i - 1][0]) for i in cuts
        )
    values = {}
    for mask in product([False, True], repeat=len(labels)):
        num = Counter()
        den = Counter()
        included = 0
        for rec, (j, m, look) in items.items():
            k = tags[rec[:6]]
            for size, score, hit in look[mask[j : j + m]]:
                num[k] += score
                den[k] += size
                included += hit
        assert included <= 1 and all(den[k] > 0 for k in t.LATE)
        values[mask] = (
            sum(F(num[k], den[k]) for k in t.LATE) / len(t.LATE),
            bool(included),
        )
    return labels, values


def rawrows(text):
    it = csv.reader(text.splitlines())
    fields = next(it)
    records = defaultdict(list)

    def us(x):
        return round(F(x or "0") * 1000000)

    for i, line in enumerate(it, 2):
        row = dict(zip(fields, line, strict=True))
        g = tuple(us(row[f"ICI{j}"]) for j in (1, 2) if int(row["nClicks"]) > j)
        records[row["REC"]].append((us(row["TsTo"]), int(row["Whale"]), i, g))
    return records


def verify(root):
    sources = t.load(root)
    manifest = Path(__file__).with_name("inputs.tsv").read_text().splitlines()
    for rows, line in zip(sources, manifest, strict=True):
        digest, name, _ = line.split("\t")
        blob = (root / name).read_bytes()
        assert sha256(blob).hexdigest() == digest
        raw = rawrows(blob.decode("utf-8-sig"))
        assert raw == {
            r: [(x.t, k, x.row, x.gaps) for k, x in seq] for r, seq in rows.items()
        }
        checks = 0
        for options in ({}, {"plain": True}, {"veto": True}, {"two": True}):
            for groups in [t.LATE] if options else [t.EARLY, ("090a",), t.LATE]:
                selected, _ = t.panel(rows, groups, **options)
                tags = {"sw" + d for g in groups for d in g.split("+")}
                expected = sorted(
                    k
                    for k, seq in raw.items()
                    if k[:6] in tags
                    and 2
                    <= len({x[1] for x in seq})
                    <= (2 if "two" in options else 1000)
                )
                assert expected == sorted(c.rec for c in ch.allclips(selected))
                for c in ch.allclips(selected):
                    direct(
                        raw[c.rec],
                        c.rec,
                        check=c,
                        plain="plain" in options,
                        veto="veto" in options,
                    )
                    checks += 1
        p, _ = t.panel(rows, t.LATE)
        gates = 0
        for w, q, _ in ch.bands(p):
            gates += 1
            for c in ch.allclips(q):
                direct(raw[c.rec], c.rec, w, c)
        labels, values = classify(raw)
        assert sorted(x for x, _ in values.values()) == sorted(
            ch.envelope(rows).values()
        )
        print(
            name,
            sum(map(len, raw.values())),
            "rows",
            checks,
            "clip comparisons",
            gates,
            "gates",
            len(values),
            "partitions",
        )
        for hit in (False, True):
            current = [x for x, h in values.values() if hit == h]
            print(
                "opposing step",
                hit,
                "neg zero pos",
                sum(x < 0 for x in current),
                current.count(0),
                sum(x > 0 for x in current),
            )
        print("boundary row IDs gap-us | pos-to-neg neg-to-pos inclusion-flips")
        for label, counts in zip(labels, pivots(values), strict=True):
            print(*label, "|", *counts)
    print("OK")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    verify(Path(sys.argv[1]))
