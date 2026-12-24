"""Which gap differs between the slow western and the fast eastern 3+1 call. Plan: plan.md
Run: python score.py codas.csv"""
import csv, hashlib, math, random, statistics as st, sys
from collections import defaultdict

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
SEED, DRAWS = 20261224, 10000


def load(path, clean=False):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("Another file than the plan names: SHA-256 differs")
    reps = defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["nclicks"] != "4" or (clean and r["codacontam"] != "clean"):
            continue
        g = [float(r["ICI%d" % i]) for i in (1, 2, 3)]
        if min(g) > 0 and g[2] > max(g[:2]):
            unit = r["socunit"].strip()
            if r["loc"] == "BAL":
                unit = "W" + r["year"]
            elif unit in ("", "NA"):
                unit = "E-rep" + r["grpvar"]
            reps[r["grpvar"], r["loc"], r["dialectname"], unit].append(g)
    return {k: v for k, v in reps.items() if len(v) >= 5}


PARTS = {"opening": lambda g: math.log(g[0] + g[1]), "pause": lambda g: math.log(g[2]),
         "gap 1": lambda g: math.log(g[0]), "gap 2": lambda g: math.log(g[1]),
         "share": lambda g: g[2] / sum(g)}


def groups(reps, keep):
    out = defaultdict(list)
    for k, v in reps.items():
        if keep(k):
            out[k[3]].append([st.median(f(g) for g in v) for f in PARTS.values()])
    return {u: [st.mean(c) for c in zip(*rows)] for u, rows in out.items()}


def side(rows):
    return [st.mean(c) for c in zip(*rows)]


def compare(name, W, E, draws=DRAWS):
    w, e = list(W.values()), list(E.values())
    d = [a - b for a, b in zip(side(w), side(e))]
    rng, R, O = random.Random(SEED), [], []
    for _ in range(draws):
        a, b = side(rng.choices(w, k=len(w))), side(rng.choices(e, k=len(e)))
        O.append(a[0] - b[0]); R.append((a[1] - b[1]) / (a[0] - b[0]))
    q = lambda x: (sorted(x)[int(.025 * draws)], sorted(x)[int(.975 * draws) - 1])
    print(f"{name}: groups west {len(w)}, east {len(e)}")
    print("  west - east, ln: opening %+.3f (%+.3f to %+.3f), pause %+.3f, gap 1 %+.3f, gap 2 %+.3f" % (d[0], *q(O), d[1], d[2], d[3]))
    print("  R = %.3f (%.3f to %.3f)   share of the pause west %.3f, east %.3f" % (d[1] / d[0], *q(R), side(w)[4], side(e)[4]))
    print("  shorter in the east: opening %.1f times, pause %.1f times" % (math.exp(d[0]), math.exp(d[1])))
    s, t = side(w), side(e)
    print("  typical call, ms: west %.0f %.0f %.0f, east %.0f %.0f %.0f" % tuple(1000 * math.exp(x) for x in (s[2], s[3], s[1], t[2], t[3], t[1])))
    return d[1] / d[0]


def same_length(reps, west, east):
    cell = defaultdict(list)
    for k, v in reps.items():
        s = "W" if west(k) else "E" if east(k) else None
        if s:
            for g in v:
                cell[math.floor(math.log(sum(g)) / math.log(1.1)), k, s].append(g[2] / sum(g))
    rows = defaultdict(list)
    for (b, k, s), x in cell.items():
        rows[b].append((k[3], s, st.median(x)))
    use = {b: r for b, r in rows.items() if min(sum(s == z for _, s, _ in r) for z in "WE") >= 3}
    for b in sorted(use):
        r = use[b]
        print("  %.0f to %.0f ms: " % (1000 * 1.1 ** b, 1000 * 1.1 ** (b + 1)) + ", ".join(
            f"{n} {sum(s == z for _, s, _ in r)} repertoires, share {st.mean(x for _, s, x in r if s == z):.3f}" for z, n in (("W", "west"), ("E", "east"))))
    if len(use) < 2:
        return print("  fewer than two steps: open")
    names = sorted({(u, s) for r in use.values() for u, s, _ in r})

    def stat(lab):
        num = den = 0
        for r in use.values():
            w = [x for u, _, x in r if lab[u] == "W"]; e = [x for u, _, x in r if lab[u] == "E"]
            if w and e:
                n = min(len(w), len(e)); num += n * (st.mean(e) - st.mean(w)); den += n
        return num / den if den else 0.
    true = stat(dict(names)); rng = random.Random(SEED); hit = 0; s = [z for _, z in names]
    for _ in range(DRAWS):
        rng.shuffle(s); hit += abs(stat(dict(zip([u for u, _ in names], s)))) >= abs(true) - 1e-12
    print("  east minus west at the same length: %+.3f, p = %.4f" % (true, (hit + 1) / (DRAWS + 1)))


if __name__ == "__main__":
    W, E = (lambda k: k[1:3] == ("BAL", "slow")), (lambda k: k[1:3] == ("HEL", "fast"))
    reps = load(sys.argv[1])
    print("repertoires", sum(map(W, reps)), "west,", sum(map(E, reps)), "east; calls",
          sum(len(v) for k, v in reps.items() if W(k)), "and", sum(len(v) for k, v in reps.items() if E(k)))
    gw, ge = groups(reps, W), groups(reps, E)
    compare("FIRST QUESTION, by dialect", gw, ge)
    print("SECOND QUESTION, same length"); same_length(reps, W, E)
    print("\nAlso reported")
    compare("by place, whatever the dialect", groups(reps, lambda k: k[1] == "BAL"), groups(reps, lambda k: k[1] == "HEL"))
    c = load(sys.argv[1], True); compare("clean calls only", groups(c, W), groups(c, E))
    out = []
    for g in (gw, ge):
        for u in g:
            h = {k: v for k, v in g.items() if k != u}
            a, b = (h, ge) if g is gw else (gw, h)
            d = [x - y for x, y in zip(side(list(a.values())), side(list(b.values())))]; out.append((d[1] / d[0], u))
    print("one group left out: R from %.3f (without %s) to %.3f (without %s)" % (*min(out), *max(out)))
    for k, v in sorted(reps.items()):
        if k[1:3] == ("HEL", "slow"):
            m = [st.median(f(g) for g in v) for f in PARTS.values()]
            print("slow dialect in the east, repertoire %s: %d calls, %.0f %.0f %.0f ms, share %.3f" % (k[0], len(v), *(1000 * math.exp(m[i]) for i in (2, 3, 1)), m[4]))
