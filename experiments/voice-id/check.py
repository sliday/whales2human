"""Second construction from source rows, then compare individual keys and choices."""

import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, groupby
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
T = 10**7


def audit_files(root):
    for manifest in ["inputs.tsv", "may.tsv"]:
        for line in (HERE / manifest).read_text().splitlines():
            h, n, _ = line.split("\t")
            with (root / n).open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != h:
                    raise ValueError(n)


def dp(q):
    # Test one interior point in every interval between consecutive distinct cuts.
    # The state is the highest allowed value of four times corrected X.
    grid = sorted({k for _, a, b, _ in q for k in (2 * (a + b) - 1, 2 * (a + b) + 1)})
    best = [0] * len(grid)
    for _, items in groupby(sorted(q), key=lambda z: z[0]):
        batch = list(items)
        for i, g in enumerate(grid):
            best[i] += sum(
                abs(g - 4 * w) < abs(g - 4 * (a + b - w)) for _, a, b, w in batch
            )
        best = list(accumulate(best, max))
    return max(best, default=0)


def cmp(a, b):
    return "=" if a == b else "A" if a < b else "B"


def choose(a, b, x):
    if x is None:
        return None, None
    da, db = abs(a - x), abs(b - x)
    return (
        cmp(da, db),
        "A"
        if da <= 50000 and db >= 100000
        else "B"
        if db <= 50000 and da >= 100000
        else "-",
    )


def timing(g, h, x):
    return cmp(abs(g[0] - x[0]) + abs(g[1] - x[1]), abs(h[0] - x[0]) + abs(h[1] - x[1]))


def windows(records):
    # Each record: id -> (REC, tick, gap list, role); one tag or one May sheet.
    times = Counter(r[1] for r in records.values())
    last = -1
    ids = sorted(records, key=lambda k: records[k][1])
    for j in range(2, len(ids)):
        key = tuple(ids[j - 2 : j + 1])
        a, b, x = [records[k] for k in key]
        if len({a[0], b[0], x[0]}) != 1 or a[3] == b[3]:
            continue
        if any(
            times[r[1]] > 1 or len(r[2]) < 2 or min(r[2][:2]) <= 0 for r in (a, b, x)
        ):
            continue
        if max(b[1] - a[1], x[1] - b[1]) > 8 * T:
            continue
        if max(a[1] + sum(a[2][:2]), b[1] + sum(b[2][:2])) >= x[1]:
            continue
        free = j - 2 > last
        if free:
            last = j
        t = timing(a[2], b[2], x[2])
        target = {a[3]: "A", b[3]: "B"}.get(x[3], "O")
        yield key, free, t, target


def parse(root):
    def table(n):
        with (root / n).open(encoding="utf-8-sig", newline="") as f:
            return dict(enumerate(csv.DictReader(f), 2))

    def key(r, tag=False):
        return r["Tag"] if tag else r["REC"], Decimal(r["TsTo"])

    def gaps(r, n):
        return [round(Decimal(r[f"ICI{i}"]) * T) for i in range(1, n)]

    src = table("dialogues.csv")
    ret = table("retag.csv")
    index = defaultdict(list)
    counts = Counter((r["REC"][:6], Decimal(r["TsTo"])) for r in src.values())
    for j, r in ret.items():
        for alias in (True, False):
            index[alias, key(r, alias)].append(j)
    tags = defaultdict(dict)
    base = {}
    extra = {}
    joins = {}
    for i, r in src.items():
        rec, t = key(r)
        tag = rec[:6]
        n = int(r["nClicks"])
        g = gaps(r, n)
        tags[tag][i] = (rec, round(t * T), g, r["Whale"])
        if n < 3:
            continue
        options = index[False, (rec, t)]
        alias = not options
        if alias and counts[tag, t] == 1:
            options = index[True, (tag, t)]
        if len(options) != 1:
            continue
        j = options[0]
        z = ret[j]
        if int(z["nClicks"]) != n:
            continue
        m = n if alias else 3
        if any(not z[f"ICI{k}"] for k in range(1, m)):
            continue
        if max(abs(a - b) for a, b in zip(g[: m - 1], gaps(z, m), strict=True)) > 1000:
            continue
        if not alias:
            joins[i] = j
        vals = [Decimal(z[c] or "0") for c in ("IPI1", "IPI2", "IPI3")]
        if all(u.is_finite() and u > 0 and u != 65535 for u in vals):
            (extra if alias else base)[i] = round(sorted(vals)[1] * 10**6)
    return tags, base, extra, joins


def pairs(tags):
    # Work in reverse clock direction and remove each vote from the full histogram.
    pairs = []
    bad = set()
    for u, src in tags.items():
        times = sorted(
            (t, i, k)
            for i, (_, start, g, _) in src.items()
            for k, t in enumerate(accumulate(g, initial=start))
        )
        for j, (t, i, k) in enumerate(times):
            z = j - 1
            while z >= 0 and t - times[z][0] <= 20000:
                _, h, p = times[z]
                if i != h:
                    if k < 3:
                        bad.add(i)
                    if p < 3:
                        bad.add(h)
                z -= 1
        for v, dest in tags.items():
            if v >= u or u[:5] != v[:5]:
                continue
            votes = {}
            for i, (_, t, g, _) in src.items():
                if len(g) < 2 or min(g) <= 0:
                    continue
                for j, (_, s, h, _) in dest.items():
                    if len(g) != len(h) or min(h) <= 0:
                        continue
                    e = max(abs(a - b) for a, b in zip(g, h, strict=True))
                    if e < 20000:
                        votes[i, j] = (s - t, e, round(Decimal(s - t) / T))
            c = Counter(x[2] for x in votes.values())

            def wins(hist):
                return [
                    d for d, n in hist.items() if n >= 5 and n == max(hist.values())
                ]

            w = wins(c)
            if len(w) != 1:
                continue
            for (i, j), (delta, e, sec) in votes.items():
                if abs(delta - T * w[0]) <= 15_000_000:
                    pairs.append((i, j, e < 10000 and wins(c - Counter([sec])) == w))
    mult = Counter(t for i, j, _ in pairs for t in [i, j])
    links = {}
    strict = set()
    for i, j, ok in pairs:
        if mult[i] == mult[j] == 1:
            links.update({i: j, j: i})
            if ok:
                strict.update([i, j])
    return links, strict, bad


def query_views(rows, p, focal):
    """Post hoc: count each query view once, then filter whole X links."""
    links = {tuple(sorted(r.ids[2:])) for r in rows}
    views = {i for link in links for i in link}
    assert len(views) == 2 * len(links)
    low = {i for i in views if p[i] < 2_000_000}
    labels = {"0.0": "other", "1.0": "wearer"}
    role = {i: labels.get(focal[i], "unknown") for i in views}
    counts = []
    for label in ("other", "wearer", "unknown"):
        group = {i for i in views if role[i] == label}
        counts.append((len(low & group), len(group)))
    sides = Counter()
    for i, j in links:
        if (i in low) != (j in low):
            a, b = (i, j) if i in low else (j, i)
            sides[role[a], role[b]] += 1
    kept = [r for r in rows if low.isdisjoint(r.ids[2:])]
    return kept, counts, sides


def first(root):
    c = runpy.run_path(str(HERE / "calibrate.py"))
    v = c["v"]
    tags, p, add, joined = parse(root)
    link, strict, bad = pairs(tags)
    ms, values, js, _ = v["load"](root)
    assert values == p and joined == js and len(ms) == sum(map(len, tags.values()))
    assert v["match"](ms)[:2] == (link, strict) and v["dirty"](ms) == bad
    rows = v["build"](root)
    more = c["extra"](root, ms, p, rows)
    combined = p | add
    ix = {r.ids[:3]: r for r in rows + more}
    assert len(ix) == len(rows) + len(more)
    allw = {(*key, free) for rs in tags.values() for key, free, _, _ in windows(rs)}
    assert allw == {(a.i, b.i, x.i, d) for a, b, x, d in v["opps"](ms)}
    assert sum(1 for key in allw if all(k in p for k in key[:3])) == len(rows)
    for rs in tags.values():
        for ids, free, t, target in windows(rs):
            if not all(i in combined for i in ids):
                continue
            r = ix.pop(ids)
            x = ids[2]
            primary = all(i in p for i in ids)
            y = link.get(x) if primary else None
            a, b, z = [combined[i] for i in ids]
            w = p.get(y)
            assert (
                r.ids[3] == y
                and r.v == (a, b, z, w)
                and (t, target) == (r.timing, r.truth)
            )
            flags = {"disjoint"} if free else set()
            if primary:
                if all(len(rs[i][2]) == 4 for i in ids):
                    flags.add("five")
                if x in strict:
                    flags.add("strict")
                if bad.isdisjoint(ids):
                    flags.add("clean")
                    if y and y not in bad:
                        flags.add("clean4")
            assert r.flags == flags
            for query, hard, accept in [(z, r.local, r.safe), (w, r.swap, r.remote)]:
                assert choose(a, b, query) == (hard, accept)
                if query is not None:
                    assert c["combine"](hard, accept, t) == (
                        t if accept == "-" else accept,
                        t if t == accept else "-",
                    )
    assert not ix
    print(
        "join / windows / links / local / extra verified",
        len(js),
        len(allw),
        len(link) // 2,
        len(rows),
        len(more),
    )
    known = [r for r in rows if r.swap and r.truth != "O"]
    tags_by_id = {i: tag for tag, rs in tags.items() for i in rs}
    with (root / "retag.csv").open(encoding="utf-8-sig", newline="") as f:
        flags = {j: r["Focal"] for j, r in enumerate(csv.DictReader(f), 2)}
    focal = {i: flags[joined[i]] for r in known for i in r.ids[2:]}
    assert len({joined[i] for i in focal}) == len(focal)
    retained, _, _ = query_views(known, p, focal)
    assert retained == [r for r in known if min(r.v[2:]) >= 2_000_000]
    both = ("local", "truth")
    for name, block, goals in [
        ("known", known, both),
        ("correct", [r for r in known if r.local == r.truth], both),
        ("strict-clean", [r for r in known if {"strict", "clean4"} <= r.flags], both),
        ("post-hoc-retained", retained, ("local",)),
    ]:
        sub = defaultdict(list)
        for r in block:
            sub[tuple(tags_by_id[i] for i in r.ids[2:])].append(r)
        for goal in goals:
            best = shift = 0
            for part in sub.values():
                q = [
                    (r.v[3], r.v[0], r.v[1], r.v["AB".index(getattr(r, goal))])
                    for r in part
                ]
                optimum = dp(q)
                cuts = sorted({a + b - 2 * x for x, a, b, _ in q})
                points = [2 * cuts[0] - 1] + [2 * t + 1 for t in cuts]
                linear = max(
                    sum(
                        abs(4 * x + d - 4 * w) < abs(4 * x + d - 4 * (a + b - w))
                        for x, a, b, w in q
                    )
                    for d in points
                )
                req = c["requests"](part, goal)
                w, pairs_used = c["bound"](req)
                assert w == optimum and linear == c["shift"](req)
                assert len({i for pair in pairs_used for i in pair}) == 2 * len(
                    pairs_used
                )
                best += optimum
                shift += linear
            print("DP", name, goal, len(block), shift, best)
    for g in [*sorted({r.group for r in known}), None]:
        rs = [r for r in known if not g or r.group == g]
        keys = {tuple(sorted(r.ids[2:])) for r in rs}
        flips = Counter(tuple(sorted(r.ids[2:])) for r in rs if r.local != r.swap)
        low = {tuple(sorted(r.ids[2:])) for r in rs if min(r.v[2:]) < 2000000}
        assert low <= flips.keys()
        print(
            "day",
            g,
            "decisions/links",
            len(rs),
            len(keys),
            "changed decisions/links",
            sum(flips.values()),
            len(flips),
            "both ways",
            sum(t == 2 for t in flips.values()),
            "sub2 decisions/links",
            sum(min(r.v[2:]) < 2000000 for r in rs),
            len(low),
        )
        kept, counts, sides = query_views(rs, p, focal)
        changed = [r for r in kept if r.local != r.swap]
        print(
            "post hoc",
            g,
            "sub2/total other wearer unknown",
            *(f"{n}/{total}" for n, total in counts),
            "| low:high",
            *(f"{a}:{b}={n}" for (a, b), n in sorted(sides.items())),
            "| kept decisions/links, raw changes/links, local label hits",
            len(kept),
            len(keys - low),
            len(changed),
            len(flips.keys() - low),
            sum(r.local == r.truth for r in kept),
        )
    for i in (2214, 2076):
        (r,) = [z for z in known if z.ids[2] == i]
        assert {"strict", "clean4"} <= r.flags and r.local == r.truth
        print(
            "example",
            r.ids,
            "target",
            r.truth,
            "alternate ms",
            r.v[-1] / 1e6,
            "cut ms",
            sum(r.v[:2]) / 2e6,
        )


def direct(wave, ts):
    peaks = []
    scores = np.zeros(241)
    for t in ts:
        i = round(t * 60000)
        window = wave[i - 120 : i + 840]
        assert len(window) == 960
        peaks.append(float(max(abs(window.min()), window.max())))
        d = np.pad(abs(window[1:] - window[:-1]), (5, 4)).cumsum()
        a = d[9:] - d[:-9]
        scores += np.array(
            [np.dot(a[:-lag], a[lag:]) for lag in range(60, 301)]
        ) / np.dot(a, a)
    return (
        round((60 + int(scores.argmax())) * 10**6 / 60),
        sorted(peaks)[1],
        max(peaks) >= 0.999,
    )


def near(a, b, x):
    # Same binary amplitudes, positive: compare the two multiplicative ratios.
    return cmp(max(x, a) * min(x, b), max(x, b) * min(x, a))


def second(root):
    s = runpy.run_path(str(HERE / "shortcut.py"))
    m = s["m"]
    observations = list(s["trials"](root))
    rows = {
        (r.tag, r.sheet, r.ids): (r, f, bit, t, donors)
        for r, f, bit, t, donors in observations
    }
    assert len(rows) == len(observations)
    seen = {}
    n = 0
    for tag, clips in [
        ("sw140a", [2, 3, 15, 16]),
        ("sw140b", [11, 12, 13, 14, 25]),
        ("sw143a", [1, 2, 3, 4, 5, 6, 7, 9]),
    ]:
        for no in clips:
            stem = f"{tag}_Coda_{no}"
            base = root / "may" / stem
            audio, rate = sf.read(str(base) + ".flac")
            assert rate == 60000 and audio.ndim == 1
            sheet = xlrd.open_workbook(str(base) + ".xls").sheet_by_index(0)
            rs = {}
            vals = {}
            for i in range(1, sheet.nrows):
                z = sheet.row_values(i)
                if z[0] == "":
                    continue
                assert z[0] >= 3 and z[1] in (0, 1)
                t = [Decimal(str(t)) for t in z[4:7]]
                a, b, c = [round(v * T) for v in t]
                rs[i + 1] = (stem, a, [b - a, c - b], str(int(z[1])))
                vals[i + 1] = (*direct(audio, t), round(Decimal(str(z[3])) * 1000000))
                n += 1
            assert m["table"](root, stem)[1] == vals
            for ids, free, t, truth in windows(rs):
                key = tag, no, ids
                r, f, bit, pick, donors = rows.pop(key)
                ip, lev, hi, reported = zip(*(vals[k] for k in ids), strict=True)
                p, a = choose(*ip)
                q, b = choose(*reported)
                assert r.choices == (
                    t,
                    near(*lev),
                    p,
                    t if a == "-" else a,
                    q,
                    t if b == "-" else b,
                )
                assert (r.free, r.truth, r.clipped) == (free, truth, any(hi))
                assert f == rs[ids[-1]][3] and bit == hi[2]
                assert pick == cmp(int(hi[0] != bit), int(hi[1] != bit))
                seen[key] = (f, lev, truth, donors)
    assert not rows and len(seen) == len(observations)
    for (tag, clip, _), (f, lev, truth, donors) in seen.items():
        for g in (f, str(1 - int(f))):
            xs = [
                b[-1]
                for (t, i, _), (h, b, _, _) in seen.items()
                if t == tag and i != clip and g == h
            ]
            predictions = Counter(near(*lev[:2], x) for x in xs)
            assert donors is not None and donors[g != f] == (
                predictions[truth] + predictions["="] / 2
            ) / len(xs)
    print(
        "direct lag and level measurements",
        n,
        "May decisions and donor checks",
        len(seen),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    root = Path(sys.argv[1])
    audit_files(root)
    first(root)
    second(root)
    print("verified")
