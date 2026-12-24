"""Independent recount of the descent-beat plan, written from the plan text alone.

usage: python -I recount.py clall.txt ListOfTagsUsed.txt [dives.csv]
"""
import csv
import hashlib
import itertools
import re
import sys

import numpy as np

SHA = {
    "clicks": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "tags": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}
# Plan table, "Forecast from the past alone": const, z0, zw, v, v2, prev[, beat]
BASE = np.array([-6.647, -0.2405, 0.4109, -8.768, -26.50, 0.3560])
BEAT = np.array([-1.861, -0.0838, 0.4925, 51.47, -63.77, 0.3015, 328.6])
PLAN_COUNTS = {"dev": (196, 22), "A": (202, 27), "B": (268, 23), "spent": (35, 5)}
SETS = ("dev", "A", "B", "spent")

# The main reading. Every alternative below changes one of these entries.
MAIN = dict(
    gaps_from_all=False,   # silences measured between depth-bearing clicks (rule 1 first)
    dedupe_first=False,    # drop missing depths, then equal times
    iv_strict=False,       # intervals 0.2 and 3 s inclusive
    lo_click_strict=False, # last-minute clicks: u >= 120
    lo_iv_strict=True,     # last-minute intervals: u > 120
    hi_strict=False,       # u <= 180
)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def read_tags(path):
    out = {}
    with open(path) as f:
        next(f)
        for line in f:
            p = line.replace('"', "").split()
            out[p[1]] = (p[2], int(p[3]))
    return out


def read_clicks(path, keep):
    raw = {t: ([], []) for t in keep}
    with open(path) as f:
        next(f)
        for line in f:
            p = line.split()
            tag = p[2].strip('"')
            if tag in raw:
                raw[tag][0].append(float("nan") if p[1] == "NA" else float(p[1]))
                raw[tag][1].append(float("nan") if p[3] == "NA" else float(p[3]))
    return {t: (np.array(a), np.array(b)) for t, (a, b) in raw.items()}


def which_set(tag, place, year):
    if place == "Azores":
        return "B"
    if place == "Dominica":
        if year in (2014, 2015):
            return "dev"
        return "A" if tag == "sw18_083a" else "spent"
    if place == "GoM" and year in (2001, 2002):
        return "dev"
    return "A"


def date_of(tag):
    return re.sub(r"[A-Za-z]+$", "", tag)


def slope(x, y):
    x = x - x.mean()
    d = float(x @ x)
    return float(x @ (y - y.mean())) / d if d > 0 else float("nan")


def sort_unique(t, z):
    o = np.argsort(t, kind="stable")
    t, z = t[o], z[o]
    first = np.ones(len(t), bool)
    first[1:] = t[1:] != t[:-1]
    return t[first], z[first]


def dives_of(t, z, o):
    """Eligible dives of one record, in time order."""
    ok_t = np.isfinite(t)
    t, z = t[ok_t], z[ok_t]
    all_t = np.unique(t)
    if o["dedupe_first"]:
        t, z = sort_unique(t, z)
        k = np.isfinite(z)
        t, z = t[k], z[k]
    else:
        k = np.isfinite(z)
        t, z = sort_unique(t[k], z[k])
    if not len(t):
        return []
    if o["gaps_from_all"]:
        starts_all = all_t[np.r_[True, np.diff(all_t) >= 300]]
        idx = np.unique(np.searchsorted(t, starts_all))
        cuts = idx[idx < len(t)]
    else:
        cuts = np.flatnonzero(np.r_[True, np.diff(t) >= 300])
    ends = np.r_[cuts[1:], len(t)]
    out = []
    for a, b in zip(cuts, ends):
        tt, zz = t[a:b], z[a:b]
        u = tt - tt[0]
        early = u < 180 if o["hi_strict"] else u <= 180
        last = early & (u > 120 if o["lo_click_strict"] else u >= 120)
        iv, ui = np.diff(tt), u[1:]
        good = (iv > 0.2) & (iv < 3) if o["iv_strict"] else (iv >= 0.2) & (iv <= 3)
        good &= early[1:]
        late = good & (ui > 120 if o["lo_iv_strict"] else ui >= 120)
        if good.sum() < 30 or late.sum() < 10 or last.sum() < 10:
            continue
        v2 = slope(u[last], zz[last])
        if not v2 >= 0.5:
            continue
        out.append(dict(start=float(tt[0]), z0=float(zz[0]), zw=float(zz[early][-1]),
                        v=slope(u[early], zz[early]), v2=v2,
                        beat=float(np.median(iv[late])), y=float(zz.max())))
    return out


def build(clicks, tags, o):
    rows = []
    for tag, (place, year) in tags.items():
        dv = dives_of(*clicks[tag], o)
        for i in range(1, len(dv)):
            past, d = dv[:i], dv[i]
            mean = {k: np.mean([p[k] for p in past]) for k in ("z0", "zw", "v", "v2", "beat", "y")}
            r = dict(d, tag=tag, date=date_of(tag), place=place, set=which_set(tag, place, year),
                     prev=past[-1]["y"], dy=d["y"] - mean["y"], d_prev=past[-1]["y"] - mean["y"])
            for k in ("z0", "zw", "v", "v2", "beat"):
                r["d_" + k] = d[k] - mean[k]
            rows.append(r)
    return rows


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def test1(rows, seed=1):
    n = {}
    for r in rows:
        n[r["tag"]] = n.get(r["tag"], 0) + 1
    rows = [r for r in rows if n[r["tag"]] > 1]
    tag = np.array([r["tag"] for r in rows])
    date = np.array([r["date"] for r in rows])
    M = np.column_stack([col(rows, k) for k in ("beat", "y", "z0", "zw", "v", "v2", "prev")])
    for t in np.unique(tag):
        M[tag == t] -= M[tag == t].mean(axis=0)
    X = M[:, 2:]
    res = M[:, :2] - X @ np.linalg.lstsq(X, M[:, :2], rcond=None)[0]
    rb, ry = res.T
    ds = np.unique(date)
    s = np.array([(rb * ry)[date == d].sum() for d in ds])
    tol = 1e-9 * np.abs(s).sum()
    if len(ds) <= 16:
        signs = np.array(list(itertools.product((1, -1), repeat=len(ds))), float)
    else:
        signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(100_000, len(ds)))
    return dict(n=len(rows), slope=(rb @ ry) / (rb @ rb), r=(rb @ ry) / np.sqrt((rb @ rb) * (ry @ ry)),
                p=float(np.mean(signs @ s >= s.sum() - tol)), pos=int((s > 0).sum()), dates=len(ds))


def design(rows, beat):
    ks = ["d_z0", "d_zw", "d_v", "d_v2", "d_prev"] + (["d_beat"] if beat else [])
    return np.column_stack([np.ones(len(rows))] + [col(rows, k) for k in ks])


def fit(rows, beat, how="row"):
    n = {}
    for r in rows:
        n[r["date"]] = n.get(r["date"], 0) + 1
    w = np.array([1 / np.sqrt(n[r["date"]]) for r in rows])  # the plan's weight
    f = {"row": w, "loss": np.sqrt(w), "none": np.ones(len(w))}[how]
    return np.linalg.lstsq(design(rows, beat) * f[:, None], col(rows, "dy") * f, rcond=None)[0]


def gain(rows, e0, e1, seed=1):
    date = np.array([r["date"] for r in rows])
    ds = np.unique(date)
    s0 = np.array([(e0[date == d] ** 2).sum() for d in ds])
    s1 = np.array([(e1[date == d] ** 2).sum() for d in ds])
    pick = np.random.default_rng(seed).integers(0, len(ds), size=(10_000, len(ds)))
    boot = 100 * (1 - s1[pick].sum(1) / s0[pick].sum(1))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return dict(rmse0=np.sqrt(s0.sum() / len(rows)), rmse1=np.sqrt(s1.sum() / len(rows)),
                gain=100 * (1 - s1.sum() / s0.sum()), lo=lo, hi=hi, better=int((s1 < s0).sum()), dates=len(ds))


def test2(rows, b0=BASE, b1=BEAT, seed=1):
    y = col(rows, "dy")
    return gain(rows, y - design(rows, False) @ b0, y - design(rows, True) @ b1, seed)


def loo_dates(rows, how):
    y, e0, e1 = col(rows, "dy"), np.zeros(len(rows)), np.zeros(len(rows))
    date = np.array([r["date"] for r in rows])
    for d in np.unique(date):
        tr = [r for r in rows if r["date"] != d]
        te = np.flatnonzero(date == d)
        part = [rows[i] for i in te]
        e0[te] = y[te] - design(part, False) @ fit(tr, False, how)
        e1[te] = y[te] - design(part, True) @ fit(tr, True, how)
    return gain(rows, e0, e1)


def s1(t):
    return (f"slope {t['slope']:8.1f} m/s  partial r {t['r']:+.3f}  p {t['p']:.5f}  "
            f"dates + {t['pos']}/{t['dates']}  (dives {t['n']})")


def s2(g):
    return (f"RMSE {g['rmse0']:.2f} -> {g['rmse1']:.2f} m  gain {g['gain']:+.2f}%  "
            f"95% {g['lo']:+.2f} to {g['hi']:+.2f}  dates better {g['better']}/{g['dates']}")


def main():
    f_clicks, f_tags = sys.argv[1:3]
    for name, path in (("clicks", f_clicks), ("tags", f_tags)):
        assert sha256(path) == SHA[name], f"{name}: hash differs from the plan"
    tags = read_tags(f_tags)
    clicks = read_clicks(f_clicks, tags)
    miss = {t: int((~np.isfinite(z)).sum()) for t, (_, z) in clicks.items()}
    print("tags", len(tags), "| clicks", sum(len(a) for a, _ in clicks.values()),
          "| clicks without depth", sum(miss.values()), {t: m for t, m in miss.items() if m},
          "| tags without clicks", [t for t in tags if not len(clicks[t][0])])

    rows = build(clicks, tags, MAIN)
    by = {s: [r for r in rows if r["set"] == s] for s in SETS}
    print("\nCOUNTS (scored dives / dates / tags; plan)")
    for s in SETS:
        print(f"  {s:6s} {len(by[s])} / {len({r['date'] for r in by[s]})} / {len({r['tag'] for r in by[s]})}"
              f"   plan {PLAN_COUNTS[s]}")
    print("\nTEST 1")
    for s in SETS:
        print(f"  {s:6s}", s1(test1(by[s])))
    print("\nTEST 2, coefficients as printed in the plan")
    for s in SETS:
        print(f"  {s:6s}", s2(test2(by[s])), "(in-sample)" if s == "dev" else "")

    print("\nDEVELOPMENT FIT (const z0 zw v v2 prev beat)")
    np.set_printoptions(precision=5, suppress=True, linewidth=160)
    print("  plan          ", BASE, BEAT)
    for how, text in (("row", "row times w    "), ("loss", "loss weighted w"), ("none", "unweighted     ")):
        b0, b1 = fit(by["dev"], False, how), fit(by["dev"], True, how)
        print(" ", text, b0, b1)
        for s in ("A", "B", "spent"):
            print(f"      {s:6s}", s2(test2(by[s], b0, b1)))
        print("      one date out:", s2(loo_dates(by["dev"], how)))

    print("\nSEED SPREAD (seeds 1 to 20)")
    for s in ("A", "B"):
        ps = [test1(by[s], k)["p"] for k in range(1, 21)]
        gs = [test2(by[s], seed=k) for k in range(1, 21)]
        print(f"  {s} p {min(ps):.5f} to {max(ps):.5f}; low end {min(g['lo'] for g in gs):+.2f} to "
              f"{max(g['lo'] for g in gs):+.2f}; high end {min(g['hi'] for g in gs):+.2f} to {max(g['hi'] for g in gs):+.2f}")

    print("\nOTHER READINGS")
    alts = {
        "silence measured over all clicks, with or without depth": dict(gaps_from_all=True),
        "equal times removed before missing depths": dict(dedupe_first=True),
        "0.2 and 3 s excluded": dict(iv_strict=True),
        "last-minute clicks u > 120": dict(lo_click_strict=True),
        "last-minute intervals u >= 120": dict(lo_iv_strict=False),
        "forecast u < 180": dict(hi_strict=True),
    }
    key = lambda r: (r["tag"], r["start"])
    base = {key(r) for r in rows}
    for text, ch in alts.items():
        alt = build(clicks, tags, dict(MAIN, **ch))
        new = {key(r) for r in alt}
        print(f"  {text}: only main {sorted(base - new)}, only here {sorted(new - base)}")
        for s in ("dev", "A", "B", "spent"):
            a = [r for r in alt if r["set"] == s]
            t, g = test1(a), test2(a)
            print(f"    {s:6s} {len(a)}/{len({r['date'] for r in a})} slope {t['slope']:.1f} p {t['p']:.5f} gain {g['gain']:+.2f}%")

    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["tag", "set", "start_s", "beat_s", "outcome_m"])
            for r in rows:
                w.writerow([r["tag"], r["set"], repr(r["start"]), repr(r["beat"]), repr(r["y"])])


if __name__ == "__main__":
    main()
