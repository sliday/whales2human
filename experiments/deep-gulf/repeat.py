"""Is a train with another pulse spacing another whale? Asked by @siriusfreak on #2666, after the score.

    python3 repeat.py                   from halves.csv.gz and lone.csv
    python3 repeat.py halves FOLDER     pickles of scan.py -> halves.csv.gz, the spacing in each half of a train on its own, rows as in trains.csv.gz"""
import csv
import glob
import gzip
import pickle
import re
import sys

import numpy as np

import pace
from pace import COLUMNS, FAR, FS, HERE, LATER, NEAR, SUMMER, TEST, Trains, flat, like, say


def half(stack, lo=1.7, hi=8.4):
    a, o = flat(stack)
    k0 = int(lo * FS / 1e3) - o
    c = a[k0:int(hi * FS / 1e3) - o]
    k = int(np.argmax(c))
    return (k + k0 + o) / FS * 1e3, c[k]


def halves(folder):
    rows, at = list(csv.DictReader(gzip.open(HERE / "trains.csv.gz", "rt"))), {}
    for n, r in enumerate(rows):
        at.setdefault((r["recorder"], r["file"], r["start"]), []).append(n)
    out = [None] * len(rows)
    for path in sorted(glob.glob(f"{folder}/*/*.pkl")):
        for q in pickle.load(open(path, "rb")):
            if "error" not in q:
                m = re.search(r"_(\d{8}_\d{6}Z)", q["file"])
                for r, s in zip(q["trains"], q["stacks"]):
                    k = at.get((path.split("/")[-2], m[1], f"{r[0]:.1f}"))
                    if r[2] >= 25 and k:
                        (a, p), (b, g) = half(s[0]), half(s[1])
                        out[k.pop(0)] = f"{a:.3f},{p:.1f},{b:.3f},{g:.1f}"
    with gzip.GzipFile(HERE / "halves.csv.gz", "wb", mtime=0) as z:
        z.write(("first,first_peak,second,second_peak\n" + "\n".join(out) + "\n").encode())


class Halves(Trains):
    """trains with the largest distance (ms) of a half's own spacing from that of the train"""
    def __init__(self, recorders):
        R = list(csv.DictReader(gzip.open(HERE / "trains.csv.gz", "rt")))
        H = {(r["recorder"], r["file"], r["start"], r["clicks"], r["pace"]): (float(h["first"]), float(h["second"])) for r, h in zip(R, csv.DictReader(gzip.open(HERE / "halves.csv.gz", "rt")))}
        super().__init__(recorders)
        d = self.d
        h = np.array([H[a, b, f"{s:.1f}", f"{int(c)}", f"{p:.4f}"] for a, b, s, c, p in zip(d["recorder"], d["file"], d["start"], d["clicks"], d["pace"])])
        self.apart, self.off = abs(h[:, 0] - h[:, 1]), abs(h - self.sp[:, None]).max(1)


def main():
    T = Halves(TEST)
    s = np.log(T.sp)
    z, size, bare = T.usual(T.y), T.usual(T.y, [s, s ** 2]), T.usual(T.y, T.conditions())
    near, later = T.pairs(NEAR), T.pairs(LATER)
    gap, days = (abs(T.sp[p[0]] - T.sp[p[1]]) for p in (near, later))
    only = lambda p, k: (p[0][k], p[1][k])
    both = lambda p, m: m[p[0]] & m[p[1]]
    clear = (T.d["peak"] >= 8) & (T.d["peak"] >= 2 * T.d["second"])

    print("1. The two halves of a train, each measured on its own")
    for name, m in (("all trains with a spacing", np.ones(len(s), bool)), ("clear ones, peak 8 or more and twice the next", clear)):
        print(f"   {name}: {m.sum()}; the halves differ by more than 0.02 ms in {(T.apart[m] > .02).mean():.0%}, 0.05 in {(T.apart[m] > .05).mean():.0%}, 0.15 in {(T.apart[m] > .15).mean():.0%}")

    print("2. Only trains whose halves both show the spacing of the train within 0.05 ms")
    sure = T.off <= .05
    print(f"   {sure.sum()} trains")
    for name, m in (("sure spacing", sure), ("sure spacing, 0.10 ms", T.off <= .10), ("at least one of the two not sure", None), ("clear spacing", clear)):
        k, l = (both(near, m), both(later, m)) if m is not None else (~both(near, sure), ~both(later, sure))
        a, b = only(near, k & (gap >= FAR)), only(later, l & (days >= FAR))
        print("   " + name)
        for n, y in (("", z), (", size taken out", size), (", everything taken out", bare)):
            say(f"      A{n}", like(T, y, a))
            say(f"      B{n}", like(T, y, a, b))

    print("3. Likeness by the difference of the spacings")
    for name, m in (("clear spacing", clear), ("sure spacing", sure)):
        k, l = both(near, m), both(later, m)
        print("   " + name)
        for lo, hi in ((0, .02), (.02, .05), (.05, .15), (.15, .5), (.5, 5)):
            q = (gap >= lo) & (gap < hi)
            r = like(T, z, only(near, k & q))
            print(f"      {lo:.2f} to {hi:.2f} ms: {q[k].mean():.1%} of the pairs, {((days >= lo) & (days < hi))[l].mean():.1%} of those days apart, likeness {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {r[3]} pairs")

    print("4. Lone whales followed for twenty minutes: how far is the spacing of a later slice from that of the first?")
    L = {}
    for r in csv.DictReader(open(HERE / "lone.csv")):
        L.setdefault((r["recorder"], r["file"]), []).append(r)
    ok = lambda r: float(r["jitter"]) < .045 and float(r["pace"]) < 1.2 and float(r["peak"]) > 5 and float(r["peak"]) > 1.3 * float(r["second"]) and 2.2 < float(r["spacing"]) < 7
    alone, any_, null = [], [], []
    first = {k: next((float(r["spacing"]) for r in v if r["slice"] == "0" and ok(r)), None) for k, v in L.items()}
    for k, v in L.items():
        for n in range(1, 10):
            g = [r for r in v if int(r["slice"]) == n]
            u = [float(r["spacing"]) for r in g if ok(r)]
            if first[k] is None or not u:
                continue
            any_.append(min(abs(x - first[k]) for x in u))
            if len(g) == 1:
                alone.append((k, u[0] - first[k]))
                null += [abs(u[0] - f) for q, f in first.items() if q != k and f is not None]
    d = np.abs([x for _, x in alone])
    print(f"   {sum(f is not None for f in first.values())} files, {len(d)} later slices with one train only, from {len({k for k, _ in alone})} files")
    for lim in (.02, .05, .15):
        print(f"   within {lim:.2f} ms: {np.mean(d <= lim):.0%}; with the whales of other files {np.mean(np.array(null) <= lim):.0%}")
    sharp = lambda r: ok(r) and float(r["peak"]) >= 8 and float(r["peak"]) >= 2 * float(r["second"])
    e = []
    for v in L.values():
        a = next((float(r["spacing"]) for r in v if r["slice"] == "0" and sharp(r)), None)
        for n in range(1, 10):
            u = [r for r in v if int(r["slice"]) == n and sharp(r)]
            if a is not None and u:
                e.append(abs(float(max(u, key=lambda r: float(r["level"]))["spacing"]) - a))
    print(f"   clear spacing in both, the loudest such train of a slice: {len(e)} slices, within 0.05 ms {np.mean(np.array(e) <= .05):.0%}, within 0.15 ms {sum(x <= .15 for x in e)}")

    print("5. Two choices that decide the summer of 2018")
    for name, recorders in (("test", TEST), ("summer", SUMMER)):
        V = Trains(recorders)
        x = np.log(V.sp)
        p = V.pairs(NEAR, FAR)
        c = V.conditions()
        c[2] = np.log(V.d["clicks"])
        say(f"   {name}: A with size taken out", like(V, V.usual(V.y, [x, x ** 2]), p))
        say(f"   {name}: C as planned, all clicks in the recording", like(V, V.usual(V.y, V.conditions()), p))
        say(f"   {name}: C with the clicks of the train in their place", like(V, V.usual(V.y, c), p))
        U = Trains(recorders, sized=False)
        i, j = U.pairs((-0.5, 0.5), elsewhere=True)
        e = i[i < j], j[i < j]
        f = i[U.h[i] < U.h[j]], j[U.h[i] < U.h[j]]
        say(f"   {name}: D, a pair in the week of the recorder listed first", like(U, U.usual(U.y), e))
        say(f"   {name}: D, a pair in the week of the earlier train", like(U, U.usual(U.y), f))

    print("6. The forecast, more strictly")
    p = only(near, gap >= FAR)
    for name, back in (("usual pace from the whole deployment", False), ("usual pace from the trains before only, 20 or more", True)):
        y = z.copy()
        if back:
            y[:] = np.nan
            for r in np.unique(T.rec):
                o = np.flatnonzero(T.rec == r)
                o = o[np.argsort(T.h[o], kind="stable")]
                for n, k in enumerate(o):
                    b = o[:n][T.h[o[:n]] < T.h[k] - .5]
                    if len(b) >= 20:
                        y[k] = T.y[k] - T.y[b].mean()
        P = {}
        for a, b in zip(*p):
            if np.isfinite(y[a]) and np.isfinite(y[b]):
                P.setdefault(b, []).append(y[a])
        w = np.array(sorted(P))
        m = np.array([np.mean(P[k]) for k in w])
        f = np.zeros(len(w))
        for r in np.unique(T.rec[w]):
            t = T.rec[w] == r
            f[t] = m[t] * (m[~t] @ y[w][~t]) / (m[~t] @ m[~t])
        o, l = (y[w] - f) ** 2, y[w] ** 2
        D = pace.draws(T.week.max() + 1, 4000)
        A, B = (np.bincount(T.week[w], q, T.week.max() + 1) for q in (o, l))
        G = 100 * (1 - (D @ A) / (D @ B))
        print(f"   {name}, one slope: {100 * (1 - o.sum() / l.sum()):.1f}% ({np.percentile(G, 2.5):.1f} to {np.percentile(G, 97.5):.1f}) of the squared error, {len(w)} trains")


if __name__ == "__main__":
    halves(sys.argv[2]) if sys.argv[1:2] == ["halves"] else main()
