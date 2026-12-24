"""Does it matter to a dolphin who is calling? King et al. (2021) playbacks, rescored.

python3 -I score.py synthetic FILE.xlsx   design columns only, invented reactions
python3 -I score.py score FILE.xlsx       the one planned score
Standard library only. Every rule is described in plan.md.
"""
import hashlib, itertools, math, random, re, sys, zipfile
import xml.etree.ElementTree as ET

SHA = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
UNIT = {"CEB": "KS-1", "PAS": "KS-1", "PON": "KS-1", "DEE": "KS-2", "MOG": "KS-2", "DNG": "KS-2",
        "FRE": "PD", "RID": "PD", "BIG": "PD", "NAT": "PD", "WAB": "PD",
        "SMO": "SMO", "COO": "COO", "URC": "URC"}
TEAM = {m: ("KS" if u.startswith("KS") else "PD" if u == "PD" else "RR") for m, u in UNIT.items()}
OUT = {"seconds": "L", "metres": "M", "turned": "O", "latency": "K", "seen": "I", "voice": "J"}
PUB = {"type": 60.3, "sri": -20.4, "consort": -0.8, "order": 16.9}  # published Table 1, seconds


def read(path, outcomes):
    blob = open(path, "rb").read()
    if hashlib.sha256(blob).hexdigest() != SHA:
        sys.exit("wrong file version")
    z = zipfile.ZipFile(path)
    text = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    trials = []
    for row in list(ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"))[1:]:
        c = {}
        for cell in row.iter(NS + "c"):
            v = cell.find(NS + "v")
            if v is not None:
                c[re.match("[A-Z]+", cell.get("r")).group()] = text[int(v.text)] if cell.get("t") == "s" else v.text
        males = c["D"].split()
        units = {UNIT[m] for m in males}
        t = {"id": c["A"], "caller": c["B"].strip(), "subject": c["C"].strip(), "males": males,
             "unit": units.pop() if len(units) == 1 else None, "team": TEAM[males[0]],
             "order": int(c["G"]), "ally": 1 if c["P"].strip() == "second" else 0,
             "female": "female" in c["E"], "sri": float(c["Q"]), "consort": float(c["R"])}
        assert c["F"].strip() == t["team"] and (TEAM[t["caller"]] == t["team"]) == bool(t["ally"])
        if outcomes:
            for k, col in OUT.items():
                t[k] = None if c.get(col, "NA").strip() == "NA" else float(c[col])
        trials.append(t)
    return trials


def mean(x):
    return sum(x) / len(x)


def paired(trials, by, y):
    """One difference (team mate minus other ally) per caller or per listener unit."""
    d = {}
    for name in sorted({t[by] for t in trials if t[by]}):
        a = [t[y] for t in trials if t[by] == name and t["ally"] and t[y] is not None]
        b = [t[y] for t in trials if t[by] == name and not t["ally"] and t[y] is not None]
        if a and b:
            d[name] = mean(a) - mean(b)
    return d


def flip(d):
    """Exact one-sided sign-flip p for a positive mean."""
    v = list(d.values())
    if not v:
        return 1.0
    obs = sum(v)
    hits = sum(sum(s * x for s, x in zip(signs, v)) >= obs - 1e-9 for signs in itertools.product((1, -1), repeat=len(v)))
    return hits / 2 ** len(v)


T90 = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833}
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}


def span(d, table=T95):
    v = list(d.values()); m = mean(v)
    if len(v) < 2:
        return m, float("nan"), float("nan")
    s = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
    return m, m - table[len(v) - 1] * s, m + table[len(v) - 1] * s


def gates(trials, y="seconds"):
    g1 = paired(trials, "caller", y)
    g2 = paired(trials, "unit", y)
    g3 = paired([t for t in trials if t["order"] == 1], "caller", y)
    return g1, g2, g3


def implied(trials):
    """Plain difference between the two kinds of trial that the published model implies."""
    def avg(k, a):
        return mean([t[k] for t in trials if t["ally"] == a])
    return PUB["type"] + sum(PUB[k] * (avg(k, 1) - avg(k, 0)) for k in ("sri", "consort", "order"))


def verdict(trials, half, y="seconds"):
    g = gates(trials, y)
    if all(mean(list(d.values())) > 0 and flip(d) <= 0.05 for d in g):
        return "YES"
    if all(span(d, T90)[2] < half for d in g[:2]):
        return "NO"
    return "UNDECIDED"


# ---- the published kind of model: random starting level per subject and per caller ----
def solve(A, B):
    n = len(A); M = [A[i][:] + B[i][:] for i in range(n)]; logdet = 0.0
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        logdet += math.log(abs(M[i][i]))
        for r in range(i + 1, n):
            f = M[r][i] / M[i][i]
            if f:
                M[r] = [x - f * z for x, z in zip(M[r], M[i])]
    for i in reversed(range(n)):
        M[i] = [x / M[i][i] for x in M[i]]
        for r in range(i):
            f = M[r][i]
            if f:
                M[r] = [x - f * z for x, z in zip(M[r], M[i])]
    return [row[n:] for row in M], logdet


def mixed(trials, y="seconds"):
    """REML fit; returns estimate, standard error and t for each fixed effect."""
    use = [t for t in trials if t[y] is not None]
    X = [[1.0, t["ally"], t["sri"], t["consort"], t["order"]] for t in use]
    Y = [t[y] for t in use]; n, k = len(use), 5

    def fit(a, b):
        V = [[(i == j) + a * (p["subject"] == q["subject"]) + b * (p["caller"] == q["caller"])
              for j, q in enumerate(use)] for i, p in enumerate(use)]
        W, ld = solve(V, [X[i] + [Y[i]] for i in range(n)])
        XtX = [[sum(X[r][i] * W[r][j] for r in range(n)) for j in range(k)] for i in range(k)]
        Xty = [[sum(X[r][i] * W[r][k] for r in range(n))] for i in range(k)]
        beta, ld2 = solve(XtX, Xty); beta = [q[0] for q in beta]
        rss = sum(Y[r] * W[r][k] for r in range(n)) - sum(beta[i] * Xty[i][0] for i in range(k))
        s2 = max(rss, 1e-9) / (n - k)
        return ld + ld2 + (n - k) * math.log(s2), beta, s2, XtX

    best = (float("inf"), 0.0, 0.0); step = 0.5; a = b = 0.0; best = (fit(0, 0)[0], 0.0, 0.0)
    while step > 0.02:
        moved = False
        for da, db in ((step, 0), (-step, 0), (0, step), (0, -step)):
            p, q = max(0, best[1] + da), max(0, best[2] + db)
            f = fit(p * p, q * q)[0]
            if f < best[0] - 1e-9:
                best = (f, p, q); moved = True
        if not moved:
            step /= 2
    _, beta, s2, XtX = fit(best[1] ** 2, best[2] ** 2)
    inv, _ = solve(XtX, [[float(i == j) for j in range(k)] for i in range(k)])
    names = ("start", "type", "sri", "consort", "order")
    return {m: (beta[i], math.sqrt(s2 * inv[i][i]), beta[i] / math.sqrt(s2 * inv[i][i])) for i, m in enumerate(names)}


# ---- invented reactions on the real design ----
def invent(design, rng, gain=0.0, noise=22.0, listener=8.0, caller=8.0, liking=0.0, second=0.0, female=1.0, bond=0.0, base=18.0):
    L = {u: rng.gauss(0, listener) for u in sorted(set(UNIT.values()))}
    C = {m: rng.gauss(0, caller) for m in UNIT}
    S = {u: rng.gauss(0, liking) for u in L}
    out = []
    for t in design:
        u = t["unit"] or t["males"][0]
        v = base + L[u] + C[t["caller"]] + t["ally"] * (gain + S[u]) + (second if t["order"] == 2 else 0)
        v += (bond if t["sri"] >= 0.14 else 0) + rng.gauss(0, noise)
        v *= female if t["female"] else 1
        out.append({**t, "seconds": None if t["id"] in ("PB23", "PB24", "PB25") else max(0.0, v)})
    return out


def synthetic(design):
    raw = implied(design); half = raw / 2
    print(f"Plain difference implied by the published model: {raw:.1f} s; half of it: {half:.1f} s")
    print(f"{'world':58s} {'YES':>5s} {'NO':>5s} {'G1':>5s} {'G2':>5s} {'G3':>5s}  published kind of model")
    worlds = [
        ("nothing: habits of listeners and whistles only", {}, 2000),
        ("nothing, no habits", {"listener": 0, "caller": 0}, 2000),
        ("some whistles exciting to everybody (spread 25 s)", {"caller": 25}, 2000),
        ("each listener unit likes or dislikes team mates by chance", {"liking": 25}, 2000),
        ("second playback of a day halved for everybody (-20 s)", {"base": 40, "second": -20}, 2000),
        ("second playback of a day nearly ignored (-35 s)", {"base": 40, "second": -35}, 2000),
        ("males with a female react half as much", {"base": 40, "female": 0.5}, 2000),
        ("effect of the published size", {"gain": raw}, 2000),
        ("the same, and units differ in it (spread 10 s)", {"gain": raw, "liking": 10}, 2000),
        ("the same, second playback halved", {"gain": raw, "base": 30, "second": -15}, 2000),
        ("half the published size", {"gain": half}, 2000),
        ("only time spent together matters (step at 0.14)", {"bond": raw}, 2000)]
    for name, kw, n in worlds:
        rng = random.Random("who-calls " + name); yes = no = m = mm = 0; g = [0, 0, 0]
        for i in range(n):
            t = invent(design, rng, **kw); v = verdict(t, half)
            yes += v == "YES"; no += v == "NO"
            for j, d in enumerate(gates(t)):
                g[j] += flip(d) <= 0.05
            if i < 150:
                mm += 1; m += mixed(t)["type"][2] > 2.04
        print(f"{name:58s} {yes/n:5.0%} {no/n:5.0%} {g[0]/n:5.0%} {g[1]/n:5.0%} {g[2]/n:5.0%}  {m/mm:4.0%} of {mm}")


def show(label, d, unit=""):
    m, lo, hi = span(d)
    print(f"  {label}: {m:+.2f}{unit} (95% range {lo:+.2f} to {hi:+.2f}), {sum(v > 0 for v in d.values())} of {len(d)} positive, p = {flip(d):.4f}")
    print("     " + ", ".join(f"{k} {v:+.2f}" for k, v in d.items()))


def score(T):
    raw = implied(T); half = raw / 2
    print("1. PUBLISHED NUMBERS")
    for a, n in ((1, "team mate"), (0, "other ally")):
        s = [t for t in T if t["ally"] == a]
        lat = [t["latency"] for t in s if t["latency"] is not None]
        print(f"  {n}: any reaction {sum(bool(t['seen'] or t['voice']) for t in s)}/{len(s)}, turned to source {sum(t['turned'] for t in s):.0f}/{len(s)}, voice {sum(t['voice'] for t in s):.0f}, "
              + ", ".join(f"{y} mean {mean([t[y] for t in s if t[y] is not None]):.1f}" for y in ("seconds", "metres")) + f", delay mean {mean(lat):.2f} s (n {len(lat)})")
    for y in ("seconds", "metres"):
        print(f"  model, {y}: " + "; ".join(f"{k} {e:+.1f} (SE {s:.1f}, t {q:.1f})" for k, (e, s, q) in mixed(T, y).items()))
    print("2. PLANNED TEST, seconds of reaction")
    g = gates(T)
    show("G1 same whistle, team mates minus other allies", g[0], " s")
    show("G2 same listeners, team mate minus other ally", g[1], " s")
    show("G3 as G1, first playback of the day only", g[2], " s")
    print(f"  half of the published plain difference: {half:.1f} s\n  VERDICT: {verdict(T, half)}")
    print("3. THE SAME FOR THE OTHER MEASURES (no verdict)")
    for t in T:
        t["any"] = float(bool(t["seen"] or t["voice"]))
    for y in ("metres", "turned", "any"):
        for lab, d in zip(("G1", "G2", "G3"), gates(T, y)):
            show(f"{y} {lab}", d)
    print("4. PLANNED CHECKS, seconds")
    known = {a: [t["seconds"] for t in T if t["ally"] == a and t["seconds"] is not None] for a in (0, 1)}
    filled = [{**t, "seconds": t["seconds"] if t["seconds"] is not None else (min(known[1]) if t["ally"] else max(known[0]))} for t in T]
    checks = [("missing values filled against the claim", filled), ("no female present", [t for t in T if not t["female"]]),
              ("one male only", [t for t in T if len(t["males"]) == 1])]
    checks += [(f"without listeners {u}", [t for t in T if t["unit"] != u]) for u in sorted(set(UNIT.values()))]
    checks += [(f"without caller {c}", [t for t in T if t["caller"] != c]) for c in sorted({t["caller"] for t in T})]
    for lab, sub in checks:
        print(f"  {lab}: " + "; ".join(f"{n} {span(d)[0]:+.1f} (n {len(d)}, p {flip(d):.3f})" for n, d in zip(("G1", "G2", "G3"), gates(sub))) + f" -> {verdict(sub, half)}")
    print("  mean seconds by listeners' team (rows) and caller's team (columns)")
    for r in ("KS", "PD", "RR"):
        cells = []
        for c in ("KS", "PD", "RR"):
            v = [t["seconds"] for t in T if t["team"] == r and TEAM[t["caller"]] == c and t["seconds"] is not None]
            cells.append(f"{c} {mean(v):.1f} (n {len(v)})" if v else f"{c} -")
        print(f"    {r}: " + ", ".join(cells))
    print("  two playbacks on one day (row before is the first), second minus other, by which came first")
    for first in (1, 0):
        v = []
        for p, q in zip(T, T[1:]):
            if q["order"] == 2 and p["ally"] != q["ally"] and p["ally"] == first and None not in (p["seconds"], q["seconds"]):
                v.append((p["seconds"] - q["seconds"]) * (1 if first else -1))
        print(f"    {'team mate' if first else 'other ally'} first: n {len(v)}, mean {mean(v):+.1f} s")
    zone = [t for t in T if 0.12 <= t["sri"] <= 0.20]
    a = [t["seconds"] for t in zone if t["ally"] and t["seconds"] is not None]; b = [t["seconds"] for t in zone if not t["ally"] and t["seconds"] is not None]
    print(f"  bond 0.12 to 0.20: team mates n {len(a)} mean {mean(a):.1f}, other allies n {len(b)} mean {mean(b):.1f}")
    print("5. EVERY TRIAL")
    for t in T:
        print("  " + " ".join(str(t[k]) for k in ("id", "caller", "unit", "ally", "order", "female", "seconds", "metres", "turned", "any", "latency")))


def design_table(T):
    print("listener units:", {u: (sum(t["ally"] for t in T if t["unit"] == u), sum(1 - t["ally"] for t in T if t["unit"] == u)) for u in sorted(set(UNIT.values()))}, "mixed:", [t["id"] for t in T if not t["unit"]])
    print("callers:", {c: (sum(t["ally"] for t in T if t["caller"] == c), sum(1 - t["ally"] for t in T if t["caller"] == c)) for c in sorted({t["caller"] for t in T})})
    for o in (1, 2):
        print("playback", o, "of the day:", sum(t["ally"] for t in T if t["order"] == o), "team mate,", sum(1 - t["ally"] for t in T if t["order"] == o), "other ally")
    print("with a female:", sum(t["ally"] for t in T if t["female"]), "team mate,", sum(1 - t["ally"] for t in T if t["female"]), "other ally")
    print("trial pairs in which the other ally was at least as close a companion:", sum(q["sri"] >= p["sri"] for p in T if p["ally"] for q in T if not q["ally"]), "of 400; other-ally trials involved:", [q["id"] for q in T if not q["ally"] and any(q["sri"] >= p["sri"] for p in T if p["ally"])])


if __name__ == "__main__":
    mode, path = sys.argv[1:3]
    T = read(path, mode == "score")
    design_table(T)
    synthetic(T) if mode == "synthetic" else score(T)
