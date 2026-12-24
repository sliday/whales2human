"""Post-score challenge. Match two calls on a second recorder, hiding the contact."""

import runpy
import sys
import wave
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

f = runpy.run_path(str(Path(__file__).with_name("fingerprint.py")))
m = f["m"]
ipi = f["ipi"]


def complete(c, rows):
    return 4 <= len(c.ts) == int(rows[c.i]["nClicks"]) and m["valid"](m["gaps"](c.ts))


def calls(rows):
    grouped = defaultdict(list)
    for i, v in rows.items():
        rec = v["REC"]
        ts = [m["us"](v["TsTo"])]
        for k in range(1, int(v["nClicks"])):
            d = m["us"](v.get(f"ICI{k}") or 0)
            if d <= 0:
                break
            ts.append(ts[-1] + d)
        grouped[rec[:6]].append(m["Call"](rec, i, int(v["Whale"]), tuple(ts)))
    return grouped


def contact(a, b):
    d, i, j = min(
        (abs(x - y), i, j) for i, x in enumerate(a.ts, 1) for j, y in enumerate(b.ts, 1)
    )
    return (i, j) if d < 100 else None


def cases(group, rows):
    recs = m["partition"](group, lambda c: c.rec)
    for _, rec in sorted(recs.items()):
        used = set()
        for a, b, _, _ in m["starts"](sorted(rec, key=lambda c: (c.first, c.i))):
            if a.i in used or b.i in used or m["copy"](a, b):
                continue
            if not all(
                complete(c, rows)
                and all(ipi(rows[c.i], k) for k in range(1, len(c.ts) + 1))
                for c in (a, b)
            ):
                continue
            ij = contact(a, b)
            if ij:
                used.update([a.i, b.i])
                yield a, b, *ij


def agreement(e, rows):
    a, b, x, y = e
    eq = ipi(rows[a.i], x) == ipi(rows[b.i], y)
    decoys = [
        ipi(rows[a.i], i) == ipi(rows[b.i], j)
        for i in range(1, len(a.ts) + 1)
        for j in range(1, len(b.ts) + 1)
        if (i, j) != (x, y)
    ]
    return int(eq), mean(decoys), int(eq and not any(decoys))


def offset(a, c, hide):
    if len(a.ts) != len(c.ts):
        return None
    diff = [v - u for k, (u, v) in enumerate(zip(a.ts, c.ts), 1) if k != hide]
    return median(diff) if max(diff) - min(diff) <= 2000 else None


def candidates(e, dst):
    a, b, i, j = e
    left = [(c, q) for c in dst if (q := offset(a, c, i)) is not None]
    right = [(d, q) for d in dst if (q := offset(b, d, j)) is not None]
    return [
        (c, d, r, s)
        for c, r in left
        for d, s in right
        if c.role != d.role and c.rec == d.rec and abs(r - s) <= 100000
    ]


def anchors(src, dst, mid):
    unique = set()
    for a in src:
        linked = [
            b.i
            for b in dst
            if (d := offset(a, b, 0)) is not None and abs(d - mid) <= 100000
        ]
        if len(linked) == 1:
            unique.add(linked[0])
    return len(unique)


def trial(e, src, dst, rows):
    a, b, i, j = e
    choices = candidates(e, dst)
    if len(choices) != 1:
        return f"candidates={len(choices)}"
    c, d, r, s = choices[0]
    n = anchors(
        [u for u in src if u not in (a, b)],
        [v for v in dst if v not in (c, d)],
        (r + s) / 2,
    )
    tx, ty = c.ts[i - 1], d.ts[j - 1]
    x, y = a.ts[i - 1], b.ts[j - 1]
    errors = (tx - x - r, ty - y - s)
    p, q, l, h = [ipi(rows[k.i], v) for k, v in ((a, i), (b, j), (c, i), (d, j))]
    split = (
        n >= 3
        and max(map(abs, errors)) <= 2000
        and abs(ty - tx) >= 2000
        and l is not None
        and h is not None
        and l != h
        and p == q
    )
    return f"link={c.i},{d.i} guards={n} lag_us={y - x},{ty - tx} offsets_us={r},{s} err_us={errors} IPI={p},{q}->{l},{h} split={split}"


def stereo(rows, panels, clips, hashes, directory):
    near = [
        e
        for e in f["nearby"](panels["fit"])
        if e[0] in clips and e[1] in clips and abs(e[-1]) < 100
    ]
    print("S07 <100us mark pairs, row pairs", len(near), len({e[:2] for e in near}))
    short = [
        (i, k)
        for i in clips
        for k in range(1, int(rows[i]["nClicks"]))
        if Decimal(rows[i][f"ICI{k}"]) * f["FS"] < 1
    ]
    print("S07 sub-sample gaps incl zeros (row, gap)", short)
    for i in [39, 40]:
        path = Path(directory) / f"{clips[i]}.wav"
        result = f["load"](directory, clips[i], hashes, rows[i])
        with wave.open(str(path)) as w:
            err = w.getnframes() - (Decimal(rows[i]["Duration"]) + 1) * f["FS"]
        print(
            "crop",
            i,
            clips[i],
            "error_frames",
            round(err, 4),
            "duration_ok",
            bool(result),
        )


def main(root, directory):
    rows, panels, clips, hashes = f["raw"](root)
    allrows = calls(rows)
    valid = {tag: [c for c in g if complete(c, rows)] for tag, g in allrows.items()}
    print("panel tag n equal expected exclusive")
    for name, tags in [
        ("fit", m["FIT"]),
        ("main", m["MAIN"]),
        ("extra", ["sw090a", "sw103a"]),
    ]:
        combined = []
        attempts = []
        for tag in tags:
            pairs = list(cases(allrows[tag], rows))
            combined.extend(pairs)
            a, b, c = (
                map(sum, zip(*(agreement(x, rows) for x in pairs)))
                if pairs
                else (0, 0, 0)
            )
            print(name, tag, len(pairs), a, round(b, 5), c)
            if tag == "sw061b":
                print(
                    "S07 retained row pairs",
                    [
                        (x.i, y.i, i, j)
                        for x, y, i, j in pairs
                        if x.i in clips and y.i in clips
                    ],
                )
            for tag2, dst in sorted(valid.items()):
                if tag2 == tag or tag2[:5] != tag[:5]:
                    continue
                for e in pairs:
                    a, b, x, y = e
                    attempts.append(
                        (tag, tag2, a.i, b.i, x, y, trial(e, valid[tag], dst, rows))
                    )
        eq, dec, exclusive = (
            map(sum, zip(*(agreement(x, rows) for x in combined)))
            if combined
            else (0, 0, 0)
        )
        print(
            name,
            "total",
            len(combined),
            eq,
            round(dec, 5),
            exclusive,
            "attempts",
            len(attempts),
        )
        for attempt in attempts:
            print(*attempt)
    stereo(rows, panels, clips, hashes, directory)


if __name__ == "__main__":
    main(*sys.argv[1:])
