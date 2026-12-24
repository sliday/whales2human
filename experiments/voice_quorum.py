"""Do several voices before a dive predict the listener leaving? Implements voice-quorum-plan.md.

    python -I experiments/voice_quorum.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"

Needs NumPy and SciPy. Reuses the voice rules of ipi_roles.py (#71) and the stroke detector of partner_fluke.py (#76).
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ipi_roles as ir  # noqa: E402
import partner_fluke as pf  # noqa: E402

FS = 10
TAGS = ["sw061b", "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b", "sw091a", "sw091b", "sw097a",
        "sw100a", "sw100b", "sw103a", "sw106a", "sw106b", "sw114a", "sw114b", "sw115b", "sw119a", "sw119b", "sw133a"]


def voices(ipis):
    n, first = 0, None
    for x in sorted(ipis):
        if first is None or x - first > 0.10:
            n, first = n + 1, x
    return n


def tag_moments(tag, rows, sig, s06):
    date = next(r["date"] for r in rows if r["tag"] == tag)
    path = Path(s06) / f"sw{date[2:4]}_{tag[2:]}prh10.mat"
    from scipy.io import loadmat
    pitch = np.asarray(loadmat(path, squeeze_me=True, variable_names=["pitch"])["pitch"], float)
    T = pf.Tag(path)
    usable = T.usable
    bad = np.mean(T.p[usable] < -5) if usable.any() else 1
    if bad > 0.01:
        return None, f"corrupt pressure ({100 * bad:.1f}% below -5 m)"
    F = sig.get(tag)
    others = [(r["t"], r["ipi"]) for r in rows if r["tag"] == tag and not r["focal"] and r["ipi"] is not None
              and (F is None or abs(r["ipi"] - F) > 0.10)]
    own = np.array(sorted(r["t"] for r in rows if r["tag"] == tag and r["focal"]))
    ot = np.array([t for t, _ in others])
    oi = np.array([i for _, i in others])
    n = len(T.p)
    shallow = (T.p <= 10) & usable
    moments = []
    i = 0
    interval = 0
    while i < n:
        if not shallow[i]:
            i += 1
            continue
        j = i
        while j < n and shallow[j]:
            j += 1
        if j - i >= 600:
            interval += 1
            for k in range(i, j, 100):
                if k - 100 < 0 or k + 1200 >= T.end or not usable[k:k + 1201].all():
                    continue
                if T.p[k] > 10 or np.degrees(pitch[k]) <= -20 or T.p[k] - T.p[k - 100] > 3:
                    continue
                t = k / FS
                rec = oi[(ot >= t - 120) & (ot <= t)]
                old = oi[(ot >= t - 240) & (ot < t - 120)]
                el = (k - i) / FS / 60
                stratum = (0 if el < 2 else 1 if el < 5 else 2 if el < 10 else 3,
                           bool(((own >= t - 120) & (own <= t)).any()), bool(T.stroking[k - 100:k + 1].any()))
                moments.append({"tag": tag, "date": date, "interval": interval, "k": k, "v": voices(rec),
                                "vold": voices(old), "stratum": stratum,
                                "y": bool((T.p[k + 1:k + 1201] >= 30).any())})
        i = j
    return moments, interval


def score(cues, refs, seed):
    rng = np.random.default_rng(seed)
    X = sum(c["y"] - c["E"] for c in cues)
    null = np.zeros(10000)
    for c in cues:
        r = np.asarray(refs[c["key"]], float)
        null += r[rng.integers(0, len(r), 10000)] - c["E"]
    return X, float(np.mean(null >= X - 1e-12))


def build(moments, placebo):
    refs = defaultdict(list)
    for m in moments:
        if m["v"] <= 1:
            refs[(m["tag"], m["stratum"])].append(m["y"])
    cues, abst, seen = [], Counter(), set()
    for m in moments:
        q = (m["v"] <= 1 and m["vold"] >= 2) if placebo else m["v"] >= 2
        key = (m["tag"], m["interval"])
        if not q or key in seen:
            continue
        seen.add(key)
        ref = refs[(m["tag"], m["stratum"])]
        if len(ref) < 20:
            abst["references<20"] += 1
            continue
        cues.append({**m, "E": float(np.mean(ref)), "key": (m["tag"], m["stratum"])})
    return cues, refs, abst


def main(s22, s06):
    rows = ir.load(s22)
    links, _ = ir.link(rows)
    doubled = {v["line"] for _, a, b, _ in links if a["focal"] and b["focal"] for v in (a, b)}
    sig = {t: v[0] for t, v in ir.signatures([r for r in rows if r["line"] not in doubled]).items()}
    allm = []
    print("tag     date        surface intervals  candidates  with >=2 voices  note")
    for tag in TAGS:
        m, info = tag_moments(tag, rows, sig, s06)
        if m is None:
            print(f"{tag}  excluded: {info}")
            continue
        allm += m
        print(f"{tag}  {m[0]['date'] if m else '-':10s}  {info:6d}             {len(m):6d}      {sum(x['v'] >= 2 for x in m):6d}")
    for placebo, seed, name in ((False, 0, "Quorum cues"), (True, 1, "Placebo (voices 120-240 s earlier only)")):
        cues, refs, abst = build(allm, placebo)
        X, p = score(cues, refs, seed)
        print(f"\n{name}: {len(cues)} cues, observed {sum(c['y'] for c in cues)} departures vs expected "
              f"{sum(c['E'] for c in cues):.2f}, X {X:+.2f}, p {p:.4f}; abstained {dict(abst)}")
        if placebo:
            pp = p
            continue
        pq, Xq = p, X
        # Post hoc power diagnostic (added after the planned result): fewest departures giving p < 0.05
        dist = np.zeros(len(cues) + 1); dist[0] = 1.0
        for c in cues:
            dist[1:] = dist[1:] * (1 - c["E"]) + dist[:-1] * c["E"]; dist[0] *= 1 - c["E"]
        need = next((k for k in range(len(cues) + 1) if dist[k:].sum() < 0.05), None)
        E = sum(c["E"] for c in cues)
        print(f"  POST HOC: base rate per cue {E / len(cues):.3f}; p < 0.05 would need >= {need} departures "
              f"(a rate ratio of about {need / E:.1f})")
        by = defaultdict(list)
        for c in cues:
            by[c["date"]].append(c)
        pos, elig = 0, 0
        for d in sorted(by):
            x = sum(c["y"] - c["E"] for c in by[d])
            if len(by[d]) >= 3:
                elig += 1
                pos += x > 0
            print(f"  {d}: {len(by[d])} cues, {sum(c['y'] for c in by[d])} vs {sum(c['E'] for c in by[d]):.2f}")
        bt = Counter(c["tag"] for c in cues)
        top = bt.most_common(1)[0][0] if bt else None
        if top:
            sub = [c for c in cues if c["tag"] != top]
            Xs, ps = score(sub, refs, 2)
            print(f"  Without {top} ({bt[top]} cues): {len(sub)} cues, X {Xs:+.2f}, p {ps:.4f}")
        print(f"  Per tag: {dict(bt)}")
        print(f"  Dates with >=3 cues and X > 0: {pos}/{elig}")
        ncues = len(cues)
    if pq < 0.05 and elig and pos / elig >= 0.6 and pp >= 0.2:
        v = "SUPPORT for A (quorum)"
    elif pq < 0.05 and pp < 0.05:
        v = "B (shared timing)"
    elif pq >= 0.05 and ncues >= 10:
        v = "FAIL"
    else:
        v = "INCONCLUSIVE"
    print(f"\nVerdict: {v}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
