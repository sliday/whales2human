"""W04 recounted from the text of discoveries/fourth-click.md. python -I w04.py DATA"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from collections import Counter
from readers import *

COLLS = ["dominica", "may", "birth", "old", "pacific", "galapagos"]
CARIB = COLLS[:4]


def gate(r, lo=0.22, hi=0.16):
    g = r["g"]
    return len(g) >= 3 and min(g[:2]) >= lo and 0.015 <= g[2] < hi


def prep(rows, cut=1 / 3, reach=7):
    out = []
    for r in rows:
        if gate(r):
            ratio = r["g"][2] / ((r["g"][0] + r["g"][1]) / 2)
            out.append(dict(r, ratio=ratio, sharp=ratio < cut, n=len(r["g"]) + 1, hit=int(len(r["g"]) + 1 >= reach)))
    return out


def match(gated, same=lambda a, b: True, tol=1.15):
    pool = {}
    for r in gated:
        if not r["sharp"]:
            pool.setdefault((r["coll"], r["date"]), []).append(r)
    cs = []
    for r in gated:
        if not r["sharp"]:
            continue
        c = dict(r)
        mates = [q for q in pool.get((r["coll"], r["date"]), []) if same(r, q)]
        near = []
        for q in mates:
            a = [abs(math.log(q["g"][j] / r["g"][j])) for j in (0, 1)]
            if max(a) <= math.log(tol) + 1e-12:
                near.append((a[0] ** 2 + a[1] ** 2, q["row"], q))
        near.sort(key=lambda x: x[:2])
        c["peers"] = [x[2] for x in near[:3]]
        c["e"] = sum(q["hit"] for q in c["peers"]) / len(c["peers"]) if near else None
        c["e_day"] = sum(q["hit"] for q in mates) / len(mates) if mates else None
        cs.append(c)
    return cs


def line(name, g, cs):
    s = [r for r in g if r["sharp"]]
    m = [r for r in g if not r["sharp"]]
    k = [c for c in cs if c["e"] is not None]
    print(f"{name:12s} sharp {sum(r['hit'] for r in s)}/{len(s)} mild {sum(r['hit'] for r in m)}/{len(m)} "
          f"matched {sum(c['hit'] for c in k)}/{len(k)} vs {sum(c['e'] for c in k):.2f} dates {len({c['date'] for c in k})}")


def main():
    root = sys.argv[1]
    D = load(root, may_drop=("sw143a_Coda_8",))
    twins = {q["row"] for p in D["dominica_pairs"] for q in p}
    print("two-tag copies on development dates:", len(D["dominica_pairs"]), "pairs, of which gated:",
          sum(gate(a) for a, b in D["dominica_pairs"]))
    print("\n== counts as published ==")
    G, C = {}, {}
    for c in COLLS:
        G[c] = prep(D[c])
        C[c] = match(G[c])
        line(c, G[c], C[c])
    v = prep([r for r in D["dominica"] if r["row"] not in twins])
    line("dom, no twins", v, match(v))
    raw = [q for q in D["dominica"]] + [p[1] for p in D["dominica_pairs"]]
    v = prep(raw)
    line("dom, no dedup", v, match(v))
    print("May above keeps every sheet. Below, calls with a blank Focal field are left out, as the published counts turn out to do.")
    line("may, focal", (g := prep([r for r in D["may"] if r["who"].strip()])), match(g))
    G["may"], C["may"] = g, match(g)
    for r in D["dominica"]:
        if r["row"] == 110:
            print("row 110 as annotated:", len(r["g"]) + 1, "clicks", [round(1000 * x) for x in r["g"]], "(published count uses a nine-click rebuild from audio)")
    carib = sum((C[c] for c in CARIB), [])
    line("caribbean", sum((G[c] for c in CARIB), []), carib)

    print("\n== dates ==")
    for exp, nm in (("e_day", "R1"), ("e", "R2")):
        for name, cs in [("caribbean", carib), ("carib without birth", [c for c in carib if c["coll"] != "birth"])] + [(c, C[c]) for c in COLLS]:
            print(date_report(cs, exp, f"{nm} {name}"))
    print("R2 by date:", {k[0][:3] + k[1]: (v[0], v[1], round(v[2], 2)) for k, v in by_date(carib).items()})

    print("\n== same local caller as peer ==")
    same = lambda a, b: a["rec"] == b["rec"] and a["who"] == b["who"]
    cs = sum((match(G[c], same) for c in ("dominica", "may")), [])
    print(date_report(cs, "e", "same caller, gaps matched")); print(date_report(cs, "e_day", "same caller, any mild"))
    print("birth labels are call numbers, not callers:", len({(r["rec"], r["who"]) for r in D["birth"]}), "labels in", len(D["birth"]), "rows")
    cu = match(G["old"], lambda a, b: a["unit"] == b["unit"])
    print(date_report(cu, "e", "older table, same unit")); 
    cu = match(G["old"], lambda a, b: a["who"] == b["who"] and a["who"] != "0")
    print(date_report(cu, "e", "older table, same named whale"))
    pc = match(G["pacific"], lambda a, b: a["clan"] == b["clan"])
    print(date_report(pc, "e", "pacific same clan"))

    print("\n== whose calls are they? first sharp case per local caller and recording ==")
    seen, one = set(), []
    for c in sorted((c for c in carib if c["coll"] in ("dominica", "may", "old")), key=lambda c: (c["coll"], c["rec"], c["t"], c["row"])):
        key = (c["coll"], c["rec"], c["who"] if c["coll"] != "old" else (c["unit"], c["who"]))
        if c["e"] is None or key in seen:
            continue
        seen.add(key); one.append(c)
    print(date_report(one, "e", "one per caller+rec"))
    cc = Counter((c["rec"], c["who"]) for c in C["dominica"])
    hh = Counter((c["rec"], c["who"]) for c in C["dominica"] if c["hit"])
    print("dominica: sharp calls from", len(cc), "caller-recordings, hits from", len(hh), "; largest:", hh.most_common(6))

    print("\n== rhythm of sharp calls ==")
    for name in COLLS:
        for h in (1, 0):
            q = [c for c in C[name] if c["hit"] == h]
            if q:
                print(name, "hit " if h else "miss", "clicks:", dict(sorted(Counter(c["n"] for c in q).items())),
                      "median gaps ms:", [int(1000 * np.median([c["g"][j] for c in q if len(c["g"]) > j])) for j in range(6) if any(len(c["g"]) > j for c in q)])
    byg = {}
    for r in D["old_all"]:
        byg.setdefault((r["date"], len(r["g"])), []).append(r)
    ty, uu, idn = Counter(), Counter(), Counter()
    for c in C["dominica"]:
        q = next((q for q in byg.get((c["date"], len(c["g"])), []) if all(abs(a - b) < 6e-4 for a, b in zip(q["g"], c["g"]))), None)
        ty[(c["hit"], q["type"] if q else "no join")] += 1
        if q:
            uu[(c["hit"], q["unit"])] += 1; idn[(c["hit"], q["who"])] += 1
    print("dominica types by hit:", dict(ty)); print("  units:", dict(uu)); print("  whales (0 = unknown):", dict(idn))
    print("older types by hit:", dict(Counter((c["hit"], c["type"], c["unit"]) for c in C["old"])))
    mild = Counter(r["n"] for c in CARIB for r in G[c] if not r["sharp"]); print("mild caribbean clicks:", dict(sorted(mild.items())))

    print("\n== what carries the clue: within-date rank score for reaching seven, all gated Caribbean calls ==")
    for nm, f in (("ratio", lambda r: -r["ratio"]), ("gap 3 alone", lambda r: -r["g"][2]), ("gaps 1+2 alone", lambda r: r["g"][0] + r["g"][1]), ("gap 1 / gap 2", lambda r: r["g"][0] / r["g"][1])):
        num_, den = 0.0, 0
        for c in CARIB:
            for day in {r["date"] for r in G[c]}:
                a = [f(r) for r in G[c] if r["date"] == day and r["hit"]]; b = [f(r) for r in G[c] if r["date"] == day and not r["hit"]]
                num_ += sum((x > y) + 0.5 * (x == y) for x in a for y in b); den += len(a) * len(b)
        print(f"   {nm}: {num_/den:.3f} of {den} pairs")

    print("\n== overlap with another marked call ==")
    for c in ("dominica", "may", "birth"):
        rows = {}
        for r in D[c]:
            rows.setdefault(r["rec"], []).append((r["t"], r["t"] + sum(r["g"]), r["row"]))
        for nm, q in (("sharp hits", [x for x in C[c] if x["hit"]]), ("sharp misses", [x for x in C[c] if not x["hit"]]), ("mild", [x for x in G[c] if not x["sharp"]])):
            if q:
                ov = [any(a < x["t"] + sum(x["g"]) and b > x["t"] and i != x["row"] for a, b, i in rows[x["rec"]]) for x in q]
                print(f"   {c} {nm}: {sum(ov)}/{len(ov)}")

    print("\n== grid of rules, shuffled within date ==")
    rows = [dict(r, n=len(r["g"]) + 1, key=(r["coll"], r["date"])) for c in CARIB for r in D[c] if len(r["g"]) >= 3]
    g1 = np.array([r["g"][:3] for r in rows]); n = np.array([r["n"] for r in rows])
    keys = {k: i for i, k in enumerate(sorted({r["key"] for r in rows}))}
    d = np.array([keys[r["key"]] for r in rows])
    rng = np.random.default_rng(SEED)
    for scope in ("caribbean", "without birth"):
        use = np.ones(len(rows), bool) if scope == "caribbean" else np.array([r["coll"] != "birth" for r in rows])
        rules = []
        for lo in (0.18, 0.2, 0.22, 0.25, 0.3):
            for hi in (0.13, 0.16, 0.2):
                ga = use & (g1[:, :2].min(1) >= lo) & (g1[:, 2] >= 0.015) & (g1[:, 2] < hi)
                ratio = g1[:, 2] / g1[:, :2].mean(1)
                for cut in (0.25, 0.3, 1 / 3, 0.4, 0.5):
                    i = np.flatnonzero(ga); s = ratio[i] < cut
                    nd = np.bincount(d[i], minlength=len(keys)); sd = np.bincount(d[i], weights=s, minlength=len(keys))
                    for reach in (6, 7, 8, 9):
                        rules.append((lo, hi, cut, reach, i, s, nd, sd))

        def z(vals, rule):
            lo, hi, cut, reach, i, s, nd, sd = rule
            h = vals[i] >= reach
            hd = np.bincount(d[i], weights=h, minlength=len(keys))
            ok = nd > 1
            e = sd[ok] * hd[ok] / nd[ok]
            v = sd[ok] * (nd[ok] - sd[ok]) * hd[ok] * (nd[ok] - hd[ok]) / (nd[ok] ** 2 * (nd[ok] - 1))
            return (np.sum(h & s & ok[d[i]]) - e.sum()) / math.sqrt(v.sum()) if v.sum() > 0 else 0.0
        obs = [z(n, r) for r in rules]
        pub = next(j for j, r in enumerate(rules) if r[:4] == (0.22, 0.16, 1 / 3, 7))
        # openings travel together, tails (n) are shuffled among all gated-at-widest calls of the date
        wide = np.flatnonzero(use & (g1[:, :2].min(1) >= 0.18) & (g1[:, 2] >= 0.015) & (g1[:, 2] < 0.2))
        groups = [wide[d[wide] == k] for k in np.unique(d[wide])]
        mx = []
        for _ in range(2000):
            m = n.copy()
            for q in groups:
                m[q] = n[rng.permutation(q)]
            mx.append(max(z(m, r) for r in rules))
        mx = np.array(mx)
        b = int(np.argmax(obs))
        print(f"{scope}: {len(rules)} rules, published z={obs[pub]:.2f} (rank {sorted(obs, reverse=True).index(obs[pub])+1}), best z={obs[b]:.2f} at {tuple(round(x,3) for x in rules[b][:4])}, "
              f"largest shuffled 95%={np.percentile(mx,95):.2f} max={mx.max():.2f}, p(max>=published)={(1+np.sum(mx>=obs[pub]))/2001:.4f}")


if __name__ == "__main__":
    main()
