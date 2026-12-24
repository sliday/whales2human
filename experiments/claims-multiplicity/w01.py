"""W01 recounted from the text of discoveries/closing.md. python -I w01.py DATA"""
import os, sys, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from readers import *

COLLS = ["dominica", "may", "birth", "pacific", "galapagos"]
CARIB = COLLS[:3]


def pace(g):
    if max(g[0], g[1]) >= 0.1:
        j = 0 if g[0] >= g[1] else 1
        w = g[j + 1:j + 7]
    else:
        w = g[:6]
    return st.median(w)


def eligible(r):
    g = r["g"]
    if len(g) < 8 or min(g[:8]) < 0.015 or max(g[:2]) > 0.23:
        return False
    r["pace"] = pace(g)
    r["n"] = len(g) + 1
    return 0.03 <= r["pace"] <= 0.06


def trigger(r, thr=0.1):
    return next((i + 1 for i in range(8, len(r["g"]) + 1) if r["g"][i - 1] >= thr), None)


def score(rows, thr=0.1):
    el = [r for r in rows if eligible(r)]
    out = []
    for r in el:
        k = trigger(r, thr)
        if k is None:
            continue
        t = sum(r["g"][:k - 1])
        c = dict(r, k=k, hit=int(r["n"] - k <= 2), left=r["n"] - k)
        same = [q for q in el if q is not r and q["date"] == r["date"] and q["n"] >= k]
        peers = []
        for q in same:
            if any(x >= thr for x in q["g"][7:k - 1]):
                continue
            dt, dp = abs(sum(q["g"][:k - 1]) - t), abs(q["pace"] - r["pace"])
            if dt <= 0.1 and dp <= 0.01:
                peers.append((dt + 4 * dp, q["row"], q))
        peers.sort(key=lambda x: x[:2])
        top = [p[2] for p in peers[:3]]
        c["peers"] = top
        c["e"] = sum(q["n"] - k <= 2 for q in top) / len(top) if top else None
        c["e_count"] = sum(q["n"] - k <= 2 for q in same) / len(same) if same else None
        allr = [q for q in el if q is not r and q["n"] >= k]
        c["e_coll"] = sum(q["n"] - k <= 2 for q in allr) / len(allr) if allr else None
        out.append(c)
    return el, out


def main():
    root = sys.argv[1]
    print("inputs verified:", verify(root, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "inputs.sha256")))
    D = load(root)
    print("rows dropped, gap count differs from click count:", {k: len(v) for k, v in D["bad"].items()})
    allc, alle = {}, {}
    print("\n== counts as published ==")
    for c in COLLS:
        el, cs = score(D[c])
        allc[c], alle[c] = cs, el
        m = [x for x in cs if x["e"] is not None]
        print(f"{c:10s} rows={len(D[c])} eligible={len(el)} none={len(el)-len(cs)} correct={sum(x['hit'] for x in cs)}/{len(cs)} "
              f"dates={len({x['date'] for x in cs})} | matched {sum(x['hit'] for x in m)}/{len(m)} vs {sum(x['e'] for x in m):.2f} dates={len({x['date'] for x in m})}")
    carib = sum((allc[c] for c in CARIB), [])
    print("caribbean ", sum(x["hit"] for x in carib), "/", len(carib))

    print("\n== R0: share of eligible calls with at most two clicks after click nine ==")
    for c in COLLS:
        e = alle[c]
        print(f"{c:10s} {sum(r['n']<=11 for r in e)}/{len(e)} = {np.mean([r['n']<=11 for r in e]):.3f}")
    print("\n== fixed click: announce the end at click c whenever reached ==")
    for name, group in (("caribbean", CARIB), ("pacific", ["pacific"])):
        e = sum((alle[c] for c in group), [])
        for k in (9, 10, 11, 12, 13):
            r = [x for x in e if x["n"] >= k]
            print(f"{name} c={k}: {sum(x['n']-k<=2 for x in r)}/{len(r)} = {np.mean([x['n']-k<=2 for x in r]):.3f}")
    print("\n== dates ==")
    for exp, nm in (("e_coll", "R1' same click, whole collection"), ("e_count", "R1 same click, same date"), ("e", "R2 published peers")):
        for name, cs in (("caribbean", carib), ("dominica", allc["dominica"]), ("birth", allc["birth"]), ("pacific", allc["pacific"]), ("galapagos", allc["galapagos"])):
            print(date_report(cs, exp, f"{nm.split(' ')[0]} {name}"))
    print("\ncaribbean R2 by date:", {k[1]: (v[0], v[1], round(v[2], 2)) for k, v in by_date(carib).items()})
    print("pacific R2, dates with O != E:", {k[1]: (v[0], v[1], round(v[2], 2)) for k, v in by_date(allc["pacific"]).items() if abs(v[1] - v[2]) > 1e-9})

    print("\n== R3: calls long enough to be wrong (n >= 12, descriptive) and trigger click ==")
    for name, cs in (("caribbean", carib), ("pacific", allc["pacific"])):
        lng = [x for x in cs if x["n"] >= 12]
        lm = [x for x in lng if x["e"] is not None]
        print(name, f"n<=11: {len(cs)-len(lng)} of {len(cs)} cannot fail; n>=12: {sum(x['hit'] for x in lng)}/{len(lng)};",
              f"matched n>=12 {sum(x['hit'] for x in lm)}/{len(lm)} vs {sum(x['e'] for x in lm):.2f};",
              "trigger at click 9:", sum(x["k"] == 9 for x in cs))
        far = [x for x in cs if x["k"] >= 12]
        fm = [x for x in far if x["e_count"] is not None]
        print("   triggers at click >= 12:", f"{sum(x['hit'] for x in far)}/{len(far)}, R1 {sum(x['hit'] for x in fm)}/{len(fm)} vs {sum(x['e_count'] for x in fm):.2f}")
    print("remaining clicks after forecast:")
    for name, cs in (("caribbean", carib), ("pacific", allc["pacific"])):
        L = [x["left"] for x in cs]
        print("  ", name, {i: L.count(i) for i in sorted(set(L))})
    print("pacific by clan:")
    for cl in sorted({x["clan"] for x in allc["pacific"]}):
        q = [x for x in allc["pacific"] if x["clan"] == cl]
        m = [x for x in q if x["e"] is not None]
        m1 = [x for x in q if x["e_count"] is not None]
        print(f"   {cl:6s} {sum(x['hit'] for x in q)}/{len(q)}  R2 {sum(x['hit'] for x in m)}/{len(m)} vs {sum(x['e'] for x in m):.2f} dates {len({x['date'] for x in m})}"
              f"  R1 {sum(x['hit'] for x in m1)}/{len(m1)} vs {sum(x['e_count'] for x in m1):.2f}")

    print("\n== one case per local caller and recording (first) ==")
    seen, one = set(), []
    for x in sorted(carib, key=lambda x: (x["rec"], x["t"])):
        if x["e"] is None or (x["coll"], x["rec"], x["who"]) in seen:
            continue
        seen.add((x["coll"], x["rec"], x["who"]))
        one.append(x)
    print(date_report(one, "e", "caribbean, one per caller+rec"))

    print("\n== threshold ==")
    for thr in (0.07, 0.08, 0.09, 0.1, 0.11, 0.12, 0.14, 0.16, 0.2):
        s = []
        for name, group in (("carib", CARIB), ("pacific", ["pacific"])):
            cs = sum((score(D[c], thr)[1] for c in group), [])
            m = [x for x in cs if x["e"] is not None]
            m1 = [x for x in cs if x["e_count"] is not None]
            s.append(f"{name} {sum(x['hit'] for x in cs)}/{len(cs)} R2 {sum(x['hit'] for x in m)}/{len(m)} vs {sum(x['e'] for x in m):.1f} R1 O-E {sum(x['hit']-x['e_count'] for x in m1):+.1f}")
        print(f"{thr*1000:.0f} ms:", " | ".join(s))

    print("\n== R4: annotation ==")
    for c in COLLS + ["old"]:
        gmax = np.array([max(r["g"]) for r in D[c] if r["g"]])
        gl = np.array([max(r["g"][7:]) for r in D[c] if len(r["g"]) >= 8] or [np.nan])
        print(f"{c:10s} largest gap in a call: 99%={np.percentile(gmax,99):.3f} max={gmax.max():.3f}; from click 9 on: 95%={np.nanpercentile(gl,95):.3f} max={np.nanmax(gl):.3f}")
    print("cut-off alone: continue each trigger gap by the growth just before it until the gap passes C, then stop")
    for name, cs in (("caribbean", carib), ("pacific", allc["pacific"])):
        for C in (0.15, 0.2, 0.25, 0.3, 0.4):
            pred = []
            for x in cs:
                g, k = x["g"], x["k"]
                gr = max(1.02, (g[k - 2] / g[k - 4]) ** 0.5)
                cur, left = g[k - 2] * gr, 0
                while cur <= C and left < 40:
                    left += 1
                    cur *= gr
                pred.append(left)
            print(f"   {name} C={C*1000:.0f} ms: simulated within two {np.mean(np.array(pred)<=2):.3f}, observed {np.mean([x['hit'] for x in cs]):.3f}, exact match of remaining {np.mean([p==x['left'] for p,x in zip(pred,cs)]):.3f}")
    print("wait from last click to the same local caller's next call:")
    for c in ("dominica", "birth"):
        rows = {}
        for r in D[c]:
            rows.setdefault((r["rec"], r["who"]), []).append(r)
        nxt = {}
        for v in rows.values():
            v.sort(key=lambda r: r["t"])
            for a, b in zip(v, v[1:]):
                nxt[a["row"]] = b["t"] - a["t"] - sum(a["g"])
        trig = {x["row"] for x in allc[c]}
        for nm, ids in (("triggered", trig), ("eligible, no forecast", {r["row"] for r in alle[c]} - trig), ("all calls", {r["row"] for r in D[c]})):
            w = np.array([nxt[i] for i in ids if i in nxt])
            print(f"   {c} {nm}: n={len(w)} below 0 s {np.mean(w<0):.2f}, 0-0.6 s {np.mean((w>=0)&(w<.6)):.2f}, median {np.median(w):.2f} s")


if __name__ == "__main__":
    main()
