"""Counts asked for by the reviews of #2374, all after the score. The planned program score.py is used unchanged.

python3 -I experiments/nod-control/review.py ZIP [--procs 8]
"""
import argparse, collections, importlib.util, multiprocessing as mp, os, random, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("posthoc", os.path.join(HERE, "posthoc.py"))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
S, P, AGREE = H.S, H.P, H.AGREE
SPACED, LEVEL, KIND, MOVES = S.spaced, S.noise_level, {}, {}


def overlaps(calls, a, b):
    return any(x < b and y > a for x, y in calls)


def kinds(path):
    z = zipfile.ZipFile(path)
    for n in z.namelist():
        if n.startswith("headGesture/") and n.endswith(".xml"):
            key = tuple(n.split("/")[1].split(".")[:2])
            KIND[key] = [(float(h.get("starttime")), h.get("type")) for h in ET.fromstring(z.read(n))
                         if h.get("starttime") and h.get("endtime") and h.get("type") not in S.SILENT]


def show(name, rows):
    """rows: per call the four windows (before, first 2 s, last 2 s, after)"""
    n = len(rows)
    print(f"    {name}: {n} calls; " + ", ".join(f"{w} {sum(r[i] for r in rows) / n:.3f}" for i, w in enumerate(("before", "first 2 s", "last 2 s", "after"))))


def split():
    """The quiet calls of posthoc.py, by whether the listener spoke in the same 4 s."""
    rows, types = collections.defaultdict(list), collections.Counter()
    neither, short = [], []
    for m, w in H.listeners():
        q, own, calls = P[m, w], P[m, w]["calls"], S.others(m, w)
        for s, e in SPACED(calls, q):
            spans = (s - 2.1, s - .1), (s, s + 2), (e - 2, e), (e, e + 2)
            hit = {k: [S.between(mv, *x) > 0 for x in spans] for k, mv in (("any", q["moves"]), ("agree", AGREE[m, w]))}
            if not overlaps(own, *spans[0]) and not overlaps(own, *spans[3]):
                neither.append(hit["any"])
            if e - s < 1.5:
                short.append(hit["agree"])
            if e - s < 4 or overlaps(calls, s - 4.1, s):
                continue
            spoke = overlaps(own, s - 4.1, s)
            for k in hit:
                rows[k, spoke].append(hit[k])
            if spoke:
                types.update(k for t, k in KIND[m, w] if s - 2.1 < t <= s - .1)
    print("calls of 4 s and more with nobody ELSE speaking in the 4 s before, by whether the listener spoke then")
    for k, name in (("any", "any movement"), ("agree", "nods of agreement")):
        print(f"  {name}")
        show("listener had just spoken", rows[k, True])
        show("listener silent too", rows[k, False])
    print("  movements in the 2 s before, listener had just spoken: " + ", ".join(f"{k} {v}" for k, v in types.most_common()))
    print("all calls, any movement, before and after only")
    show("listener silent in both windows", neither)
    print("calls under 1.5 s, nods of agreement")
    show("all", short)


def talk():
    """2 s windows with the listener silent, by whether anybody else speaks"""
    c = collections.defaultdict(lambda: [0, 0])
    few = 0
    for m, w in H.listeners():
        q, calls = P[m, w], S.others(m, w)
        few += len(SPACED(calls, q)) < 5
        t = q["lo"]
        while t + 2 <= q["end"]:
            if S.usable(q, t, t + 2) and not overlaps(q["calls"], t, t + 2):
                g = c[overlaps(calls, t, t + 2)]
                g[0] += 1
                g[1] += S.between(AGREE[m, w], t, t + 2) > 0
            t += 2
    print("2 s windows with a silent listener, share with a nod of agreement: " +
          ", ".join(f"{'another speaks' if k else 'nobody speaks'} {b / a:.3f} of {a}" for k, (a, b) in sorted(c.items(), reverse=True)))
    during = [any(a <= x <= b for a, b in S.others(m, w)) for m, w in H.listeners() for x in AGREE[m, w]]
    print(f"nods of agreement that begin while another speaks: {sum(during)} of {len(during)} ({st.fmean(during):.0%})")
    print(f"listeners with fewer than 5 usable calls, whom the program leaves out: {few}")


def planted(args):
    """The planned test with one more movement in the 2 s after a share of the calls. Noise as planned."""
    seed, strangers, share = args
    rng = random.Random("plant" + seed)

    def spaced(calls, q):
        good = SPACED(calls, q)
        if calls is not q["calls"]:
            q["moves"] = sorted(MOVES[id(q)] + [e + rng.uniform(0.001, 2) for _, e in good if rng.random() < share])
        return good
    S.spaced, S.noise_level = spaced, lambda q: LEVEL_OF[id(q)]
    return S.sample((seed, strangers, True))


def exact(args):
    """The planned test with the noise aimed at the share before a call, as the plan says, not over the whole record."""
    seed, strangers = args

    def spaced(calls, q):
        good = SPACED(calls, q)
        if calls is not q["calls"] and good:
            now["level"] = st.fmean(S.pair(q["moves"], s, e)[0] for s, e in good)
        return good
    now = {}
    S.spaced, S.noise_level = spaced, lambda q: now["level"]
    return S.sample((seed, strangers, True))


LEVEL_OF = {}


def line(name, r):
    print(f"  {name}: yes in {st.fmean(x['yes'] for x in r):.1%}; before {st.fmean(x['before'] for x in r):.3f}, after {st.fmean(x['after'] for x in r):.3f}, "
          f"D {st.fmean(x['D'] for x in r):+.3f}; interval and chance parts together {st.fmean(x['d'] and x['p'] for x in r):.1%}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--samples", type=int, default=200)
    a = ap.parse_args()
    S.load(a.zip)
    H.agree(a.zip)
    kinds(a.zip)
    split()
    talk()
    for k in H.listeners():
        MOVES[id(P[k])], LEVEL_OF[id(P[k])] = P[k]["moves"], LEVEL(P[k])
    print(f"the planned test with a movement added in the 2 s after a share of the calls, whale-like noise, {a.samples} samples")
    for strangers in (False, True):
        for share in (0, .05, .1, .15, .2, .3):
            with mp.get_context("fork").Pool(a.procs) as pool:
                line(f"{'strangers' if strangers else 'listeners'}, after {share:.0%} of calls",
                     pool.map(planted, [(f"True{strangers}{i}", strangers, share) for i in range(a.samples)], 2))
    print("the planned test with the noise aimed at the share before a call, as the plan says")
    for strangers in (False, True):
        with mp.get_context("fork").Pool(a.procs) as pool:
            line("strangers" if strangers else "listeners", pool.map(exact, [(f"True{strangers}{i}", strangers) for i in range(a.samples)], 2))


if __name__ == "__main__":
    main()
