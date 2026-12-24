"""Packet 03: does a newcomer predict a return to the earlier clock?
Usage: calc.py DATA_FOLDER [result.json]    all times in integer microseconds"""
import csv, hashlib, json, os, sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
import numpy as np

DATA = sys.argv[1]
FILES = {"S01": ("S01/sperm-whale-dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
         "S19A": ("S19A/retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")}
EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091b 097a 100b 115b 133b 134a".split()
MERGE = {"133b": "133b+134a", "134a": "133b+134a", "078a": "078a+085a", "085a": "078a+085a"}
EARLY_G = {MERGE.get(d, d) for d in EARLY}
LATER_G = {MERGE.get(d, d) for d in LATER}
LO, HI, MS = 20000, 600000, 1000
PREDS = ["H", "half", "opp", "Y", "x", "restore"]


def us(s):
    return int((Decimal(s) * 1000000).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))


def load(view):
    path, digest = FILES[view]
    raw = open(os.path.join(DATA, path), "rb").read()
    assert hashlib.sha256(raw).hexdigest() == digest, "digest"
    rows = []
    for line, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = r["REC"][2:6]
        if tag not in EARLY and tag not in LATER:
            continue
        gaps = []
        for i in range(1, int(float(r["nClicks"]))):
            s = (r.get("ICI%d" % i) or "").strip()
            g = us(s) if s else 0
            if g <= 0:
                break
            gaps.append(g)
        t = us(r["TsTo"])
        clicks = [t]
        for g in gaps:
            clicks.append(clicks[-1] + g)
        rows.append(dict(line=line, rec=r["REC"], role=r["Whale"], group=MERGE.get(tag, tag), t=t, gaps=gaps, clicks=clicks))
    return rows


def ok(g):
    return LO <= g <= HI


def clip(v):
    return min(max(v, LO), HI)


def issues(rows):
    """prefix exclusions in the plan's order, then the arm"""
    by = defaultdict(list)
    for r in rows:
        by[r["rec"]].append(r)
    out, ex = [], Counter()
    for r in rows:
        if len(r["gaps"]) < 3:
            ex["missing_A4"] += 1; continue
        if not all(map(ok, r["gaps"][:3])):
            ex["prefix_out_of_range"] += 1; continue
        a1, a3, a4 = r["clicks"][0], r["clicks"][2], r["clicks"][3]
        if any(q is not r and q["role"] == r["role"] and a1 <= q["t"] <= a4 for q in by[r["rec"]]):
            ex["same_role_onset"] += 1; continue
        b = [q["t"] for q in by[r["rec"]] if q["role"] != r["role"] and a3 <= q["t"] <= a4]
        if not b:
            arm = "none"
        elif len(b) == 1 and b[0] - a3 > 5 * MS and a4 - b[0] > 5 * MS:
            arm = "entry"
        else:
            ex["ambiguous"] += 1; continue
        y = r["gaps"][3] if len(r["gaps"]) > 3 else None
        contact = any(a4 - 5 * MS <= c <= a4 for q in by[r["rec"]] if q["role"] != r["role"] for c in q["clicks"])
        out.append(dict(r, arm=arm, a=r["gaps"][0], b=r["gaps"][1], x=r["gaps"][2], contact=contact,
                        y=y if y is not None and ok(y) else None,
                        ystate="missing" if y is None else ("ok" if ok(y) else "out_of_range")))
    return out, ex


def forecast(iss, rows, donor_groups=None):
    """add X, Y, D, H and the predictions; donors never from the issue's own group"""
    don = [r for r in rows if len(r["gaps"]) >= 4 and all(map(ok, r["gaps"][:4]))
           and (donor_groups is None or r["group"] in donor_groups)]
    G = np.array([r["gaps"][:4] for r in don], dtype=np.int64)
    L = np.array([r["line"] for r in don])
    grp = np.array([r["group"] for r in don])
    out = []
    for i in iss:
        keep = grp != i["group"]
        g, l = G[keep], L[keep]
        assert len(g) >= 21
        d2 = abs(g[:, 0] - i["a"]) + abs(g[:, 1] - i["b"])
        n = np.lexsort((l, d2))[:21]
        X, Y = int(np.median(g[n, 2])), int(np.median(g[n, 3]))
        n = np.lexsort((l, d2 + abs(g[:, 2] - i["x"])))[:21]
        H = int(np.median(g[n, 3]))
        D = i["x"] - X
        p = dict(H=clip(H), half=clip(H - D / 2), opp=clip(H + D / 2), Y=clip(Y), x=clip(i["x"]), restore=clip(Y - D))
        j = dict(i, X=X, Yhat=Y, D=D, Hraw=H, p=p)
        if i["y"] is not None:
            j["e"] = {k: abs(i["y"] - v) for k, v in p.items()}
            j["recov"] = abs(D + i["y"] - Y) < abs(D)
        out.append(j)
    return out, len(don)


def match(iss):
    S = defaultdict(lambda: ([], []))
    for i in iss:
        S[i["rec"], i["role"]][i["arm"] == "entry"].append(i)
    edges = []
    for none, entry in S.values():
        for e in entry:
            for c in none:
                if e["D"] * c["D"] <= 0 or min(abs(e["D"]), abs(c["D"])) < 5 * MS or abs(e["D"] - c["D"]) > 15 * MS:
                    continue
                d = [abs(e[k] - c[k]) for k in "abx"]
                if max(d) > 30 * MS:
                    continue
                edges.append((sum(d) + abs(e["D"] - c["D"]), abs(e["t"] - c["t"]), e["line"], c["line"], e, c))
    edges.sort(key=lambda z: z[:4])
    used, pairs = set(), []
    for *_, e, c in edges:
        if e["line"] in used or c["line"] in used:
            continue
        used |= {e["line"], c["line"]}
        pairs.append((e, c))
    return pairs, len(edges)


def geq(vals, groups):
    """mean within group, then over groups"""
    d = defaultdict(list)
    for v, g in zip(vals, groups):
        d[g].append(v)
    return sum(sum(v) / len(v) for v in d.values()) / len(d) if d else float("nan")


def score_pairs(pairs):
    """pairs with both fifth gaps usable; everything in ms"""
    P = [q for q in pairs if q[0]["y"] is not None and q[1]["y"] is not None]
    g = [e["group"] for e, c in P]
    n = len(P)
    r = dict(complete=n, groups=len(set(g)), delayed=sum(e["D"] > 0 for e, c in P), early=sum(e["D"] < 0 for e, c in P),
             groups_with_delayed=len({e["group"] for e, c in P if e["D"] > 0}))
    if not n:
        return r, P
    gain = lambda i, k: (i["e"]["H"] - i["e"][k]) / MS
    def shared(i, e, c):
        return (i["e"]["H"] - abs(i["y"] - clip(i["Hraw"] - (e["D"] + c["D"]) / 4))) / MS
    contrast = [gain(e, "half") - gain(c, "half") for e, c in P]
    r["primary"] = geq(contrast, g); r["primary_pooled"] = sum(contrast) / n
    for nm, s in (("entry", 0), ("comparison", 1)):
        m = [q[s] for q in P]
        r[nm + "_gain"] = geq([gain(i, "half") for i in m], g)
        r[nm + "_gain_pooled"] = sum(gain(i, "half") for i in m) / n
        r[nm + "_opposite_gain"] = geq([gain(i, "opp") for i in m], g)
        for k in PREDS:
            r["%s_mae_%s" % (nm, k)] = geq([i["e"][k] / MS for i in m], g)
        r[nm + "_recovery"] = geq([float(i["recov"]) for i in m], g)
        r[nm + "_recovery_n"] = sum(i["recov"] for i in m)
        r[nm + "_wtl_half_vs_H"] = [sum(gain(i, "half") > 0 for i in m), sum(gain(i, "half") == 0 for i in m), sum(gain(i, "half") < 0 for i in m)]
        r[nm + "_abs_a_minus_b_ms"] = sum(abs(i["a"] - i["b"]) for i in m) / n / MS
        r[nm + "_shared_gain"] = geq([shared(q[s], *q) for q in P], g)
    r["opposite_contrast"] = r["entry_opposite_gain"] - r["comparison_opposite_gain"]
    r["shared_contrast"] = r["entry_shared_gain"] - r["comparison_shared_gain"]
    r["omission"] = {h: geq([v for v, k in zip(contrast, g) if k != h], [k for k in g if k != h]) for h in sorted(set(g))}
    r["per_group"] = {h: [g.count(h), sum(v for v, k in zip(contrast, g) if k == h) / g.count(h)] for h in sorted(set(g))}
    for nm, G in (("earlier", EARLY_G), ("later", LATER_G)):
        z = [(v, k) for v, k in zip(contrast, g) if k in G]
        r["primary_" + nm] = [len(z), geq(*zip(*z)) if z else None]
    for nm, s in (("delayed", 1), ("early", -1)):
        z = [(v, k) for v, k, (e, c) in zip(contrast, g, P) if e["D"] * s > 0]
        r["primary_" + nm] = [len(z), geq(*zip(*z)) if z else None]
    miss = sorted((e["line"], c["line"]) for e, c in P if gain(e, "half") < 0)
    r["first_miss_entry_row"] = miss[0] if miss else None
    return r, P


def support(iss, pairs):
    m = {i["line"] for q in pairs for i in q}
    both = sum(e["y"] is not None and c["y"] is not None for e, c in pairs)
    one = sum((e["y"] is None) != (c["y"] is None) for e, c in pairs)
    d = dict(pairs=len(pairs), both_usable=both, one_usable=one, neither_usable=len(pairs) - both - one)
    for arm in ("entry", "none"):
        d["unmatched_" + arm] = sum(i["arm"] == arm and i["line"] not in m for i in iss)
    return d


def all_issue(iss):
    S = [i for i in iss if i["y"] is not None]
    g = [i["group"] for i in S]
    r = {}
    for arm in ("entry", "none"):
        T = [i for i in S if i["arm"] == arm]
        r[arm] = dict(n=len(T), recovery=sum(i["recov"] for i in T) / len(T), **{"mae_" + k: sum(i["e"][k] for i in T) / len(T) / MS for k in PREDS})
        for k in PREDS[1:]:
            d = [i["e"]["H"] - i["e"][k] for i in T]
            r[arm]["wtl_" + k] = [sum(v > 0 for v in d), sum(v == 0 for v in d), sum(v < 0 for v in d)]
    for k in ("half", "opp"):
        d = [(i["e"]["H"] - i["e"][k]) / MS if i["arm"] == "entry" else 0. for i in S]
        r["deployment_gain_" + k] = dict(group_equal=geq(d, g), pooled=sum(d) / len(d))
    return r


def run(view):
    rows = load(view)
    iss, ex = issues(rows)
    out = dict(rows=len(rows), recs=len({r["rec"] for r in rows}), excluded=dict(ex), issued=dict(Counter(i["arm"] for i in iss)))
    for arm in ("entry", "none"):
        out["y_" + arm] = dict(Counter(i["ystate"] for i in iss if i["arm"] == arm))
    f, out["donors"] = forecast(iss, rows)
    pairs, out["edges"] = match(f)
    out["support"] = support(f, pairs)
    out["pairs"], P = score_pairs(pairs)
    out["contact_screen"], _ = score_pairs([q for q in P if not (q[0]["contact"] or q[1]["contact"])])
    out["all_issues"] = all_issue(f)
    later = [i for i in iss if i["group"] in LATER_G]
    f2, out["donors_earlier"] = forecast(later, rows, EARLY_G)
    p2, _ = match(f2)
    out["later_earlier_templates_support"] = support(f2, p2)
    out["later_earlier_templates"], _ = score_pairs(p2)
    return out


def verdict(s01, s19):
    p = s01["pairs"]
    if p["complete"] < 30 or p["groups"] < 4 or p["groups_with_delayed"] < 2:
        return "inconclusive", dict(pairs=p["complete"], groups=p["groups"], groups_with_delayed=p["groups_with_delayed"])
    t = {"primary>=1": p["primary"] >= 1, "entry_gain>=1": p["entry_gain"] >= 1,
         "entry_beats_opposite": p["entry_mae_half"] < p["entry_mae_opp"], "entry_beats_x": p["entry_mae_half"] < p["entry_mae_x"],
         "recovery_more_after_entry": p["entry_recovery"] > p["comparison_recovery"], "shared>0": p["shared_contrast"] > 0,
         "all_omissions>0": all(v > 0 for v in p["omission"].values())}
    s = {nm: q["complete"] >= 10 and q["groups"] >= 2 and q["primary"] > 0
         for nm, q in (("contact", s01["contact_screen"]), ("S19A", s19["pairs"]), ("later", s01["later_earlier_templates"]))}
    v = "fail" if not all(t.values()) else ("exploratory candidate" if all(s.values()) else "not confirmed")
    return v, dict(primary_tests=t, secondary_tests=s)


if __name__ == "__main__":
    A, B = run("S01"), run("S19A")
    v, why = verdict(A, B)
    res = dict(S01=A, S19A=B, verdict=v, tests=why)
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], "w"), indent=1)
