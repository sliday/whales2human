"""Totals, chance range, p-values and recording reuse, from extract.py's table and the hand labels.
python -I multiplicity.py REPO TABLE.csv"""
import csv, os, re, sys
from collections import Counter, defaultdict
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from logrows import *
from extract import pvals

rng = np.random.default_rng(20261223)
TAIL = re.compile(r"(?<![\d/.,])(\d[\d,]*)\s*(?:/|of)\s*(199|499|999|1,?000|1,?999|2,?000|4,?999|9,?999|10,?000)(?![\d,/])")


def pfixed(s):
    """pvals() without 'no-tail' and '1,035', plus tails written as counts. Written after the check sample was scored."""
    s = re.sub(r"\bno-tail\b", "", s)
    s = re.sub(r"(tails?\s+)\d{1,3},\d{3}\b(?!\s*/)", r"\1", s)
    out = pvals(s)
    for m in TAIL.finditer(s):
        a, b = (int(x.replace(",", "")) for x in m.groups())
        near, after = s[max(0, m.start() - 45):m.start()], s[m.end():m.end() + 45]
        if a > b or re.search(r"\btails?\s*(of|was|is|:)?\s*$", near):
            continue
        if re.search(r"^\s*(controls beaten)", after) or re.search(r"\bBeat $", near):
            out.append(round(1 - a / b, 6))
        elif re.search(r"as (well|good)|matched or beat|reached the measured|at least as|at least actual", after) or re.search(r"beat the gain $|shuffled cue beat it $", near):
            out.append(round(a / b, 6))
    return out


def share(k, n):
    c = stats.binomtest(k, n).proportion_ci(method="exact")
    return f"{k}/{n} = {k / n:.3f} [{c.low:.3f}, {c.high:.3f}]"


def main():
    repo, table = sys.argv[1:3]
    rs, X = rows(repo), list(csv.DictReader(open(table)))
    lab = lambda f: {int(r["n"]): r for r in csv.DictReader(open(os.path.join(HERE, f)))}
    chk, rev, ext = lab("check-labels.csv"), lab("reviewed-positives.csv"), lab("extra-labels.csv")
    failed = lambda i: X[i]["folder"].startswith("theories/failed")
    N = len(X)
    pr = [x["pr"] or f"row{x['n']}" for x in X]
    v = [x["verdict"] for x in X]
    print("rows", N, "PRs", len(set(pr)), Counter(v))
    print("PRs with a program positive", len({pr[i] for i in range(N) if v[i] == "POS"}))

    A = [i for i in range(N) if v[i] == "POS"]
    B = [i for i in range(N) if v[i] != "POS" and not failed(i)]
    C = [i for i in range(N) if v[i] != "POS" and failed(i)]
    held = {i: int(r["held"]) for i, r in rev.items()}
    ka = sum(held.values())
    kinds = Counter(rev[i]["about"] for i in A if held[i])
    print("program positives read", len(A), "held", ka, dict(kinds))
    lb = {i: chk[i]["label"] == "POS" for i in B if i in chk}
    le = {i: r["held"] == "1" for i, r in ext.items()}
    lc = {i: chk[i]["label"] == "POS" for i in C if i in chk}
    print("missed: other pages, blind", sum(lb.values()), len(lb), "extra", sum(le.values()), len(le), "failed pages", sum(lc.values()), len(lc))
    b = {**lb, **le}

    def total(ka, kb, nb, kc, nc):
        d = ka + len(B) * rng.beta(kb + .5, nb - kb + .5, 100000) + len(C) * rng.beta(kc + .5, nc - kc + .5, 100000)
        return ka + len(B) * kb / nb + len(C) * kc / nc, np.percentile(d, [2.5, 97.5])
    est, ci = total(ka, sum(b.values()), len(b), sum(lc.values()), len(lc))
    print(f"strata {len(A)} {len(B)} {len(C)}; estimated held rows {est:.0f} [{ci[0]:.0f}, {ci[1]:.0f}]")
    eb, cb = total(ka, sum(lb.values()), len(lb), sum(lc.values()), len(lc))
    print(f"  missed rate from blind labels only: {eb:.0f} [{cb[0]:.0f}, {cb[1]:.0f}]; blind against extra, Fisher p={stats.fisher_exact([[sum(lb.values()), len(lb) - sum(lb.values())], [sum(le.values()), len(le) - sum(le.values())]])[1]:.2f}")
    print("blind sample alone", share(sum(r["label"] == "POS" for r in chk.values()), len(chk)))
    ab = lambda src, i: src[i]["about"] in ("calls", "whales")
    kwa = sum(ab(rev, i) for i in A if held[i])
    kwb = sum(b[i] and ab(chk if i in chk else ext, i) for i in b)
    ew, cw = total(kwa, kwb, len(b), 0, len(lc))
    print(f"about whales or their calls: {kwa} read, {kwb}/{len(b)} missed, total {ew:.0f} [{cw[0]:.0f}, {cw[1]:.0f}]")

    none = sum(x == "NONE" for x in v)
    chkt = sum(r["label"] != "NONE" for r in chk.values())
    tests = N * chkt / len(chk)
    dec = N * sum(r["label"] in ("POS", "NEG") for r in chk.values()) / len(chk)
    print(f"tests (hand rate) {tests:.0f}, with a decided verdict {dec:.0f}; program: {N - none} and {sum(x in ('POS', 'NEG') for x in v)}")
    for name, q in [("5%", .05), ("2.5%", .025), ("null bench median", np.median([15, 6, 26, 32, 34, 8, 57, 21]) / 100), ("null bench low", .06), ("null bench high", .57)]:
        print(f"  {name:18s} level {q:.3f}: expected {tests * q:.0f} of all tests, {dec * q:.0f} of decided")

    P1, P2 = {}, {}
    allp, allold, kept = [], [], []
    for i, r in enumerate(rs):
        e, l = clean(r["evid"]), clean(lead(page(repo, r)))
        allold += pvals(e)
        f = pfixed(e)
        allp += f
        one = (f or pfixed(l) or [None])[0]
        if one is not None and pr[i] not in P1:
            P1[pr[i]] = one
            P2[pr[i]] = i
    p, q = np.array(list(P1.values())), np.array(allp)
    print("evidence cells: p-values before fix", len(allold), "after", len(allp))
    for name, a in [("one per PR", p), ("every p in evidence cells", q)]:
        h = np.histogram(a, np.linspace(0, 1, 21))[0]
        print(name, len(a), "bins of .05:", h.tolist())
        print("   below .05", share(int((a < .05).sum()), len(a)), "| below .01", int((a < .01).sum()), "| .01 bins to .10", [int(((a >= x / 100 - 1e-9) & (a < (x + 1) / 100 - 1e-9)).sum()) for x in range(10)])
        n1, n2 = int(((a >= .04) & (a < .05)).sum()), int(((a >= .05) & (a < .06)).sum())
        print("   .04-.05 against .05-.06:", n1, n2, f"p={stats.binomtest(n1, n1 + n2).pvalue:.2f}")
        pi0 = min(1, 2 * (a > .5).mean())
        print(f"   Storey: null share {pi0:.2f}, expected null p below .05 = {pi0 * .05 * len(a):.1f} of {(a < .05).sum()}")
    hp = {x for i, x in enumerate(pr) if v[i] == "POS" and held.get(i)}
    s = [P1[x] for x in hp if x in P1]
    print("held PRs with a p", len(s), "of", len(hp), "| below .05:", sum(x < .05 for x in s), sorted(s))
    print("p by recording group, one per PR (below .05 / all)")
    for g in ("early", "later", "sw103a", "may", "birth", "pacific"):
        a = [P1[x] for x, i in P2.items() if g in X[i]["groups"].split()]
        print("  ", g, sum(t < .05 for t in a), len(a))

    G, S, H = defaultdict(set), defaultdict(set), defaultdict(set)
    for i, x in enumerate(X):
        if v[i] == "NONE":
            continue
        for g in x["groups"].split():
            G[g].add(pr[i])
            if held.get(i):
                H[g].add(pr[i])
        for z in x["sources"].split():
            S[z].add(pr[i])
    T = {pr[i] for i in range(N) if v[i] != "NONE"}
    words, cites = G.pop("early-words"), G.pop("early-source")
    print("seven development dates: tag or date", len(G["early"]), "| or only words such as 'seven dates'", len(words - G["early"]), "| only cite S01, S06 or S19A", len(cites - words - G["early"]))
    print("PRs with a test", len(T), "| touching any group", len(set().union(*G.values())))
    for g, z in sorted(G.items(), key=lambda t: -len(t[1])):
        print(f"  {g:8s} {len(z)} PRs, {len(H[g])} read as held")
    print("  no group named:", len(T - set().union(*G.values())))
    print("sources:", [(z, len(w)) for z, w in sorted(S.items(), key=lambda t: -len(t[1]))[:14]])
    print("one of S01 S06 S19A:", len(S["S01"] | S["S06"] | S["S19A"]))


if __name__ == "__main__":
    main()
