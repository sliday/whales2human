"""Checks chosen after the score: is the reaction there at all, and which look would see it?

python3 -I experiments/nod-control/posthoc.py ZIP [--procs 8]
"""
import argparse, collections, importlib.util, multiprocessing as mp, os, random, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(HERE, "score.py"))
S = sys.modules["score"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
P, AGREE = S.P, {}


def agree(path):
    """starts of nods marked as a sign of agreement"""
    z = zipfile.ZipFile(path)
    for n in z.namelist():
        if n.startswith("headGesture/") and n.endswith(".xml"):
            key = tuple(n.split("/")[1].split(".")[:2])
            AGREE[key] = sorted(float(h.get("starttime")) for h in ET.fromstring(z.read(n))
                                if h.get("type") == "concord_signal" and h.get("starttime"))


def listeners():
    return [k for k, q in sorted(P.items()) if q["moves"] is not None]


def curve(kind, quiet):
    """share of windows with a movement: before, first 2 s of the call, last 2 s, after; real and strangers"""
    out = {}
    for strangers in (False, True):
        rng, n, hit, by = random.Random(5), 0, [0] * 4, collections.defaultdict(lambda: [0, [0] * 4])
        for m, w in listeners():
            q, mv = P[m, w], (AGREE[m, w] if kind == "agree" else P[m, w]["moves"])
            src = rng.choice([x for x, _ in P if x[:6] != m[:6]]) if strangers else m
            calls = S.others(src, "" if strangers else w)
            for s, e in S.spaced(calls, q):
                if e - s < 4 or quiet and any(a < s and b > s - 4.1 for a, b in calls):
                    continue
                h = [S.between(mv, *x) > 0 for x in ((s - 2.1, s - .1), (s, s + 2), (e - 2, e), (e, e + 2))]
                g = by[m[:6]]
                g[0] += 1
                for i in range(4):
                    g[1][i] += h[i]
        n = sum(g[0] for g in by.values())
        out[strangers] = n, [sum(g[1][i] for g in by.values()) / n for i in range(4)], by
    return out


def during(args):
    """One sample as in the plan: movements per second while another calls, against the same calls shifted."""
    seed, kind, strangers, noise = args
    rng = random.Random(seed)
    groups = collections.defaultdict(list)
    for k in listeners():
        groups[k[0][:6]].append(k)
    obs, null, tags = 0, [0] * 199, 0
    for g, left in zip(rng.sample(sorted(groups), 4), S.SIZES):
        people = groups[g][:]
        rng.shuffle(people)
        for m, w in people:
            if left <= 0:
                break
            q = P[m, w]
            src = rng.choice([x for x, _ in P if x[:6] != g]) if strangers else m
            good = S.spaced(S.others(src, "" if strangers else w), q)
            if len(good) < 5:
                continue
            i = rng.randrange(max(1, len(good) - left + 1))
            good = good[i:i + left]
            left -= len(good)
            mv = AGREE[m, w] if kind == "agree" else q["moves"]
            if noise:
                import math
                rate, t, extra = -math.log(1 - S.WHALE_BEFORE) / 2, q["lo"], []
                while t < q["end"]:
                    t += rng.expovariate(rate)
                    extra.append(t)
                mv = sorted(mv + extra)
            obs += sum(S.between(mv, s, e) for s, e in good)
            for j in range(199):
                u, span = rng.uniform(60, 600) * rng.choice((-1, 1)), q["end"] - q["lo"]
                for s, e in good:
                    a = q["lo"] + (s - q["lo"] + u) % span
                    null[j] += S.between(mv, a, a + e - s)
    return (1 + sum(x >= obs for x in null)) / 200 <= .05, obs / st.fmean(null) if sum(null) else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    S.load(a.zip)
    agree(a.zip)
    print("calls of 4 s and more, share of 2 s windows with a movement of the listener")
    for kind in ("any", "agree"):
        for quiet in (False, True):
            c = curve(kind, quiet)
            for strangers in (False, True):
                n, h, by = c[strangers]
                up = sum(g[1][2] > g[1][0] for g in by.values())
                print(f"  {'nods of agreement' if kind == 'agree' else 'any movement'}, {'nobody else spoke in the 4 s before' if quiet else 'all calls'}, "
                      f"{'strangers' if strangers else 'listeners'}: {n} calls; before {h[0]:.3f}, first 2 s {h[1]:.3f}, last 2 s {h[2]:.3f}, "
                      f"after {h[3]:.3f}; last 2 s above before in {up} of {len(by)} groups")
    with mp.get_context("fork").Pool(a.procs) as pool:
        print("another look: movements WHILE another calls, against the calls moved by 60 to 600 s, 391 calls, 200 samples")
        for kind in ("any", "agree"):
            for noise in (False, True):
                for strangers in (False, True):
                    r = pool.map(during, [(f"{kind}{noise}{strangers}{i}", kind, strangers, noise) for i in range(200)], 4)
                    print(f"  {'nods of agreement' if kind == 'agree' else 'any movement'}{', whale-like noise' if noise else ''}, "
                          f"{'strangers' if strangers else 'listeners'}: found in {st.fmean(x for x, _ in r):.0%}, ratio {st.median(x for _, x in r):.2f}")
        print("the planned test itself, if only nods of agreement count as movements:")
    for k in listeners():
        P[k]["moves"] = AGREE[k]
    with mp.get_context("fork").Pool(a.procs) as pool:
        for noise in (False, True):
            for strangers in (False, True):
                r = pool.map(S.sample, [(f"{noise}{strangers}{i}", strangers, noise) for i in range(200)], 2)
                print(f"  {'whale-like noise' if noise else 'no noise'}, {'strangers' if strangers else 'listeners'}: yes in "
                      f"{st.fmean(x['yes'] for x in r):.1%}, D {st.fmean(x['D'] for x in r):+.3f}, own calls {st.fmean(x['ownD'] for x in r):+.3f}")
        print("the same with nods of agreement, only calls with nobody else speaking in the 4 s before:")
    old = S.spaced
    S.spaced = lambda calls, q: [c for i, c in enumerate(old(calls, q)) if not any(x < c[0] and y > c[0] - 4.1 for x, y in calls[max(0, S.bisect.bisect_left(calls, c) - 30):S.bisect.bisect_left(calls, c)])]
    with mp.get_context("fork").Pool(a.procs) as pool:
        for noise in (False, True):
            for strangers in (False, True):
                r = pool.map(S.sample, [(f"q{noise}{strangers}{i}", strangers, noise) for i in range(200)], 2)
                print(f"  {'whale-like noise' if noise else 'no noise'}, {'strangers' if strangers else 'listeners'}: yes in {st.fmean(x['yes'] for x in r):.1%}, "
                      f"D {st.fmean(x['D'] for x in r):+.3f}, calls {st.fmean(x['n'] for x in r):.0f}")


if __name__ == "__main__":
    main()
