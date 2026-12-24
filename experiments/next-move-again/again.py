"""Does a coda forecast that a whale stays, on ten tags not used for the forecast? And is another whale's coda enough?

again.py --freeze S06 retag.csv     weights from the six dates of T-1577, written to frozen.json; never opens the new tags
again.py S06 retag.csv              the score on the new tags

Rules: plan.md
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "next-move"))
import next_move as m  # noqa: E402
from hearing import wet  # noqa: E402

OLD = [t for t in m.ADD if t != "sw15_061c"]                           # 061c has no codas in the table
WINDOW, SILENT = 60, 300                                               # seconds


def depth(folder, tag, known):
    from scipy.io import loadmat
    f = Path(folder) / next(n for n in known if n.startswith(tag))
    with open(f, "rb") as h:
        assert hashlib.file_digest(h, "sha256").hexdigest() == known[f.name], f.name
    d = loadmat(f, variable_names=["p", "fs"])
    fs, p = float(d["fs"].ravel()[0]), d["p"].ravel().astype(float)
    n = min(int((len(p) - 1) / fs), int(m.END.get(tag, 1e9)))
    s = np.arange(n)
    at, gap = m.SKIP.get(tag, (np.inf, 0))
    return m.Whale(s + np.where(s > at, gap, 0), p[np.round(s * fs).astype(int)])


def codas(path, tags):
    """per tag, on its own clock: starts of the wearer's codas and of other whales' codas"""
    with open(path, "rb") as h:
        assert hashlib.file_digest(h, "sha256").hexdigest() == m.RETAG
    out = {t: ([], [], []) for t in tags}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = next((t for t in tags if r["Tag"] == "sw" + t[5:]), None)
            if tag:
                t = float(r["TsTo"])
                at, gap = m.SKIP.get(tag, (np.inf, 0))
                out[tag][{"1": 0, "0": 1}.get(r["Focal"][:1], 2)].append(t + (gap if t > at else 0))
    return {t: [np.sort(np.array(v, float)) for v in c] for t, c in out.items()}


def near(when, t, window):
    return (np.searchsorted(when, t, "right") > np.searchsorted(when, t - window, "right")).astype(float)


def table(W, C):
    """one entry for each tag: every 10 s of its rests"""
    model = json.loads((HERE.parent / "next-move" / "model.json").read_text())["leave"]
    out = []
    for tag, w in W.items():
        if not m.spells(w, "leave"):                                   # 115b: no rest between two dives
            continue
        X, y, t, n = m.rows(w, "leave")
        Z = np.c_[np.ones(len(t)), wet(w, t) / 60, wet(w, t, 300) / 300, wet(w, t, 60, 5.) / 60]
        out.append({"date": tag[:8], "tag": tag, "off": X @ np.array(model["own"]), "Z": Z, "y": y, "t": t, "n": n, "c": C[tag], "w": w})
    return out


def cue(r, kind, move=0):
    """any: a listed coda in the last minute. other: another whale's, the wearer without a coda for five minutes"""
    own, far, unknown = r["c"]
    if kind == "any":
        return near(np.sort(np.concatenate(r["c"])), r["t"] - move, WINDOW)
    return near(far, r["t"] - move, WINDOW)


def rows(r, kind):
    return np.ones(len(r["t"]), bool) if kind == "any" else near(np.sort(np.r_[r["c"][0], r["c"][2]]), r["t"], SILENT) == 0


def freeze(T):
    out = {}
    for kind in ("any", "other"):
        k = [rows(r, kind) for r in T]
        cat = lambda f: np.concatenate([f(r)[q] for r, q in zip(T, k)])
        Z, y, off = cat(lambda r: r["Z"]), cat(lambda r: r["y"]), cat(lambda r: r["off"])
        a, b = m.logistic(Z, y, off), m.logistic(np.c_[Z, cat(lambda r: cue(r, kind))], y, off)
        out[kind] = {"without": a.round(5).tolist(), "with": b.round(5).tolist()}
        h = cat(lambda r: cue(r, kind))
        print(f"{kind}: {int(y.sum())} departures, cue on in {int(h.sum())} of {len(h)} moments ({int((h * y).sum())} departures), chance x{np.exp(b[-1]):.2f}")
    (HERE / "frozen.json").write_text(json.dumps(out, indent=1) + "\n")


def score(T, F, kind, move=None, ys=None):
    """bits per departure that the cue adds, all weights frozen but the level, which comes from the other dates"""
    k = [rows(r, kind) for r in T]
    a, b = np.array(F[kind]["without"]), np.array(F[kind]["with"])
    e0 = [(r["off"] + r["Z"] @ a)[q] for r, q in zip(T, k)]
    e1 = [(r["off"] + r["Z"] @ b[:-1] + b[-1] * cue(r, kind, 0 if move is None else move[r["date"]]))[q] for r, q in zip(T, k)]
    y = [(r["y"] if ys is None else ys[i])[q] for i, (r, q) in enumerate(zip(T, k))]
    total, n, by = 0, 0, {}
    for d in sorted({r["date"] for r in T}):
        o = [i for i, r in enumerate(T) if r["date"] != d]
        yy = np.concatenate([y[i] for i in o])
        s0, s1 = m.shift(np.concatenate([e0[i] for i in o]), yy), m.shift(np.concatenate([e1[i] for i in o]), yy)
        g = sum((m.bits(e1[i] + s1, y[i]) - m.bits(e0[i] + s0, y[i])).sum() for i, r in enumerate(T) if r["date"] == d)
        c = sum(y[i].sum() for i, r in enumerate(T) if r["date"] == d)
        by[d], total, n = (round(float(g / c), 3) if c else None), total + g, n + c
    return total / n, by


def test(T, F, kind, rng, n=1999, ys=None):
    days = {r["date"] for r in T}
    real, by = score(T, F, kind, None, ys)
    null = np.array([score(T, F, kind, {d: rng.choice([-1, 1]) * rng.integers(300, 2401) for d in days}, ys)[0] for _ in range(n)])
    return real, null, (1 + (null >= real).sum()) / (n + 1), by


def main():
    known = dict(reversed(line.split()) for line in (HERE / "inputs.sha256").read_text().splitlines())
    known = {k.split("/")[-1]: v for k, v in known.items()}
    if "--freeze" in sys.argv:
        old = dict(reversed(line.split()) for line in (HERE.parent / "next-move" / "inputs.sha256").read_text().splitlines())
        old = {k.split("/")[-1]: v for k, v in old.items()}
        a = [x for x in sys.argv[1:] if x != "--freeze"]
        return freeze(table({t: depth(a[0], t, old) for t in OLD}, codas(a[1], OLD)))
    tags = sorted(k[:9] for k in known if k.startswith("sw"))
    T, F, rng = table({t: depth(sys.argv[1], t, known) for t in tags}, codas(sys.argv[2], tags)), json.loads((HERE / "frozen.json").read_text()), np.random.default_rng(1)
    T = [r for r in T if len(r["y"])]
    for kind, name in (("any", "a coda in the last minute"), ("other", "another whale's coda, the wearer silent for five minutes")):
        k = [rows(r, kind) for r in T]
        h, y = np.concatenate([cue(r, kind)[q] for r, q in zip(T, k)]), np.concatenate([r["y"][q] for r, q in zip(T, k)])
        real, null, p, by = test(T, F, kind, rng)
        ok = p <= .05 and real > 0
        print(f"{name}: {len(T)} tags, {len({r['date'] for r in T})} dates, {int(y.sum())} departures, cue on in {int(h.sum())} of {len(h)} moments, {int((h * y).sum())} departures then")
        print(f"   adds {real:+.4f} bits per departure, on slid codas {null.mean():+.4f} (to {np.percentile(null, 95):+.4f}), p {p:.4f} -> {('repeated' if ok else 'not repeated') if kind == 'any' else 'no decision'}")
        print("   by date:", by)


if __name__ == "__main__":
    main()
