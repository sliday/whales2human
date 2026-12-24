"""Recover the disputed positions from three releases. No waveform inference."""

import csv
import sys
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations, pairwise, product
from pathlib import Path
from statistics import median

import openpyxl

US = 1000000
CONTACTS = (
    (3762, 3763, 4, 3),
    (3783, 3784, 4, 4),
    (3838, 3839, 6, 4),
    (3851, 3852, 3, 2),
    (3866, 3867, 4, 1),
    (3870, 3871, 4, 2),
)


def verify(root):
    checks = Path(__file__).with_name("inputs.tsv").read_text().splitlines()
    for line in checks:
        digest, name, _ = line.split("\t")
        if sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    assert len(checks) == 5


def read(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def book(root):
    w = openpyxl.load_workbook(
        root / "Shane_Annotations.xlsx",
        read_only=True,
        data_only=True,
        keep_links=False,
    )
    stream = iter(w["AllCodas"].values)
    head = next(stream)
    rows = {
        i: dict(zip(head, r, strict=True))
        for i, r in enumerate(stream, 2)
        if r[0] is not None and str(r[56]).startswith("sw")
    }
    w.close()
    return rows


def pulse(value, legacy=False):
    d = D(str(value or 0))
    return d if d.is_finite() and d > 0 and (legacy or d != 65535) else None


def pulses(r, legacy=False):
    return tuple(
        pulse(r.get("IPI" + str(k)), legacy) for k in range(1, int(r["nClicks"]) + 1)
    )


def times(r, rounded=False):
    fields = ["TsTo"] + [f"ICI{k}" for k in range(1, int(r["nClicks"]))]
    vals = []
    for f in fields:
        x = D(str(r.get(f) or 0)) * US
        if not x.is_finite():
            break
        v = round(x) if rounded else x
        if vals and v <= 0:
            break
        vals.append(v)
    return tuple(accumulate(vals))


def same_bin(t, d):
    return t % 100 == 0 and abs(d) < 50 and round(D(t + d) / 100) * 100 == t


def orders(delta):
    return "+" if delta >= 100 else "-" if delta <= -100 else "-0+"


def align(x, y, hide, loose):
    # hide is 1-based on the source, zero means no masking.
    a = range(len(x))
    b = range(len(y))
    n = min(len(x), len(y))
    fits = []
    if abs(len(x) - len(y)) > int(loose):
        return fits
    for ia, ib in product(combinations(a, n), combinations(b, n)):
        pairs = [(x[i], y[j]) for i, j in zip(ia, ib, strict=True) if i + 1 != hide]
        if len(pairs) < 3:
            continue
        delta = [v - u for u, v in pairs]
        width = max(delta) - min(delta)
        assert width == max(
            abs((v2 - v1) - (u2 - u1)) for (u1, v1), (u2, v2) in combinations(pairs, 2)
        )
        fits.append((width, median(delta)))
    return fits


def good(r):
    t = times(r)
    return len(t) == int(r["nClicks"]) >= 4 and all(
        20000 <= b - a <= 600000 for a, b in pairwise(t)
    )


def match(rows, i, j, k, l, dest, check=False):
    a, b = rows[i], rows[j]
    assert good(a) and good(b)

    def eligible(tag):
        return {h: times(r) for h, r in rows.items() if r["Tag"] == tag and good(r)}

    dst = eligible(dest)
    src = eligible(a["Tag"])
    print(
        "query",
        i,
        j,
        "source usable/total",
        len(src),
        sum(r["Tag"] == a["Tag"] for r in rows.values()),
        "destination",
        dest,
        len(dst),
        sum(r["Tag"] == dest for r in rows.values()),
    )
    anchors = [
        (idx, h)
        for idx, x in src.items()
        if idx not in (i, j)
        for h, y in dst.items()
        if any(w <= 2000 for w, _ in align(x, y, 0, False))
    ]
    print(
        "other compatible rows source/target links closest source distance s (no clock gate)",
        len({u for u, _ in anchors}),
        len({h for _, h in anchors}),
        len(anchors),
        min((abs(src[u][0] - src[i][0]) / US for u, _ in anchors), default=None),
    )
    for loose in (False, True):
        hits = []
        for u, z in ((i, k), (j, l)):
            ranked = []
            accepted = []
            for h, y in dst.items():
                tests = align(src[u], y, z, loose)
                if tests:
                    ranked.append((min(tests)[0], h))
                accepted.extend((h, off) for width, off in tests if width <= 2000)
            hits.append(accepted)
            print(
                "allow one deletion",
                loose,
                "source",
                u,
                "rows tested",
                len(ranked),
                "best two (width us,row)",
                [(round(float(w), 3), h) for w, h in sorted(ranked)[:2]],
                "within 2 ms",
                len({h for h, _ in accepted}),
            )
        pairs = {
            (h, g)
            for (h, x), (g, y) in product(*hits)
            if h != g
            and rows[h]["REC"] == rows[g]["REC"]
            and rows[h]["Whale"] != rows[g]["Whale"]
            and abs(x - y) <= 100000
        }
        print("distinct pair candidates", len(pairs), sorted(pairs))
        if check and not loose:
            assert pairs == {(2490, 2491)}


def key(r):
    return int(r["codaNUM2018"]), r["Tag"]


def origin(r):
    return r["REC"], int(r["nClicks"]), int(r["Whale"]), times(r)


def audit(root):
    verify(root)
    s = read(root, "dialogues.csv")
    t = read(root, "retag.csv")
    w = book(root)
    cat = read(root, "catalogue.csv")
    spec = read(root, "codamd.csv")
    print(
        "input rows S01 S19A S81A catalogue S58B",
        *(len(z) for z in (s, t, w, cat, spec)),
    )
    for name, rows in [("S01", s), ("S19A", t), ("S81A", w)]:
        ts = [times(r)[0] for r in rows.values() if r["REC"].startswith("sw133b")]
        print(
            name,
            "sw133b starts on 100 us grid/total",
            sum(z % 100 == 0 for z in ts),
            len(ts),
        )
        assert ts and all(z % 100 == 0 for z in ts)
    chosen = []
    for a, b in [(3758, 3851), (3759, 3852)]:
        (h,) = [i for i, r in w.items() if key(r) == key(t[b])]
        chosen.append(h)
        assert origin(s[a]) == origin(t[b]) == origin(w[h])
        assert not t[b]["Focal"] and w[h]["Focal"] is None
        code = key(t[b])[0]
        n = int(w[h]["nClicks"])
        print(
            "same REC, count, role, start and gaps S01 S19A S81A code",
            a,
            b,
            h,
            code,
            "Focal unavailable; active slots",
            n,
            "CSV 65535",
            sum(x == 65535 for x in pulses(t[b], True)),
            "book Inf",
            sum(w[h][f"IPI{k}"] == "Inf" for k in range(1, n + 1)),
        )
        print(
            "catalogue and S58B id hits",
            sum(int(r["codaNUM2018"]) == code for r in cat.values()),
            sum(int(r["codanum"]) == code for r in spec.values()),
        )
    assert all("TsTo" not in d[2] for d in (cat, spec))
    print(
        "rows A B ordinals; exact A-B us, integer, open interval under nearest grid, orders, usable contact IPIs"
    )
    for i, j, k, l in CONTACTS:
        a, b = t[i], t[j]
        gap = times(a)[k - 1] - times(b)[l - 1]
        ticks = times(a, True)[k - 1] - times(b, True)[l - 1]
        print(
            i,
            j,
            k,
            l,
            gap,
            ticks,
            gap - 100,
            gap + 100,
            orders(gap),
            pulses(a)[k - 1] is not None,
            pulses(b)[l - 1] is not None,
        )
    print(
        "S07 published crosswalk S19A rows 2..219",
        Counter(t[i]["Tag"] for i in range(2, 220)),
    )
    match(t, 3851, 3852, 3, 2, "sw133a")
    match(w, *chosen, 3, 2, "sw133a")
    match(t, 2203, 2204, 4, 2, "sw090b", True)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
