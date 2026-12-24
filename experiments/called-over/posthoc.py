"""Checks chosen after the score. python -I experiments/called-over/posthoc.py DIR [--worlds N]"""
import argparse, importlib.util, math, multiprocessing as mp, os, random, statistics as st

spec = importlib.util.spec_from_file_location("score", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
TOL, NEAR, NEED, RT = S.TOL, S.NEAR, S.NEED, S.RT


def before(group, cs):
    """Matched only on the gaps finished before the entry, so a change of rhythm afterwards counts as a change.
    Matched codas lasted at least to the entry. Returns per coda: clicks, seconds, and 'another number of clicks'
    beyond the matched ones."""
    out = []
    for a in cs:
        j = sum(x <= a.enter for x in a.rel)                    # clicks before the entry
        if j < 2 or not group.first(a, a.enter):
            continue

        def like(x):
            hit = [c for c in cs_clear if c is not x and c.rel[-1] >= a.enter and c.n >= j and
                   all(abs(p - q) <= TOL for p, q in zip(x.g[:j - 1], c.g))]
            return sorted(hit, key=lambda c: (c.rec != x.rec, abs(c.t - x.t)))[:NEAR]
        cs_clear = [c for c in group.cs if c.enter is None]
        m = like(a)
        if len(m) < NEED:
            continue

        def other(x, m):
            return sum(c.n != x.n for c in m) / len(m)
        ref = [other(x, y) for x, y in ((x, like(x)) for x in m) if len(y) >= NEED]
        if ref:
            out.append((a.n - st.mean(c.n for c in m), math.log(a.rel[-1] / st.mean(c.rel[-1] for c in m)),
                        100 * (other(a, m) - st.mean(ref))))
    return out


def pause(group, cs):
    """The first gap that begins 0.15 s or more after the entry, against the same gap of codas matched so far (log ratio)."""
    out = []
    for a in cs:
        k = group.first(a, a.enter)
        if not k or k >= a.n:
            continue
        m = [c for c in group.controls(a, k) if c.n > k]
        if len(m) < NEED:
            continue
        out.append((100 * (a.g[k - 1] - st.mean(c.g[k - 1] for c in m)), 100 * (a.g[k - 1] - st.mean(c.g[k - 1] for c in m) > .25)))
    return out


def loose(group, cs):
    """Clicks where the matched codas do not agree: stopped, foretold, number."""
    s = [0, 0.0, 0]
    for a in cs:
        k0 = group.first(a, a.enter)
        for k in range(k0 or a.n + 1, a.n + 1):
            c = group.controls(a, k)
            p = sum(x.n == k for x in c) / len(c) if len(c) >= NEED else 0
            if 1 - S.SURE + 1e-9 < p < S.SURE:
                s = [s[0] + (a.n == k), s[1] + p, s[2] + 1]
    return s


def mean_range(rows, i, draws=2000, level=.95):
    """Mean over codas, whole days redrawn."""
    rng, boot = random.Random(1), []
    use = [(len(r), sum(x[i] for x in r)) for r in rows]
    for _ in range(draws):
        d = [use[rng.randrange(len(use))] for _ in use]
        n = sum(x[0] for x in d)
        boot.append(sum(x[1] for x in d) / n if n else 0)
    boot.sort()
    return sum(x[1] for x in use) / max(1, sum(x[0] for x in use)), boot[int((1 - level) / 2 * draws)], boot[int((1 + level) / 2 * draws)]


def measure(groups):
    """groups: list of recordings lists, screened."""
    gs = [S.Group(S.codas(r, screen=False)) for r in groups]
    ent = [[c for c in g.cs if c.enter is not None] for g in gs]
    join = [S.tally(g, [(x, -RT) for x in S.codas(r, joined=True, screen=False)]) for g, r in zip(gs, groups)]
    return dict(tally=[S.tally(g, S.reactable(g)) for g in gs], before=[before(g, e) for g, e in zip(gs, ent)],
                pause=[pause(g, e) for g, e in zip(gs, ent)], loose=[loose(g, e) for g, e in zip(gs, ent)], join=join)


def numbers(m):
    t, j, l = S.add(m["tally"]), S.effect(S.add(m["join"])), [sum(x) for x in zip(*m["loose"])]
    b = [mean_range(m["before"], i) for i in range(3)]
    p = [mean_range(m["pause"], i) for i in range(2)]
    e = S.effect(t)
    return dict(verdict=S.verdict(m["tally"]), early=e[0], on=e[1], uncomparable=100 * t[6] / (t[0] + t[6]), clicks=b[0], seconds=b[1], other=b[2], gap=p[0], long=p[1],
                nb=sum(map(len, m["before"])), np=sum(map(len, m["pause"])), loose=l, joined_early=j[0], joined_on=j[1])


def redirect(rng, recs, q):
    """Nobody reacts (S.swap), then a share q of the entered whales that still have clicks to go changes rhythm: from the
    first click it could react at it goes on with the later gaps of a coda of the same day that differs there."""
    recs = [[list(c[0]) for c in r] for r in S.swap(rng, recs, "none", 0)]
    cs = S.codas([[(c, True) for c in r] for r in recs], screen=False)
    where = {(i, c[0]): j for i, r in enumerate(recs) for j, c in enumerate(r)}
    for a in cs:
        k = a.enter is not None and next((k for k in range(3, a.n + 1) if a.rel[k - 1] >= a.enter + RT), None)
        if not k or k >= a.n or rng.random() >= q:
            continue
        new = [c for c in cs if c.n > k and (c.n != a.n or any(abs(x - y) > TOL for x, y in zip(a.g[k - 1:], c.g[k - 1:])))]
        if new:
            rel = a.rel[:k]
            for g in rng.choice(new).g[k - 1:]:
                rel.append(rel[-1] + math.exp(g))
            recs[a.rec][where[a.rec, a.t]] = [a.t + x for x in rel]
    return [[(c, True) for c in r] for r in recs]


def world(args):
    seed, kind, q = args
    rng = random.Random(f"{seed}{kind}{q}")
    out = []
    for part in CTX:
        new = [redirect(rng, r, q) if kind == "redirect" else S.swap(rng, r, kind, q) for r in part]
        out.append(numbers(measure(new)))
    return out


CTX = []


def line(name, d):
    print("%-22s not comparable %4.1f%%  | matched before the entry, %3d codas: clicks %+.2f (%+.2f to %+.2f), length %+.1f%% (%+.1f to %+.1f), "
          "other number of clicks %+.1f points (%+.1f to %+.1f) | next gap, %3d codas: %+.1f%% (%+.1f to %+.1f), a quarter longer %.1f%% | "
          "open ends: stopped %d of %d, foretold %.1f | began over another: early %+.1f, ran on %+.1f"
          % ((name, d["uncomparable"], d["nb"]) + d["clicks"] + tuple(100 * x for x in d["seconds"]) + d["other"] + (d["np"],) + d["gap"]
             + (d["long"][0], d["loose"][0], d["loose"][2], d["loose"][1], d["joined_early"], d["joined_on"])), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--worlds", type=int, default=0)
    ap.add_argument("--only")
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    data = S.load(a.root)
    clean = {c: [[S.clean([x for x in r if len(x[0]) >= 2]) for r in recs] for recs in g.values()] for c, g in data.items()}
    CTX.extend([[r for c in S.MAIN for r in clean[c]], clean[S.PROGRAM]])
    for name, part in zip(("REAL three together", "REAL birth"), CTX):
        line(name, numbers(measure(part)))
    if a.worlds:
        with mp.get_context("fork").Pool(a.procs) as pool:
            for kind, q in (("none", 0), ("longer", .05), ("shorter", .05), ("marker", .05), ("redirect", .1), ("redirect", .3)):
                if a.only and kind != a.only:
                    continue
                res = pool.map(world, [(k, kind, q) for k in range(a.worlds)], 1)
                for i, name in enumerate(("three together", "birth")):
                    w = [r[i] for r in res]
                    f = lambda k, j=None: sorted(x[k] if j is None else x[k][j] for x in w)
                    r = lambda v: "%.1f (%.1f to %.1f)" % (st.mean(v), v[int(.025 * len(v))], v[min(len(v) - 1, int(.975 * len(v)))])
                    print("%s %g, %s, %d worlds: planned verdict yes %d no %d | early %+.1f ran on %+.1f | not comparable %s%% | clicks %s | length %s%% | other number %s | next gap %s%% | began over another early %s ran on %s"
                          % (kind, q, name, len(w), sum(x["verdict"] == "yes" for x in w), sum(x["verdict"] == "no" for x in w), st.mean(f("early")), st.mean(f("on")), r(f("uncomparable")), "%.2f (%.2f to %.2f)" % (st.mean(f("clicks", 0)), f("clicks", 0)[int(.025 * len(w))], f("clicks", 0)[int(.975 * len(w))]),
                             r([100 * x for x in f("seconds", 0)]), r(f("other", 0)), r(f("gap", 0)), r(f("joined_early")), r(f("joined_on"))), flush=True)
