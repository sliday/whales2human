"""Tempo news heard in full against news that could not have been heard. See plan.md.

python3 -I experiments/tempo-news/score.py --plant S19A.csv   (planted worlds, no real tempo between callers)
python3 -I experiments/tempo-news/score.py S19A.csv [S01.csv]
Needs NumPy.
"""
import csv, hashlib, math, re, statistics, sys
from collections import defaultdict
import numpy as np

SHA = {"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "S19A",
       "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2": "S01"}
SEED, DRAWS = 20261223, 4999


def close(g, h, tol):
    return len(g) == len(h) and all(abs(a - b) <= tol for a, b in zip(g, h))


def load(path):
    name = SHA.get(hashlib.sha256(open(path, "rb").read()).hexdigest())
    if not name:
        raise SystemExit("unknown input version")
    rows = []
    for line, r in enumerate(csv.DictReader(open(path, newline="", encoding="utf-8-sig")), 2):
        try:
            n, t = int(float(r["nClicks"])), float(r["TsTo"])
        except ValueError:
            continue
        w = r["Whale"].strip()
        if not w or not 3 <= n <= 41:
            continue
        g = [float(r.get(f"ICI{k}") or 0) for k in range(1, n)]
        if min(g) <= 0:
            continue
        tag = re.match(r"sw\d+[a-z]", r["REC"]).group(0) if name == "S01" else r["Tag"]
        focal = (w == "1") if name == "S01" else r["Focal"] in ("1", "1.0")
        med = statistics.median(g)
        rows.append(dict(line=line, tag=tag, date=re.sub(r"\D", "", tag), rec=r["REC"], w=w, t=t, g=g,
                         end=t + sum(g), focal=focal, kind=(n, tuple(v > 1.5 * med for v in g)),
                         x=math.log(sum(g) / len(g)), x1=math.log(g[0])))
    bad = set()
    foc = defaultdict(list)
    for r in rows:
        if r["focal"]:
            foc[r["date"], len(r["g"])].append(r)
    for v in foc.values():
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                if a["tag"] != b["tag"] and close(a["g"], b["g"], .002):
                    bad |= {a["line"], b["line"]}
    rows = [r for r in rows if r["line"] not in bad]
    kinds = defaultdict(list)
    for r in rows:
        kinds[r["kind"]].append(r)
    keep = []
    for v in kinds.values():
        if len(v) >= 10:
            m, m1 = (sum(r[c] for r in v) / len(v) for c in ("x", "x1"))
            for r in v:
                r["z"], r["z1"] = r["x"] - m, r["x1"] - m1
            keep += v
    return name, sorted(keep, key=lambda r: (r["tag"], r["rec"], r["t"], r["line"])), len(bad)


def pairs(rows, copy_tol=.005):
    recs = defaultdict(list)
    for r in rows:
        recs[r["tag"], r["rec"]].append(r)
    for v in recs.values():
        for r in v:
            old = [q for q in v if q["w"] == r["w"] and q["end"] < r["t"] and r["t"] - q["t"] <= 60]
            r["prev"] = max(old, key=lambda q: q["t"]) if old else None
    out, lost, seen = [], defaultdict(int), defaultdict(list)
    for (tag, _), v in recs.items():
        for b in v:
            other = [q for q in v if q["w"] != b["w"] and q["t"] <= b["t"]]
            if not b["prev"] or not other:
                lost["no history or no cue"] += 1
                continue
            a = max(other, key=lambda q: (q["t"], q["line"]))
            if b["t"] < a["t"] + a["g"][0]:
                arm = "deaf"
            elif b["t"] < a["end"] + .5:
                arm = "partly"
            elif b["t"] <= a["end"] + 5:
                arm = "heard"
            else:
                lost["cue too old"] += 1
                continue
            if not a["prev"]:
                lost["cue has no history"] += 1
                continue
            if close(a["g"], b["g"], copy_tol):
                lost["copy " + arm] += 1
                continue
            if any(p["tag"] != tag and close(p["a"]["g"], a["g"], .002) and close(p["b"]["g"], b["g"], .002)
                   for p in seen[b["date"]]):
                lost["same pair on another tag"] += 1
                continue
            p = dict(tag=tag, date=b["date"], arm=arm, a=a, b=b)
            out.append(p)
            seen[b["date"]].append(p)
    return out, dict(lost)


def moments(ps, z="z", equal=False):
    """X'X and X'y per date, so that resampling dates is a sum."""
    M = {}
    for d in sorted({p["date"] for p in ps}):
        q = [p for p in ps if p["date"] == d]
        X = np.array([[1, p["a"][z], p["b"]["prev"][z], p["a"]["prev"][z]] for p in q])
        y = np.array([p["b"][z] for p in q])
        w = 1 / len(q) if equal else 1
        M[d] = (w * X.T @ X, w * X.T @ y)
    return M


def slope(M, dates):
    use = [M[d] for d in dates if d in M]
    if not use:
        return math.nan
    return (np.linalg.pinv(sum(m[0] for m in use)) @ sum(m[1] for m in use))[1]


def score(ps, z="z", equal=False, draws=DRAWS, arms=("heard", "deaf")):
    H, F = (moments([p for p in ps if p["arm"] == s], z, equal) for s in arms)
    dates = sorted(set(H) | set(F))
    rng = np.random.default_rng(SEED)
    boot = np.array([[slope(H, s), slope(F, s)] for s in (rng.choice(dates, len(dates)) for _ in range(draws))])
    kh, kd = slope(H, dates), slope(F, dates)
    ci = lambda v: tuple(np.nanpercentile(v, [2.5, 97.5]))
    loo = {d: slope(H, [e for e in dates if e != d]) - slope(F, [e for e in dates if e != d]) for d in dates}
    return dict(kh=kh, kd=kd, D=kh - kd, ch=ci(boot[:, 0]), cd=ci(boot[:, 1]), cD=ci(boot[:, 0] - boot[:, 1]), loo=loo)


def verdict(r):
    if r["cD"][0] > 0 and min(r["loo"].values()) > 0:
        return "FOLLOWING SUPPORTED"
    if r["cd"][0] > 0 and r["cD"][1] < .15:
        return "HEARING NOT NEEDED"
    return "INCONCLUSIVE"


def show(label, ps, **k):
    r = score(ps, **k)
    n = [sum(p["arm"] == s for p in ps) for s in k.get("arms", ("heard", "deaf"))]
    f = lambda c: f"[{c[0]:+.3f}, {c[1]:+.3f}]"
    print(f"{label:34s} n {n[0]:4d}/{n[1]:3d}  heard {r['kh']:+.3f} {f(r['ch'])}  deaf {r['kd']:+.3f} {f(r['cd'])}  D {r['D']:+.3f} {f(r['cD'])}")
    return r


def plant(rows, ps, share, rng):
    """Replace every tempo. Own slow part (120 s), part shared by the recording (20 s), noise."""
    cue = {p["b"]["line"]: p["a"] for p in ps if p["arm"] == "heard"}
    state = {}
    for r in sorted(rows, key=lambda r: (r["tag"], r["rec"], r["t"], r["line"])):
        val = 0
        for key, tau, sd in (((r["tag"], r["rec"], r["w"]), 120, .10), ((r["tag"], r["rec"]), 20, .08)):
            t0, s0 = state.get(key, (None, 0))
            c = 0 if t0 is None else math.exp(-(r["t"] - t0) / tau)
            s = c * s0 + math.sqrt(1 - c * c) * sd * rng.normal()
            state[key] = (r["t"], s)
            val += s
        r["z"] = val + .05 * rng.normal()
        a = cue.get(r["line"])
        if a is not None and share:
            r["z"] += share * (a["z"] - a["prev"]["z"])


def main():
    args = sys.argv[1:]
    planting = "--plant" in args
    files = [a for a in args if a != "--plant"]
    name, rows, bad = load(files[0])
    ps, lost = pairs(rows)
    dates = sorted({p["date"] for p in ps})
    print(name, "codas", len(rows), "disputed", bad, "left out", lost)
    for s in ("deaf", "partly", "heard"):
        print(f"  {s:7s}", sum(p["arm"] == s for p in ps), {d: sum(p["arm"] == s and p["date"] == d for p in ps) for d in dates})
    if planting:
        rng = np.random.default_rng(SEED)
        for share in (0, .1, .2, .3, .5):
            got = defaultdict(int)
            for _ in range(200):
                plant(rows, ps, share, rng)
                got[verdict(score(ps, draws=499))] += 1
            print("planted share", share, dict(got))
        return
    r = show("PLANNED", ps)
    print("  D without each date", {d: round(v, 3) for d, v in r["loo"].items()})
    print("VERDICT", verdict(r))
    show("first gap only", ps, z="z1")
    show("one kind", [p for p in ps if p["a"]["kind"] == p["b"]["kind"]])
    show("wearer is A or B", [p for p in ps if p["a"]["focal"] or p["b"]["focal"]])
    show("deaf at least 20 ms apart", [p for p in ps if p["arm"] != "deaf" or p["b"]["t"] - p["a"]["t"] >= .02])
    show("copies at 10 ms", pairs(rows, .010)[0])
    show("heard within 2 s", [p for p in ps if p["arm"] != "heard" or p["b"]["t"] <= p["a"]["end"] + 2])
    show("heard after 2 s", [p for p in ps if p["arm"] != "heard" or p["b"]["t"] > p["a"]["end"] + 2])
    show("partly heard against deaf", ps, arms=("partly", "deaf"))
    show("dates weighted equally", ps, equal=True)
    for path in files[1:]:
        name, rows, bad = load(path)
        ps, lost = pairs(rows)
        print(name, "codas", len(rows), "disputed", bad, "left out", lost)
        show(name, ps)


if __name__ == "__main__":
    main()
