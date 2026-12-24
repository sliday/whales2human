"""Are starts within 0.15 s over-represented in recordings of other years? (elsewhere-plan.md)

python3 -I experiments/answer-or-together/elsewhere.py DIR --develop     2014-2016 and planted worlds
python  -I experiments/answer-or-together/elsewhere.py DIR --score       needs xlrd==2.0.2
Uses no labels of who called. DIR as in experiments/README.md.
"""
import argparse, bisect, collections, csv, hashlib, importlib.util, math, multiprocessing as mp
import os, random, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(HERE, "score.py"))
S = sys.modules["score"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
NEAR, FAR = 0.15, 0.5


def echo(a, b, tol):
    """One coda listed twice: at one common lag, all clicks of the shorter but at most one
    (and at least three) fall within tol of clicks of the other."""
    if len(a) > len(b):
        a, b = b, a
    need = max(3, len(a) - 1)
    for x in a[:2]:
        for y in b:
            lag, hit = y - x, 0
            for z in a:
                i = bisect.bisect_left(b, z + lag - tol)
                hit += i < len(b) and b[i] <= z + lag + tol
            if hit >= need:
                return True
    return False


def clean(codas, tol):
    """Drop the later of two codas starting within 2 s if they share a click (1 ms) or echo."""
    out, dropped = [], 0
    for c in sorted(codas):
        bad = False
        for d in reversed(out):
            if c[0] - d[0] > 2:
                break
            if any(abs(x - y) <= .001 for x in c for y in d) or echo(c, d, tol):
                bad = True
                break
        if bad:
            dropped += 1
        else:
            out.append(c)
    return out, dropped


def pairs(starts):
    """Pairs of starts closer than NEAR, and from NEAR to FAR."""
    s, n, f = sorted(starts), 0, 0
    for i, t in enumerate(s):
        j = i + 1
        while j < len(s) and s[j] - t < FAR:
            n += s[j] - t < NEAR
            f += s[j] - t >= NEAR
            j += 1
    return n, f


def ratio(n, f):
    """Rate of near pairs over rate of far pairs. 1 if starts ignore each other."""
    return (n / NEAR) / (f / (FAR - NEAR)) if f else math.inf


def summary(units, seed=1, draws=5000):
    """units: {encounter: (near, far)}. Ratio with a 95% range from redrawing encounters."""
    n, f = (sum(u[i] for u in units.values()) for i in (0, 1))
    rng, keys, boot = random.Random(seed), sorted(units), []
    for _ in range(draws):
        pick = [units[rng.choice(keys)] for _ in keys]
        boot.append(ratio(sum(p[0] for p in pick), sum(p[1] for p in pick)))
    boot.sort()
    return n, f, ratio(n, f), S.pct(boot, .025), S.pct(boot, .975)


def one(args):
    seed, kind, par = args
    jobs, pools = S.CTX["all"]
    rng = random.Random(seed)
    L = 0.0 if kind == "together" else S.L0
    n = f = 0
    for j in jobs:
        a, b = pairs([s for _, s, _ in S.plant(rng, j, pools, kind, L, *par)])
        n, f = n + a, f + b
    return ratio(n, f)


def develop(root, procs):
    raw, date = S.load(root)
    for tol in (.003, .001, .010):
        units, drop = {}, 0
        for t, cs in raw.items():
            kept, d = clean([c.clicks for c in cs], tol)
            units[date[t]] = pairs([c[0] for c in kept])
            drop += d
        print("2014-2016, echo tolerance %.0f ms, %d dropped: near %d, far %d, ratio %.2f (%.2f to "
              "%.2f)" % ((tol * 1000, drop) + summary(units)))
    data = {t: S.clusters(S.screen(cs)[0]) for t, cs in raw.items()}
    S.CTX["all"] = S.prepare(data)
    # strengths tuned in output-before-review.txt, frozen; none = no link at all
    worlds = {"none": ("answer", (1.0, 0.0, 0.0)), "answers only": ("answer", (1.244, .055, .067)),
              "together": ("together", (1.290, .081, .087))}
    with mp.get_context("fork").Pool(procs) as pool:
        for name, (kind, par) in worlds.items():
            xs = sorted(pool.map(one, [(f"{name}{k}", kind, par) for k in range(500)], 8))
            print(f"planted, {name}: ratio {st.median(xs):.2f} ({S.pct(xs, .025):.2f} to "
                  f"{S.pct(xs, .975):.2f})")


def same_selection(root):
    """After review: the observed ratio of 2014 to 2016 inside the clusters that the planted worlds imitate"""
    raw, date = S.load(root)
    units = collections.defaultdict(lambda: (0, 0))
    for t, cs in raw.items():
        for c, _, _ in S.clusters(S.screen(cs)[0]):
            units[date[t]] = tuple(x + y for x, y in zip(units[date[t]], pairs(sorted(x.start for x in c))))
    print("2014-2016, only the screened clusters of plan.md: near %d, far %d, ratio %.2f (%.2f to %.2f)" % summary(units))


def manifest():
    out = {}
    for name in ("inputs.sha256", "paired-opening.sha256"):
        for line in open(os.path.join(HERE, "..", name)):
            if line.strip():
                h, p = line.split()
                out[p] = h
    return out


def checked(root, rel, hashes):
    path = os.path.join(root, rel)
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != hashes[rel]:
        sys.exit("unexpected input: " + rel)
    return path


def collections_(root):
    """{collection: {encounter: [recording, ...]}}, a recording being a list of click-time lists."""
    import xlrd
    hashes = manifest()
    out = {"May 2018 tags": {}, "remote 2022-23": {}, "birth 2023": {}}
    for rel in sorted(hashes):
        stem = os.path.basename(rel).rsplit(".", 1)[0]
        if rel.startswith("S04/") and rel.endswith(".xls"):
            sh = xlrd.open_workbook(checked(root, rel, hashes)).sheet_by_index(0)
            rows = [sorted(float(x) for x in sh.row_values(j)[4:] if x != "") for j in range(1, sh.nrows)]
            out["May 2018 tags"].setdefault(stem, []).append(rows)
        elif rel.startswith("Remote/") and rel.endswith(".xls"):
            sh = xlrd.open_workbook(checked(root, rel, hashes)).sheet_by_index(0)
            rows = [sorted(float(x) for x in sh.row_values(j) if x != "") for j in range(sh.nrows)]
            out["remote 2022-23"].setdefault(stem.rstrip("abc"), []).append(rows)
    rec = collections.defaultdict(list)
    for r in csv.reader(open(checked(root, "S05/Haifa_annotations.csv", hashes), encoding="utf-8-sig")):
        if r[0] == "Recording":
            continue
        t = [float(r[3])]
        for g in r[4:]:
            if not g or float(g) <= 0:
                break
            t.append(t[-1] + float(g))
        rec[r[0]].append(t)
    out["birth 2023"] = {k: [v] for k, v in rec.items()}
    return out


def score(root):
    for name, enc in collections_(root).items():
        for tol in (.003, .001, .010):
            units, drop, total = {}, 0, 0
            for e, recs in enc.items():
                n = f = 0
                for rows in recs:
                    kept, d = clean([r for r in rows if len(r) >= 2], tol)
                    a, b = pairs([c[0] for c in kept])
                    n, f, drop, total = n + a, f + b, drop + d, total + len(kept)
                units[e] = (n, f)
            print("%s, echo tolerance %.0f ms: %d codas kept, %d dropped, %d groups: near %d, far %d, "
                  "ratio %.2f (%.2f to %.2f)" % ((name, tol * 1000, total, drop, len(units)) + summary(units)))
            if tol == .003:
                print("   " + ", ".join(f"{e} {a}/{b}" for e, (a, b) in units.items() if a + b))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--develop", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--same-selection", action="store_true", help="after review")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    if a.develop:
        develop(a.root, a.procs)
    if a.score:
        score(a.root)
    if a.same_selection:
        same_selection(a.root)
