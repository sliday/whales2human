"""Audit of the published 1+1+3 "accent" test. See plan.md.

python3 -I run.py DominicaCodas.csv Results.xlsx gate|score
"""
import csv, hashlib, itertools, json, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np

SEED = 20261223
S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
SCALES = (1.0, 1.03, 1.05, 1.075, 1.10, 1.15)


def check(path, want):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != want:
        sys.exit(f"{path}: unexpected version")


def load(path):
    check(path, S01)
    out = []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        gaps = [r[f"ICI{i}"] for i in range(1, 10)]
        if r["CodaType"] != "1+1+3" or int(r["nClicks"]) != 5:
            continue
        if min(map(float, gaps[:4])) <= 0 or any(float(g) for g in gaps[4:]):
            continue
        d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
        assert m <= 12
        out.append(dict(key=int(r["codaNUM2018"]), date=f"{y:04d}-{m:02d}-{d:02d}", unit=r["Unit"].strip(),
                        idn=r["IDN"].strip(), raw=tuple(gaps[:4]), g=[float(x) for x in gaps[:4]],
                        dur=float(r["Duration"])))
    return out


def dedupe(rows):
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: r["key"]):
        k = (r["date"], r["raw"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def cells_of(rows, m=10, field="g"):
    c = defaultdict(list)
    for r in rows:
        if r["idn"] not in ("0", "9999"):
            c[(r["unit"], r["idn"], r["date"])].append(r)
    return {k: np.array([np.atleast_1d(r[field]) for r in v]) for k, v in sorted(c.items()) if len(v) >= m}


def early(key):
    return key[2] < "2013"


def ks_rows(x, y):
    """KS distance for each row of two arrays."""
    z = np.concatenate([x, y], 1)
    o = np.argsort(z, 1, kind="stable")
    s = np.take_along_axis(z, o, 1)
    c = np.cumsum(np.where(o < x.shape[1], 1 / x.shape[1], -1 / y.shape[1]), 1)
    end = np.ones(s.shape, bool)
    end[:, :-1] = s[:, 1:] != s[:, :-1]
    return np.where(end, np.abs(c), 0).max(1)


def ks_p(d, n1, n2):
    lam = np.asarray(d) * np.sqrt(n1 * n2 / (n1 + n2))
    j = np.arange(1, 101)
    p = 2 * ((-1.0) ** (j - 1) * np.exp(-2 * np.multiply.outer(lam ** 2, j ** 2))).sum(-1)
    return np.where(lam < 0.2, 1.0, np.clip(p, 0, 1))


def full(a, b):
    return float(ks_rows(a.reshape(1, -1), b.reshape(1, -1))[0])


def pick(rng, n, k, draws):
    return np.argsort(rng.random((draws, n)), 1)[:, :k]


def draws_between(a, b, rng, m=10, draws=200):
    x, y = a[pick(rng, len(a), m, draws)], b[pick(rng, len(b), m, draws)]
    return ks_rows(x.reshape(draws, -1), y.reshape(draws, -1))


def draws_within(a, rng, m=10, draws=200):
    i = pick(rng, len(a), 2 * m, draws)
    return ks_rows(a[i[:, :m]].reshape(draws, -1), a[i[:, m:]].reshape(draws, -1))


def kind(p, q):
    if p[1] == q[1]:
        return "A"
    if p[0] != q[0]:
        return "X"
    if p[2] == q[2]:
        return "B" if early(p) else "Blate"
    return "C"


def group_mean(items):
    """Mean over groups of the mean inside each group."""
    g = defaultdict(list)
    for k, v in items:
        g[k].append(v)
    return {k: float(np.mean(v)) for k, v in sorted(g.items())}


def pair_group(c, p, q):
    return p[1] if c == "A" else p[2] if c in ("B", "Blate") else "-".join(sorted((p[1], q[1])))


def day_test(cells, rng, m, draws, ci="boot", nboot=5000):
    """D1. Same whale between days minus within a day, per whale."""
    a = group_mean((p[1], draws_between(cells[p], cells[q], rng, m, draws).mean())
                   for p, q in itertools.combinations(cells, 2) if p[1] == q[1])
    h = group_mean((k[1], draws_within(v, rng, m, draws).mean()) for k, v in cells.items()
                   if len(v) >= 2 * m and k[1] in a)
    d = np.array([a[w] - h[w] for w in h])
    if len(d) < 3:
        return h, d, (float("nan"),) * 2
    if ci == "boot":
        b = d[rng.integers(0, len(d), (nboot, len(d)))].mean(1)
        return h, d, tuple(np.quantile(b, (.025, .975)))
    t = {3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262, 11: 2.228, 12: 2.201}[len(d)]
    e = t * d.std(ddof=1) / len(d) ** .5
    return h, d, (d.mean() - e, d.mean() + e)


def same_day_blocks(cells):
    by = defaultdict(list)
    for k in cells:
        if early(k):
            by[(k[2], k[0])].append(k)
    out = []
    for _, ks in sorted(by.items()):
        if len(ks) > 1:
            out.append((np.concatenate([cells[k] for k in ks]), np.repeat(np.arange(len(ks)), [len(cells[k]) for k in ks]), ks[0][2]))
    return out


def same_day_test(blocks, rng, n):
    """D2. Real labels first, then n shuffles, of the mean over dates of D between whole cells."""
    dates = defaultdict(list)
    for g, lab, date in blocks:
        width = g.shape[1]
        L = np.stack([lab] + [rng.permutation(lab) for _ in range(n)])
        flat = g.ravel()
        o = np.argsort(flat, kind="stable")
        s = flat[o]
        end = np.append(s[1:] != s[:-1], True)
        LL = np.repeat(L, width, 1)[:, o]
        for i, j in itertools.combinations(range(lab.max() + 1), 2):
            w = (LL == i) / ((lab == i).sum() * width) - (LL == j) / ((lab == j).sum() * width)
            dates[date].append(np.abs(np.cumsum(w, 1)[:, end]).max(1))
    v = np.mean([np.mean(x, 0) for x in dates.values()], 0)
    return float(v[0]), (1 + (v[1:] >= v[0] - 1e-12).sum()) / (n + 1)


def across_setup(cells):
    out = []
    for u in "FJ":
        ks = [k for k in cells if k[0] == u]
        if len({k[1] for k in ks}) < 2 or len({k[1] for k in ks}) == len(ks):
            continue
        i, j = np.triu_indices(len(ks), 1)
        same = np.array([ks[a][2] == ks[b][2] for a, b in zip(i, j)])
        out.append((ks, np.unique([k[1] for k in ks], return_inverse=True)[1], i, j, same))
    return out


def legal(lab, i, j, same, rng, n):
    out, have = [], 0
    while have < n:
        L = rng.permuted(np.tile(lab, (4 * n, 1)), axis=1)
        L = L[~((L[:, i] == L[:, j]) & same).any(1)]
        out.append(L)
        have += len(L)
    return np.concatenate(out)[:n]


def across_stat(T, L, i, j, same):
    """C minus A for each labelling in L. T holds one distance per cell pair."""
    k = L.max() + 1
    li, lj = np.minimum(L[:, i], L[:, j]), np.maximum(L[:, i], L[:, j])
    a_s, a_n, c_s, c_n = (np.zeros(len(L)) for _ in range(4))
    for p in range(k):
        for q in range(p, k):
            on = (li == p) & (lj == q) & ~(same & (p != q))
            n = on.sum(1)
            mean = (on * T).sum(1) / np.maximum(n, 1)
            if p == q:
                a_s += mean; a_n += n > 0
            else:
                c_s += mean; c_n += n > 0
    return c_s / c_n - a_s / a_n


def across_test(cells, rng, m, draws, n):
    """D3."""
    tot = []
    for ks, lab, i, j, same in across_setup(cells):
        T = np.array([draws_between(cells[ks[a]], cells[ks[b]], rng, m, draws).mean() for a, b in zip(i, j)])
        tot.append(across_stat(T, np.concatenate([lab[None], legal(lab, i, j, same, rng, n)]), i, j, same))
    v = np.mean(tot, 0)
    return float(v[0]), (1 + (v[1:] >= v[0] - 1e-12).sum()) / (n + 1), [float(x[0]) for x in tot]


# gate

def gate_one(job):
    name, s, rep, cells, shape = job
    rng = np.random.default_rng([SEED, ("D1", "D2", "D3").index(name), int(round(s * 1000)), rep, int(shape)])
    f = np.array([s, s, 1 / s, 1 / s]) if shape else np.full(4, s)
    if name == "D1":
        by = defaultdict(list)
        for k in cells:
            by[k[1]].append(k)
        new = {}
        for ks in by.values():
            if len(ks) < 2:
                continue
            pool = rng.permutation(np.concatenate([cells[k] for k in ks]))
            hit = set(rng.permutation(len(ks))[:len(ks) // 2])
            at = 0
            for x, k in enumerate(ks):
                new[k] = pool[at:at + len(cells[k])] * (f if x in hit else 1)
                at += len(cells[k])
        r = [day_test(new, rng, 10, 50, ci, 2000)[2][0] > 0 for ci in ("boot", "t")]
        return name, s, shape, r
    if name == "D2":
        bl = []
        for g, lab, date in same_day_blocks(cells):
            lab = rng.permutation(lab)
            g = g.copy()
            g[lab == 0] *= f
            bl.append((g, lab, date))
        return name, s, shape, [same_day_test(bl, rng, 499)[1] < .05]
    new = {}
    for ks, lab, i, j, same in across_setup(cells):
        L = legal(lab, i, j, same, rng, 1)[0]
        names = sorted({k[1] for k in ks})
        hit = set(rng.permutation(len(names))[:len(names) // 2])
        for k, l in zip(ks, L):
            new[(k[0], names[l], k[2])] = cells[k] * (f if l in hit else 1)
    new = dict(sorted(new.items()))
    return name, s, shape, [across_test(new, rng, 10, 50, 499)[1] < .05]


def gate(cells, reps=300):
    jobs = [(n, s, r, cells, sh) for n in ("D1", "D2", "D3") for sh in (False, True) for s in SCALES
            if not (sh and s != 1.10) for r in range(reps)]
    tab = defaultdict(list)
    with Pool(4) as pool:
        for n, s, sh, r in pool.imap_unordered(gate_one, jobs, 20):
            tab[(n, "spacing" if sh else "tempo", s)].append(r)
    for k, v in sorted(tab.items()):
        print(*k, *(f"{x:.3f}" for x in np.mean(v, 0)), flush=True)


# score

def published(path):
    """The literal published steps: no date repair, no duplicate removal, label 0 kept."""
    by = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if r["CodaType"] == "1+1+3" and r["IDN"]:
            by[r["IDN"]] += [float(r[f"ICI{i}"]) for i in range(1, 10) if float(r[f"ICI{i}"]) > 0]
    top = sorted(by, key=lambda k: -len(by[k]))[:4]
    out = []
    for a, b in itertools.combinations(top, 2):
        d = full(np.array(by[a]), np.array(by[b]))
        out.append((a, b, len(by[a]), len(by[b]), round(d, 4), float(ks_p(d, len(by[a]), len(by[b])))))
    return out


def classes(cells, rng, m=10, draws=200):
    val, rej = defaultdict(list), defaultdict(list)
    for k, v in cells.items():
        if len(v) >= 2 * m:
            d = draws_within(v, rng, m, draws)
            val["H"].append((k[1], d.mean())); rej["H"].append((k[1], d))
    for p, q in itertools.combinations(cells, 2):
        c = kind(p, q)
        d = draws_between(cells[p], cells[q], rng, m, draws)
        val[c].append((pair_group(c, p, q), d.mean())); rej[c].append((pair_group(c, p, q), d))
    n = m * next(iter(cells.values())).shape[1]
    out = {}
    for c in val:
        share = [np.mean(list(group_mean((g, (ks_p(d, n, n) < al).mean()) for g, d in rej[c]).values())) for al in (.05, .001)]
        out[c] = dict(pairs=len(val[c]), groups=len(group_mean(val[c])), mean=round(float(np.mean(list(group_mean(val[c]).values()))), 4),
                      p05=round(float(share[0]), 3), p001=round(float(share[1]), 3))
    return out, {c: group_mean(v) for c, v in val.items()}


def centred(cells, part):
    v = {k: np.log(c).mean(0) for k, c in cells.items()}
    out = defaultdict(list)
    for p, q in itertools.combinations(cells, 2):
        a, b = v[p], v[q]
        d = abs(a.mean() - b.mean()) if part == "tempo" else np.linalg.norm((a - a.mean()) - (b - b.mean()))
        out[kind(p, q)].append((pair_group(kind(p, q), p, q), d))
    return {c: round(float(np.mean(list(group_mean(x).values()))), 4) for c, x in out.items()}


def summary(cells, m=10, draws=200, n=2000, ci="boot"):
    rng = np.random.default_rng(SEED)
    out, g = classes(cells, rng, m, draws)
    h, d, lim = day_test(cells, rng, m, draws, ci)
    r = {"classes": out, "D1": dict(mean=round(float(d.mean()), 4), ci=[round(float(x), 4) for x in lim],
                                     whales={w: round(float(x), 4) for w, x in zip(h, d)})}
    if "A" in g and "B" in g:
        a, b = np.array(list(g["A"].values())), np.array(list(g["B"].values()))
        z = a[rng.integers(0, len(a), (5000, len(a)))].mean(1) - b[rng.integers(0, len(b), (5000, len(b)))].mean(1)
        r["D4"] = dict(diff=round(float(a.mean() - b.mean()), 4), ci=[round(float(x), 4) for x in np.quantile(z, (.025, .975))])
        r["D2"] = same_day_test(same_day_blocks(cells), rng, n)
        r["D3"] = across_test(cells, rng, m, draws, 5 * n)
    return r


def recordings(path):
    import openpyxl
    check(path, S82R)
    ws = openpyxl.load_workbook(path, read_only=True)["allcodas"]
    it = ws.iter_rows(values_only=True)
    head = list(next(it))
    k, r = head.index("codaNUM2018"), head.index("REC")
    return {int(row[k]): row[r] for row in it if row[k] is not None}


def score(p1, p2):
    raw = load(p1)
    rows = dedupe(raw)
    cells = cells_of(rows)
    print("rows", len(raw), "after duplicates", len(rows), "named", sum(r["idn"] not in ("0", "9999") for r in rows),
          "cells", len(cells), "classes", dict(Counter(kind(p, q) for p, q in itertools.combinations(cells, 2))))
    print("PUBLISHED"); [print(" ", *x) for x in published(p1)]
    print("MAIN", json.dumps(summary(cells), indent=1))
    print("WHOLE CELLS, one whale on two days")
    cnt = Counter()
    for p, q in itertools.combinations(cells, 2):
        c = kind(p, q)
        d = full(cells[p], cells[q]); pv = float(ks_p(d, cells[p].size, cells[q].size))
        cnt[c, "all"] += 1; cnt[c, "p<.05"] += pv < .05; cnt[c, "p<.001"] += pv < .001
        if c in ("A", "B", "Blate"):
            print(" ", c, p[1], q[1], p[2], q[2], len(cells[p]), len(cells[q]), f"{d:.10f}", f"{pv:.2g}")
    print(dict(cnt))
    rec = recordings(p2)
    rng = np.random.default_rng(SEED)
    by = defaultdict(list)
    for r in rows:
        if r["idn"] not in ("0", "9999"):
            by[(r["idn"], r["date"], rec[r["key"]], r["unit"])].append(r["g"])
    by = {k: np.array(v) for k, v in sorted(by.items()) if len(v) >= 10}
    R, B = [], []
    for p, q in itertools.combinations(by, 2):
        if p[1] != q[1]:
            continue
        t = draws_between(by[p], by[q], rng).mean()
        if p[0] == q[0]:
            R.append(((p[0], p[1]), t))
        elif p[2] == q[2] and p[3] == q[3] and p[1] < "2013":
            B.append((p[1], t))
    print("R", group_mean((k[0], v) for k, v in group_mean(R).items()), "mean",
          round(float(np.mean(list(group_mean((k[0], v) for k, v in group_mean(R).items()).values()))), 4))
    print("B in one recording", len(B), group_mean(B), "mean", round(float(np.mean(list(group_mean(B).values()))), 4))
    print("SENSITIVITY")
    show = lambda t, r: print(" ", t, "|", *(f"{c} {v['mean']:.3f}/{v['pairs']}" for c, v in sorted(r["classes"].items()) if c != "X"),
                              "| D1", r["D1"]["mean"], r["D1"]["ci"], "| D2", *(f"{x:.4f}" for x in r["D2"]), "| D3", *(f"{x:.4f}" for x in r["D3"][:2]), "| D4", r["D4"]["diff"], r["D4"]["ci"], flush=True)
    for m in (8, 15):
        show(f"min {m}", summary(cells_of(rows, m), m, n=1000))
    show("duplicate kept", summary(cells_of(raw), n=1000))
    show("Duration", summary(cells_of(rows, field="dur"), n=1000))
    for part in ("tempo", "spacing"):
        print(" ", part, centred(cells, part))
    for w in sorted({k[1] for k in cells}):
        show(f"without {w}", summary({k: v for k, v in cells.items() if k[1] != w}, n=1000))
    for u in "J":
        show(f"without unit {u}", summary({k: v for k, v in cells.items() if k[0] != u}, n=1000))
    for d in sorted({k[2] for k in cells}):
        show(f"without {d}", summary({k: v for k, v in cells.items() if k[2] != d}, 10, 100, 500))
    import datetime as dt
    era, gap = defaultdict(list), defaultdict(list)
    for p, q in itertools.combinations(cells, 2):
        if p[1] == q[1]:
            t = draws_between(cells[p], cells[q], rng).mean()
            era["early-late"[: 5 if early(p) and early(q) else None] if early(p) else "late"].append((p[1], t))
            gap["<=60 d" if (dt.date.fromisoformat(q[2]) - dt.date.fromisoformat(p[2])).days <= 60 else ">60 d"].append((p[1], t))
    for t in (era, gap):
        for k, v in t.items():
            print("  A", k, "pairs", len(v), "whales", len(group_mean(v)), round(float(np.mean(list(group_mean(v).values()))), 4))


if __name__ == "__main__":
    p1, p2, what = sys.argv[1:]
    if what == "gate":
        gate(cells_of(dedupe(load(p1))))
    else:
        score(p1, p2)
