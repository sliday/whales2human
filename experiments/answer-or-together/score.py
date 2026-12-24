"""Can whales that only answer each other produce the joint coda starts? (plan.md)

python3 -I experiments/answer-or-together/score.py DIR [--procs 8]
python3 -I experiments/answer-or-together/score.py --test

DIR holds S19A/ and S01/ as in experiments/README.md. Standard library only.
"""
import argparse, bisect, collections, csv, hashlib, importlib.util, math, multiprocessing as mp
import os, random, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "S19A/dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01/DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S01/sperm-whale-dialogues.csv":
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
L0, EDGE, LO, HI = 0.15, 1.0, 2.0, 10.0
Coda = collections.namedtuple("Coda", "tag voice start end first n gaps clicks s01")


def table(root, rel):
    path = os.path.join(root, rel)
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != FILES[rel]:
        sys.exit("unexpected input: " + rel)
    return list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))


def load(root):
    dates = {r["codaNUM2018"].strip(): r["Date"].strip().replace("/", "-")
             for r in table(root, "S01/DominicaCodas.csv")}
    orig = {(r["REC"][:6], round(float(r["TsTo"]), 3), int(r["nClicks"])): r["Whale"]
            for r in table(root, "S01/sperm-whale-dialogues.csv")}
    codas, votes = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for r in table(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv"):
        tag, key = r["Tag"], r["codaNUM2018"].strip().split(".")[0]
        if key in dates:
            votes[tag][dates[key]] += 1
        if not r["Focal"].strip():
            continue
        n, start, gaps = int(float(r["nClicks"])), float(r["TsTo"]), []
        for k in range(1, min(n - 1, 40) + 1):
            g = float(r[f"ICI{k}"] or 0)
            if g <= 0:
                break
            gaps.append(g)
        clicks = [start]
        for g in gaps:
            clicks.append(clicks[-1] + g)
        voice = "w" if float(r["Focal"]) == 1 else "o" + r["Whale"]
        codas[tag].append(Coda(tag, voice, start, clicks[-1], gaps[0] if gaps else 0.0, n,
                               gaps, clicks, orig.get((tag, round(start, 3), n))))
    date = {t: votes[t].most_common(1)[0][0] for t in codas}
    best = {}
    for t in sorted(codas):
        n = sum(c.voice == "w" for c in codas[t])
        if n and (date[t] not in best or n > best[date[t]][0]):
            best[date[t]] = (n, t)
    return {t: codas[t] for _, t in best.values()}, date


def screen(codas):
    wear = [c for c in codas if c.voice == "w"]
    wc = sorted(x for c in wear for x in c.clicks)
    out, dropped = [], 0
    for c in codas:
        if c.voice != "w":
            bad = any(bisect.bisect_right(wc, x + .001) > bisect.bisect_left(wc, x - .001)
                      for x in c.clicks)
            bad = bad or any(w.n == c.n and len(w.gaps) == len(c.gaps)
                             and abs(w.start - c.start) <= 2
                             and all(abs(a - b) <= .01 for a, b in zip(w.gaps, c.gaps))
                             for w in wear)
            if bad:
                dropped += 1
                continue
        out.append(c)
    return sorted(out, key=lambda c: (c.start, c.voice)), dropped


def clusters(codas):
    out = []
    for c in codas:
        if out and c.start <= out[-1][1] + 30:
            out[-1][0].append(c)
            out[-1][1] = max(out[-1][1], c.end)
        else:
            out.append([[c], c.end])
    keep = []
    for cs, end in out:
        w = sum(c.voice == "w" for c in cs)
        if w >= 2 and len(cs) - w >= 2 and end - cs[0].start >= 25:
            keep.append((cs, cs[0].start, end))
    return keep


def overlap(a, b, c, d):
    return max(0.0, min(b, d) - max(a, c))


def chance(o, w, k, span, a, b):
    """Share of shifts u in [-10, -2] and [2, 10] s that wrap o into [0, span) by k turns and put it
    between a and b after w. Times count from the start of the cluster."""
    d, lo, hi = o + k * span - w, -k * span - o, (1 - k) * span - o
    a, b = max(a - d, lo), min(b - d, hi)
    return (overlap(a, b, LO, HI) + overlap(a, b, -HI, -LO)) / (2 * (HI - LO))


def counts(wear, oth, span, L):
    """Observed and expected pairs in near, before, after. Exact mean over wrapped shifts.
    Times count from the start of the cluster. Corrected after review on 2026-12-23: before, a shift
    was not held inside the cluster, which counted up to 1 s too much at each end."""
    wins = ((-L, L), (-EDGE, -L), (L, EDGE))
    O, N = [0, 0, 0], [0.0, 0.0, 0.0]
    oth = sorted(oth)
    for w in wear:
        for o in oth[bisect.bisect_left(oth, w - EDGE):bisect.bisect_right(oth, w + EDGE)]:
            d = o - w
            if abs(d) < L:
                O[0] += 1
            elif -EDGE < d <= -L:
                O[1] += 1
            elif L <= d < EDGE:
                O[2] += 1
        for k in (-1, 0, 1):
            lo, hi = w - HI - EDGE - k * span, w + HI + EDGE - k * span
            for o in oth[bisect.bisect_left(oth, lo):bisect.bisect_right(oth, hi)]:
                for i, (a, b) in enumerate(wins):
                    N[i] += chance(o, w, k, span, a, b)
    return O, N


def score(sets, L):
    """sets: list of (wearer starts, other starts, span). Returns O, N, R."""
    O, N = [0, 0, 0], [0.0, 0.0, 0.0]
    for w, o, span in sets:
        a, b = counts(w, o, span, L)
        for i in range(3):
            O[i] += a[i]
            N[i] += b[i]
    return O, N, [x / y if y else float("nan") for x, y in zip(O, N)]


def prepare(data):
    """Per cluster: voices with active range, and pools by tag and role."""
    pools, jobs = {}, []
    for tag, cls in data.items():
        gap, dur, first = (collections.defaultdict(list) for _ in range(3))
        for cs, a, b in cls:
            by = collections.defaultdict(list)
            for c in cs:
                role = "w" if c.voice == "w" else "o"
                by[c.voice].append(c.start)
                dur[role].append(c.end - c.start)
                if c.first:
                    first[role].append(c.first)
            for v, s in by.items():
                gap["w" if v == "w" else "o"] += [y - x for x, y in zip(s, s[1:]) if 0 < y - x <= 60]
            jobs.append((tag, a, b, [(v, s[0], s[-1]) for v, s in sorted(by.items())]))
        for role in "wo":
            pools[tag, role] = (gap[role] or gap["w"] + gap["o"], dur[role], first[role] or [0.1])
    return jobs, pools


def delay(rng, kind, L):
    while True:
        if kind == "answer":
            x = L + rng.expovariate(1 / 0.3)
        elif kind == "uniform":
            x = rng.uniform(L, EDGE)
        else:
            x = abs(rng.gauss(0, 0.4))
        if x < EDGE:
            return x


def plant(rng, job, pools, kind, L, g, pw, po, lost=0.0):
    """One planted cluster: list of (voice, start, end)."""
    tag, a, b, voices = job
    state = {}
    for v, s, e in voices:
        s, e = (min(max(x + rng.uniform(-5, 5), a), b) for x in (s, e))
        s, e = min(s, e), max(s, e)
        state[v] = dict(role="w" if v == "w" else "o", lo=s, hi=e, own=s, ans=None, busy=-1e9)
    out = []
    while True:
        t, v = min((min(q["own"], q["ans"] if q["ans"] is not None else math.inf), v)
                   for v, q in state.items())
        if t == math.inf:
            break
        q = state[v]
        answering = q["ans"] is not None and q["ans"] <= q["own"]
        if answering:
            q["ans"] = None
            if t < q["busy"]:
                continue
        if t > q["hi"]:
            if not answering:
                q["own"] = math.inf
            continue
        gaps, durs, firsts = pools[tag, q["role"]]
        d = rng.choice(durs)
        out.append((v, t + (rng.choice(firsts) if lost and rng.random() < lost else 0.0), t + d))
        q["busy"] = t + d
        q["own"] = t + max(rng.choice(gaps) * g, d + 0.05)
        q["ans"] = None
        for u, r in state.items():
            if u != v and r["lo"] <= t <= r["hi"]:
                if rng.random() < (pw if r["role"] == "w" else po):
                    x = t + delay(rng, kind, L)
                    if r["ans"] is None or x < r["ans"]:
                        r["ans"] = x
    return out


def as_sets(worlds, jobs):
    return [([s - j[1] for v, s, _ in w if v == "w"], [s - j[1] for v, s, _ in w if v != "w"], j[2] - j[1])
            for w, j in zip(worlds, jobs)]


CTX = {}


def one(args):
    seed, name, kind, Lgen, L, par, lost = args
    jobs, pools = CTX[name]
    rng = random.Random(seed)
    worlds = [plant(rng, j, pools, kind, Lgen, *par, lost=lost) for j in jobs]
    O, N, _ = score(as_sets(worlds, jobs), L)
    return O, N, sum(map(len, worlds))


def tune(pool, name, kind, Lgen, L, target, n, tag, lost=0.0):
    """Match coda number, R before (answers by the wearer) and R after (answers by others)."""
    g, pw, po = 1.0, 0.15, 0.15
    for it in range(40):
        m = 40 if it < 25 else 200
        res = pool.map(one, [(f"{tag}-{it}-{k}", name, kind, Lgen, L, (g, pw, po), lost)
                             for k in range(m)], chunksize=4)
        r = [st.mean(O[i] / N[i] for O, N, _ in res) for i in range(3)]
        c = st.mean(x[2] for x in res)
        err = (c / n - 1, r[1] / target[1] - 1, r[2] / target[2] - 1)
        if m == 200 and max(map(abs, err)) <= 0.03:
            break
        g *= (c / n) ** 0.8
        pw = min(1.0, max(0.0, pw - 0.25 * (r[1] - target[1])))
        po = min(1.0, max(0.0, po - 0.25 * (r[2] - target[2])))
    ok = max(map(abs, err)) <= 0.03
    print(f"  tuned {tag}: g {g:.3f} p_w {pw:.3f} p_o {po:.3f} | codas {c:.0f} of {n}, before "
          f"{r[1]:.2f}, after {r[2]:.2f} (targets {target[1]:.2f}, {target[2]:.2f})"
          f"{'' if ok else '  NOT REACHED'}", flush=True)
    return (g, pw, po), ok


def draws(pool, name, kind, Lgen, L, par, m, tag, lost=0.0):
    res = pool.map(one, [(f"{tag}-run-{k}", name, kind, Lgen, L, par, lost) for k in range(m)],
                   chunksize=8)
    return sorted(O[0] / N[0] for O, N, _ in res)


def pct(xs, q):
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def compare(pool, label, name, obs, n, L=L0, kind="answer", lost=0.0, m=1000):
    par, ok = tune(pool, name, kind, L, L, obs, n, label, lost)
    xs = draws(pool, name, kind, L, L, par, m, label, lost)
    p = (1 + sum(x >= obs[0] for x in xs)) / (m + 1)
    print(f"{label}: R near {obs[0]:.2f}; planted median {st.median(xs):.2f}, 95% "
          f"{pct(xs, .025):.2f} to {pct(xs, .975):.2f}; p {p:.4f}", flush=True)
    return par, ok, xs, p


# ------------------------------------------------------------ T-865's own model

def lead_module():
    spec = importlib.util.spec_from_file_location(
        "lead_placebo", os.path.join(HERE, "..", "lead_placebo.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.log = lambda *a: None
    return mod


def hazard(worlds, jobs):
    M = CTX["lead"]
    rows, line = [], 0
    for ci, (w, j) in enumerate(zip(worlds, jobs)):
        for v, s, e in w:
            line += 1
            r = M.Row()
            r.line, r.tag, r.focal, r.n = line, j[0], int(v == "w"), 2
            r.unit = f"{j[0]}#{ci}"
            r.start, r.end = int(round(s * 1e9)) * (M.U // 10**9), int(round(e * 1e9)) * (M.U // 10**9)
            r.gaps, r.clicks, r.complete = [r.end - r.start], [r.start, r.end], True
            r.reach, r.flag, r.block = r.end, False, None
            rows.append(r)
    ivs, _ = M.build_intervals(rows, None)
    by = collections.defaultdict(list)
    for r in rows:
        by[r.unit].append(r)
    b = M.fit(M.risk_sets(ivs, {u: M.Tag(rs) for u, rs in by.items()}, [(-1, 0), (0, 1)]), 6)
    return math.exp(b[0]), math.exp(b[1])


def hazard_one(args):
    seed, kind, L, par = args
    jobs, pools = CTX["all"]
    rng = random.Random(seed)
    return hazard([plant(rng, j, pools, kind, L, *par) for j in jobs], jobs)


# ------------------------------------------------------------ main

def real_sets(data, near_ok=None):
    return [([c.start - a for c in cs if c.voice == "w"], [c.start - a for c in cs if c.voice != "w"], b - a)
            for cls in data.values() for cs, a, b in cls]


def main(root, procs):
    raw, date = load(root)
    data = {}
    for t, cs in raw.items():
        kept, dropped = screen(cs)
        cls = clusters(kept)
        print(f"{date[t]} {t}: {len(cs)} codas, {dropped} screened out, {len(cls)} clusters, "
              f"{sum(c.voice == 'w' for x in cls for c in x[0])} wearer and "
              f"{sum(c.voice != 'w' for x in cls for c in x[0])} other codas")
        if cls:
            data[t] = cls
    small = {t: v for t, v in data.items() if t != "sw061b"}
    CTX["all"], CTX["small"], CTX["lead"] = prepare(data), prepare(small), lead_module()
    size = {"all": sum(len(x[0]) for v in data.values() for x in v),
            "small": sum(len(x[0]) for v in small.values() for x in v)}
    print(f"in all {len(data)} dates, {sum(map(len, data.values()))} clusters, {size['all']} codas\n")

    def show(label, d, L):
        O, N, R = score(real_sets(d), L)
        print(f"{label} L {L:.2f}: near {O[0]} / {N[0]:.1f} = {R[0]:.2f}; before {O[1]} / "
              f"{N[1]:.1f} = {R[1]:.2f}; after {O[2]} / {N[2]:.1f} = {R[2]:.2f}")
        return R

    print("OBSERVED")
    obs = {(n, L): show(n, d, L) for n, d in (("all", data), ("small", small))
           for L in (.05, .10, .15, .20)}
    for t in data:
        show(f"  {date[t]} {t}", {t: data[t]}, L0)
    near = diff = known = fresh = 0
    for cls in data.values():
        for cs, _, _ in cls:
            for w in cs:
                for o in cs:
                    if w.voice == "w" and o.voice != "w" and abs(o.start - w.start) < L0:
                        near += 1
                        known += w.s01 is not None and o.s01 is not None
                        diff += None not in (w.s01, o.s01) and w.s01 != o.s01
                        t0 = min(w.start, o.start)
                        fresh += not any(t0 - 1.5 <= c.start < t0 for c in cs)
    print(f"near pairs {near}: {known} with both codas in S01, {diff} of them two voices there too; "
          f"{fresh} with no start in the 1.5 s before\n")

    with mp.get_context("fork").Pool(procs) as pool:
        print("ANSWERING ONLY")
        par, ok, xs, p = compare(pool, "primary", "all", obs["all", L0], size["all"])
        _, ok2, _, p2 = compare(pool, "without sw061b", "small", obs["small", L0], size["small"])
        _, ok3, _, p3 = compare(pool, "5% first clicks lost", "all", obs["all", L0], size["all"],
                                lost=.05)
        compare(pool, "10% first clicks lost", "all", obs["all", L0], size["all"], lost=.10)
        compare(pool, "uniform answer times", "all", obs["all", L0], size["all"], kind="uniform")
        for L in (.05, .10, .20):
            compare(pool, f"L {L:.2f}", "all", obs["all", L], size["all"], L=L)
        print("\nTOGETHER")
        tpar, tok = tune(pool, "all", "together", 0.0, L0, obs["all", L0], size["all"], "together")
        ts = draws(pool, "all", "together", 0.0, L0, tpar, 500, "together")
        power = sum(x > pct(xs, .975) for x in ts) / len(ts)
        print(f"together: planted median {st.median(ts):.2f}, 95% {pct(ts, .025):.2f} to "
              f"{pct(ts, .975):.2f}; above the answering-only 97.5% point in {power:.1%}\n")

        print("T-865's MODEL")
        real = [[(c.voice, c.start, c.end) for c in cs] for v in data.values() for cs, _, _ in v]
        h = hazard(real, CTX["all"][0])
        print(f"real clusters: heard {h[0]:.2f}, not yet heard {h[1]:.2f}, ratio {h[0] / h[1]:.2f}")
        med = {}
        for kind, L, q in (("answer", L0, par), ("together", 0.0, tpar)):
            hs = pool.map(hazard_one, [(f"hz-{kind}-{k}", kind, L, q) for k in range(100)])
            cols = [sorted(x) for x in ([a for a, _ in hs], [b for _, b in hs], [a / b for a, b in hs])]
            med[kind] = st.median(cols[1])
            print(f"{kind}: " + ", ".join(f"{n} {st.median(c):.2f} ({pct(c, .025):.2f} to "
                  f"{pct(c, .975):.2f})" for n, c in zip(("heard", "not yet heard", "ratio"), cols)))

    if not (ok and ok2 and ok3) or power < .8:
        v = "undecided"
    elif p <= .025 and p2 <= .05 and p3 <= .05:
        v = "rejected"
    elif p > .10:
        v = "enough"
    else:
        v = "undecided"
    print(f"\nVERDICT, answering alone: {v} (p {p:.4f}, {p2:.4f} without sw061b, {p3:.4f} with lost "
          f"clicks, power {power:.1%})")
    print("VERDICT, coda not yet heard: " + ("not a placebo" if med["answer"] >= 1.5 else
          "not shown to fail as a placebo") + f" (median {med['answer']:.2f}, limit 1.5)")


def test():
    # one pair 0.05 s apart; exact expectation by brute force
    O, N = counts([50.0], [50.05, 53.0], 100.0, .15)
    assert O == [1, 0, 0]
    step, hit, tot = .001, [0, 0, 0], 0
    for i in range(8000):
        for u in (2 + (i + .5) * step, -2 - (i + .5) * step):
            tot += 1
            for o in (50.05, 53.0):
                d = (o + u) % 100 - 50
                hit[0] += abs(d) < .15
                hit[1] += -1 < d <= -.15
                hit[2] += .15 <= d < 1
    assert all(abs(h / tot - n) < 2e-3 for h, n in zip(hit, N)), (hit, tot, N)
    # the same at the ends of a cluster, where the first version counted too much
    wear, oth, hit = [0.0, 0.4, 29.7], [0.0, 3.1, 24.5, 29.9], [0, 0, 0]
    N = counts(wear, oth, 30.0, .15)[1]
    for i in range(8000):
        for u in (2 + (i + .5) * step, -2 - (i + .5) * step):
            for o in oth:
                for w in wear:
                    d = (o + u) % 30 - w
                    hit[0] += abs(d) < .15
                    hit[1] += -1 < d <= -.15
                    hit[2] += .15 <= d < 1
    assert all(abs(h / tot - n) < 2e-3 for h, n in zip(hit, N)), (hit, tot, N)
    # planted: no self-overlap, and no answers means R of about 1 everywhere
    rng = random.Random(1)
    pools = {("x", "w"): ([4, 5, 6.5, 7], [.8, 1.2], [.2]), ("x", "o"): ([4.4, 5.2, 6, 8], [.7, 1], [.2])}
    job = ("x", 0.0, 3000.0, [("o2", 0, 3000), ("w", 0, 3000)])
    w = plant(rng, job, pools, "answer", .15, 1, 0, 0)
    by = collections.defaultdict(list)
    for v, s, e in w:
        by[v].append((s, e))
    assert all(a[1] <= b[0] for s in by.values() for a, b in zip(s, s[1:]))
    R = score(as_sets([plant(rng, job, pools, "answer", .15, 1, 0, 0) for _ in range(40)], [job] * 40), .15)[2]
    assert all(.9 < r < 1.1 for r in R), R
    R = score(as_sets([plant(rng, job, pools, "answer", .15, 1, .5, 0) for _ in range(40)], [job] * 40), .15)[2]
    assert R[1] > 2, R
    print("tests passed", [round(r, 2) for r in R])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    test() if a.test else main(a.root, a.procs)
