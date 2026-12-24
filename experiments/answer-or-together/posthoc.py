"""Checks chosen after the score (see the result page). All post hoc.

python3 -I experiments/answer-or-together/posthoc.py DIR [--procs 8]
"""
import argparse, collections, importlib.util, math, multiprocessing as mp, os, random
import statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(HERE, "score.py"))
S = sys.modules["score"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
L = S.L0


def exposed(cs, x, y, third, use_end, back):
    """Did a coda start (or end) in the `back` seconds before the earlier of two starts?"""
    t = min(x.start, y.start)
    return any((not third or c.voice not in (x.voice, y.voice))
               and t - back <= (c.end if use_end else c.start) < t for c in cs)


def split(data, third, use_end, back):
    """Near pairs, observed and expected, only at wearer starts without that exposure.
    A wearer start is kept by its own history, so the expected count uses the same starts."""
    out = []
    for cls in data.values():
        for cs, a, b in cls:
            w = []
            for c in cs:
                if c.voice == "w":
                    hit = any((c2.voice != "w" or not third) and c2 is not c
                              and c.start - back <= (c2.end if use_end else c2.start)
                              < c.start - L for c2 in cs)
                    if not hit:
                        w.append(c.start - a)
            out.append((w, [c.start - a for c in cs if c.voice != "w"], b - a))
    return S.score(out, L)


def end_world(rng, job, pools, g, pw, po):
    """Like S.plant, but an answer is timed from the END of the coda heard."""
    tag, a, b, voices = job
    q = {}
    for v, s, e in voices:
        s, e = sorted(min(max(x + rng.uniform(-5, 5), a), b) for x in (s, e))
        q[v] = dict(role="w" if v == "w" else "o", lo=s, hi=e, own=s, ans=None, busy=-1e9)
    out = []
    while True:
        t, v = min((min(z["own"], z["ans"] if z["ans"] is not None else math.inf), v)
                   for v, z in q.items())
        if t == math.inf:
            return out
        z = q[v]
        ans = z["ans"] is not None and z["ans"] <= z["own"]
        if ans:
            z["ans"] = None
        if (ans and t < z["busy"]) or t > z["hi"]:
            if not ans:
                z["own"] = math.inf
            continue
        gaps, durs, _ = pools[tag, z["role"]]
        d = rng.choice(durs)
        out.append((v, t, t + d))
        z.update(busy=t + d, own=t + max(rng.choice(gaps) * g, d + .05), ans=None)
        for u, r in q.items():
            if u != v and r["lo"] <= t <= r["hi"] and rng.random() < (pw if r["role"] == "w" else po):
                x = t + d + S.delay(rng, "answer", L)
                if r["ans"] is None or x < r["ans"]:
                    r["ans"] = x


def end_one(args):
    seed, par = args
    jobs, pools = S.CTX["all"]
    rng = random.Random(seed)
    w = [end_world(rng, j, pools, *par) for j in jobs]
    O, N, _ = S.score(S.as_sets(w, jobs), L)
    return [o / n for o, n in zip(O, N)], sum(map(len, w))


def main(root, procs):
    raw, date = S.load(root)
    data = {t: S.clusters(S.screen(cs)[0]) for t, cs in raw.items()}
    O, N, R = S.score(S.real_sets(data), L)
    ex = [o - n for o, n in zip(O, N)]
    print(f"excess within 1 s: near {ex[0]:.1f}, before {ex[1]:.1f}, after {ex[2]:.1f}; "
          f"near share {ex[0] / sum(ex):.0%}")

    per = {t: S.score(S.real_sets({t: c}), L)[:2] for t, c in data.items()}
    rng = random.Random(1)
    boot = collections.defaultdict(list)
    for _ in range(5000):
        pick = [per[rng.choice(list(per))] for _ in per]
        o = [sum(p[0][i] for p in pick) for i in range(3)]
        n = [sum(p[1][i] for p in pick) for i in range(3)]
        boot["near"].append(o[0] / n[0])
        boot["share"].append((o[0] - n[0]) / (sum(o) - sum(n)))
        boot["near over the rest"].append(o[0] / n[0] / ((o[1] + o[2]) / (n[1] + n[2])))
    for k, v in boot.items():
        v.sort()
        print(f"dates redrawn, {k}: {S.pct(v, .025):.2f} to {S.pct(v, .975):.2f}")
    loo = [sum(p[0][0] for u, p in per.items() if u != t) / sum(p[1][0] for u, p in per.items() if u != t)
           for t in per]
    print(f"R near without any one date: {min(loo):.2f} to {max(loo):.2f}")

    print("profile, other start minus wearer start, 50 ms bins: observed / expected")
    line = []
    for k in range(-10, 10):
        a, b = k * .05, (k + 1) * .05
        o = n = 0
        for w, oth, span in S.real_sets(data):
            for x in w:
                for y in oth:
                    o += a <= y - x < b
                    for j in (-1, 0, 1):
                        n += S.chance(y, x, j, span, a, b)
        line.append(f"{a * 1000:+.0f}: {o}/{n:.0f}")
    print("  " + ", ".join(line))

    print("near pairs, by what came before the earlier start:")
    for third in (True, False):
        for back in (1.5, 3.0):
            tot = s = e = 0
            for cls in data.values():
                for cs, _, _ in cls:
                    for x in cs:
                        for y in cs:
                            if x.voice == "w" and y.voice != "w" and abs(x.start - y.start) < L:
                                tot += 1
                                s += exposed(cs, x, y, third, False, back)
                                e += exposed(cs, x, y, third, True, back)
            print(f"  {'a third voice' if third else 'any voice'}, {back} s: of {tot}, {s} after a "
                  f"start, {e} after an end")
    for back in (1.5, 3.0):
        O, N, R = split(data, True, True, back)
        print(f"wearer starts with no other voice's coda ending in the {back} s before: near {O[0]} / "
              f"{N[0]:.1f} = {R[0]:.2f}, before {R[1]:.2f}, after {R[2]:.2f}")

    S.CTX["all"] = S.prepare(data)
    size = sum(len(x[0]) for v in data.values() for x in v)
    target = S.score(S.real_sets(data), L)[2]
    with mp.get_context("fork").Pool(procs) as pool:
        print("answering only, with more first clicks lost (T-1099 names this and did not test it):")
        for lost in (.2, .4, .6, .8):
            S.compare(pool, f"  {lost:.0%} lost", "all", target, size, lost=lost, m=400)
        print("answers timed from the END of the coda heard, by share of codas answered:")
        for p in (.1, .3, .5, .7, .9):
            g = 1.2
            for it in range(8):
                res = pool.map(end_one, [(f"{p}-{it}-{k}", (g, p, p)) for k in range(24)])
                g *= st.mean(c for _, c in res) / size
            res = pool.map(end_one, [(f"{p}-r-{k}", (g, p, p)) for k in range(300)])
            xs = sorted(r[0] for r, _ in res)
            print(f"  {p:.0%}: codas {st.mean(c for _, c in res):.0f} of {size}, near {st.median(xs):.2f} "
                  f"({S.pct(xs, .025):.2f} to {S.pct(xs, .975):.2f}), before "
                  f"{st.mean(r[1] for r, _ in res):.2f}, after {st.mean(r[2] for r, _ in res):.2f}")
    print(f"  observed: near {target[0]:.2f}, before {target[1]:.2f}, after {target[2]:.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    main(a.root, a.procs)
