"""Checks chosen after the score. Is it only the loss of clicks? Can one whale pass the near shift?

python3 -I experiments/kogia-alternation/posthoc.py DIR [--procs 8]
"""
import argparse, collections, glob, importlib.util, math, multiprocessing as mp, os, random, sqlite3, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(HERE, "score.py"))
S = sys.modules["score"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
DATA = {}


def shuffled(clicks, rng, block=10):
    """bearings dealt anew among the clicks of each block, times kept"""
    by = collections.defaultdict(list)
    for t, b in clicks:
        by[int(t // block)].append(b)
    for v in by.values():
        rng.shuffle(v)
    return [(t, by[int(t // block)].pop()) for t, _ in clicks]


def one(key):
    r, rng = DATA[key], random.Random("post" + key)
    c, L = r["clicks"], r["length"]
    clean = [x for x in c if not S.failed(x[1])]
    out = {"key": key, "thin": [], "one whale": []}
    for _ in range(10):       # as many clicks removed, whatever their bearing
        keep = sorted(rng.sample(range(len(c)), len(clean)))
        out["thin"].append(S.p_value(S.tracks([c[i] for i in keep]), L, False, rng, 200)[2] <= .05)
    real = S.turns(S.tracks(clean))
    null = [S.turns(S.tracks(shuffled(clean, rng))) for _ in range(200)]
    out["clean shuffled"] = real, st.fmean(null), sum(x >= real for x in null) / 200, sum(x <= real for x in null) / 200
    for _ in range(10):       # clean clicks with bearings that no longer belong to any whale
        out["one whale"].append(S.p_value(S.tracks(shuffled(clean, rng)), L, True, rng, 200)[2] <= .05)
    return out


def single(i):
    """One whale, bearing 0 or 60 degrees by a coin at each click: near and whole shift"""
    rng, t, c = random.Random(f"single{i}"), 0.0, []
    while t < 200:
        c.append((t, rng.choice((0.0, 60.0))))
        t += rng.choice(S.GAPS)
    s = S.tracks(c)
    return S.p_value(s, 200, True, rng, 200)[2] <= .05, S.p_value(s, 200, False, rng, 200)[2] <= .05


def planted(args):
    """Whales with fixed bearings, 14% of clicks thrown to +90 and 30% to -90. kind: one, answer, ignore"""
    kind, i = args
    rng, c = random.Random(f"{kind}{i}"), []

    def train():
        t, x = rng.uniform(0, 1), []
        while t < 200:
            x.append(t)
            t += rng.choice(S.GAPS)
        return x

    a = train()
    b = [] if kind == "one" else train() if kind == "ignore" else [t + rng.uniform(.05, .4) for t in a if rng.random() < .8]
    for x, true in ((a, -20.0), (b, 40.0)):
        for t in x:
            u = rng.random()
            c.append((t, 90.0 if u < .14 else -90.0 if u < .44 else true))
    c.sort()
    clean = [x for x in c if not S.failed(x[1])]
    more = []
    for d in (c, clean):
        real = S.turns(S.tracks(d))
        more.append(sum(S.turns(S.tracks(shuffled(d, rng))) >= real for _ in range(200)) / 200 <= .05)
    return S.p_value(S.tracks(c), 200, False, rng, 200)[2] <= .05, S.p_value(S.tracks(clean), 200, False, rng, 200)[2] <= .05, more[0], more[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    DATA.update(S.load(a.root)[0])
    for r in DATA.values():
        by = collections.defaultdict(list)
        for t, k in S.tracks([x for x in r["clicks"] if not S.failed(x[1])]):
            by[k].append(t)
        S.GAPS.extend(v - u for x in by.values() for u, v in zip(x, x[1:]) if v > u)
    with mp.get_context("fork").Pool(a.procs) as pool:
        res = pool.map(one, sorted(DATA, key=lambda k: -len(DATA[k]["clicks"])), 1)
        lone = pool.map(single, range(200), 4)
        plant = {k: pool.map(planted, [(k, i) for i in range(200)], 4) for k in ("one", "ignore", "answer")}
    n = len(res)
    print(f"as many clicks removed at random, whole shift: p <= .05 in {sum(st.fmean(r['thin']) for r in res):.1f} of {n} recordings (mean of 10 draws)")
    print(f"clean clicks, bearings shuffled inside 10 s: turns {sum(r['clean shuffled'][0] for r in res)} against {sum(r['clean shuffled'][1] for r in res):.0f}; "
          f"real labels give more (p <= .05) in {sum(r['clean shuffled'][2] <= .05 for r in res)}, fewer in {sum(r['clean shuffled'][3] <= .05 for r in res)} of {n}")
    print(f"near shift on those shuffled clean clicks: p <= .05 in {sum(st.fmean(r['one whale']) for r in res):.1f} of {n}")
    print(f"one whale whose bearing jumps between two values: near shift says turns in {st.fmean(x for x, _ in lone):.0%}, whole shift in {st.fmean(y for _, y in lone):.0%}")
    print("planted whales, 44% of bearings failed, share of 200 with p <= .05: published test on all clicks, on clean clicks; more turns than shuffled bearings, all, clean")
    for k, v in plant.items():
        print(f"  {dict(one='one whale alone', ignore='two that ignore each other', answer='two, one answers 80%')[k]}: " + ", ".join(f"{st.fmean(x[j] for x in v):.0%}" for j in range(4)))
    # what are the clicks at +-90?
    rows, step = [], {True: [], False: []}
    for f in glob.glob(os.path.join(a.root, "data", "*.sqlite3")):
        if "T%d" % int(os.path.basename(f)[1:-8]) in DATA:
            q = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
            rows += [(S.failed(math.degrees(b)), amp) for b, amp in q.execute("select bearing0, amplitude from Click_Detector_Clicks")]
    for r in DATA.values():
        b = [x for _, x in r["clicks"]]
        for u, v in zip(b, b[1:]):
            step[S.failed(u)].append(S.failed(v))
    print(f"median level of clicks at +-90 degrees {st.median(x for f, x in rows if f):.1f} dB, of the others {st.median(x for f, x in rows if not f):.1f} dB")
    print(f"next click also at +-90: after such a click {st.fmean(step[True]):.0%}, after another {st.fmean(step[False]):.0%}")
    near = sum(85 < abs(x) < 89.99 for r in DATA.values() for _, x in r["clicks"])
    print(f"clicks between 85 and 89.99 degrees: {near} of {sum(len(r['clicks']) for r in DATA.values())}")


if __name__ == "__main__":
    main()
