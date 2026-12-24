"""Would T-286's movement test notice a listener that nods? (plan.md)

python3 -I experiments/nod-control/score.py ZIP [--procs 8] [--samples 200]
ZIP is ami_public_manual_1.6.2.zip. Standard library only.
"""
import argparse, bisect, collections, hashlib, math, multiprocessing as mp, random, re
import statistics as st, sys, zipfile
import xml.etree.ElementTree as ET

SHA = "b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
SIZES, WHALE_BEFORE = (234, 82, 42, 33), 0.361
SILENT = {"no_comm_head", "off_camera"}
P = {}   # (meeting, person) -> dict(calls=[(start, end)], moves=[start], blind=[(start, end)], end=float)


def load(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
        sys.exit("unexpected input")
    z = zipfile.ZipFile(path)
    heads = [n for n in z.namelist() if n.startswith("headGesture/") and n.endswith(".xml")]
    meetings = sorted({n.split("/")[1].split(".")[0] for n in heads})
    for m in meetings:
        for n in z.namelist():
            f = re.fullmatch(rf"words/{m}\.(\w)\.words\.xml", n)
            if not f:
                continue
            words = []
            for w in ET.fromstring(z.read(n)):
                if w.tag == "w" and w.get("punc") != "true" and w.get("starttime") and w.get("endtime"):
                    words.append((float(w.get("starttime")), float(w.get("endtime"))))
            calls = []
            for a, b in sorted(words):
                if calls and a - calls[-1][1] < 0.5:
                    calls[-1][1] = max(b, calls[-1][1])
                else:
                    calls.append([a, b])
            P[m, f[1]] = dict(calls=[tuple(c) for c in calls], moves=None)
    for n in heads:
        m, who = n.split("/")[1].split(".")[:2]
        if (m, who) not in P:
            continue
        moves, seen, blind = [], [], []
        for h in ET.fromstring(z.read(n)):
            if h.get("starttime") is None or h.get("endtime") is None:
                continue
            a, b, kind = float(h.get("starttime")), float(h.get("endtime")), h.get("type")
            seen.append((a, b))
            if kind == "off_camera":
                blind.append((a, b))
            elif kind not in SILENT:
                moves.append(a)
        if seen:
            P[m, who].update(moves=sorted(moves), blind=sorted(blind), lo=min(a for a, _ in seen), end=max(b for _, b in seen))


def between(xs, a, b):
    """how many x with a < x <= b"""
    return bisect.bisect_right(xs, b) - bisect.bisect_right(xs, a)


def usable(q, a, b):
    return a >= q["lo"] and b <= q["end"] and not any(x < b and y > a for x, y in q["blind"])


def spaced(calls, q):
    out, last = [], -1e9
    for s, e in calls:
        if s - 2.1 >= last + 2.0 and usable(q, s - 12.1, e + 2):
            out.append((s, e))
            last = e
    return out


def others(m, who):
    return sorted(c for (n, w), q in P.items() if n == m and w != who for c in q["calls"])


def pair(moves, s, e):
    return between(moves, s - 2.1, s - .1) > 0, between(moves, e, e + 2) > 0


def features(moves, ends, t):
    return [1.0, math.log1p(between(moves, t - 10, t)), math.log1p(between(moves, t - 2, t)), math.log1p(between(ends, t - 30, t))]


def solve(A, b):
    n, M = len(b), [r[:] + [y] for r, y in zip(A, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def logistic(rows):
    """ridge 1 on standardized slopes, free intercept. rows: (features, y)"""
    k = len(rows[0][0])
    mean = [0.0] + [st.fmean(x[j] for x, _ in rows) for j in range(1, k)]
    sd = [1.0] + [st.pstdev([x[j] for x, _ in rows]) or 1.0 for j in range(1, k)]
    Z = [([(v - m) / s for v, m, s in zip(x, mean, sd)], y) for x, y in rows]
    b = [0.0] * k
    for _ in range(30):
        g = [0.0] + [-v for v in b[1:]]
        H = [[float(i == j and i > 0) for j in range(k)] for i in range(k)]
        for x, y in Z:
            p = 1 / (1 + math.exp(-max(-30, min(30, sum(u * v for u, v in zip(b, x))))))
            for i in range(k):
                g[i] += (y - p) * x[i]
                for j in range(k):
                    H[i][j] += p * (1 - p) * x[i] * x[j]
        step = solve(H, g)
        b = [u + v for u, v in zip(b, step)]
        if max(map(abs, step)) < 1e-8:
            break
    return lambda x: 1 / (1 + math.exp(-max(-30, min(30, sum(u * (v - m) / s for u, v, m, s in zip(b, x, mean, sd))))))


def gains(cases):
    """Brier gain of "a call has just ended" per group, each left out once"""
    out = {}
    for g in {c["g"] for c in cases}:
        train, test = [c for c in cases if c["g"] != g], [c for c in cases if c["g"] == g]
        full = logistic([(c["f0"] + [0.0], c["y0"]) for c in train] + [(c["f1"] + [1.0], c["y1"]) for c in train])
        base = logistic([(c["f0"], c["y0"]) for c in train] + [(c["f1"], c["y1"]) for c in train])
        out[g] = st.fmean([(base(c["f0"]) - c["y0"]) ** 2 - (full(c["f0"] + [0.0]) - c["y0"]) ** 2 for c in test]
                          + [(base(c["f1"]) - c["y1"]) ** 2 - (full(c["f1"] + [1.0]) - c["y1"]) ** 2 for c in test])
    return out


def sample(args):
    seed, strangers, noise = args
    rng = random.Random(seed)
    groups = collections.defaultdict(list)
    for (m, w), q in sorted(P.items()):
        if q["moves"] is not None:
            groups[m[:6]].append((m, w))
    picked = rng.sample(sorted(groups), 4)
    cases, tags, own = [], [], []
    for g, size in zip(picked, SIZES):
        people, left = groups[g][:], size
        rng.shuffle(people)
        for m, w in people:
            if left <= 0:
                break
            q = P[m, w]
            source = rng.choice([n for n, _ in P if n[:6] != g]) if strangers else m
            calls = others(source, w if not strangers else "")
            good = spaced(calls, q)
            if len(good) < 5:
                continue
            i = rng.randrange(max(1, len(good) - left + 1))
            good = good[i:i + left]
            left -= len(good)
            moves = q["moves"]
            if noise:
                before = noise_level(q)
                rate = -math.log((1 - WHALE_BEFORE) / (1 - before)) / 2 if before < WHALE_BEFORE else 0.0
                extra, t = [], q["lo"]
                while rate:
                    t += rng.expovariate(rate)
                    if t > q["end"]:
                        break
                    extra.append(t)
                moves = sorted(moves + extra)
            ends = sorted(e for _, e in calls)
            for s, e in good:
                y0, y1 = pair(moves, s, e)
                cases.append(dict(g=g, y0=y0, y1=y1, rec=(m, w, int(s // 300)), f0=features(moves, [x for x in ends if x != e], s - 2.1),
                                  f1=features(moves, [x for x in ends if x != e], e)))
            tags.append((q, moves, good))
            own += [b - a for a, b in (pair(moves, s, e) for s, e in spaced(q["calls"], q))]
    D = st.fmean(c["y1"] - c["y0"] for c in cases)
    rec = collections.defaultdict(list)
    for c in cases:
        rec[c["rec"]].append(c["y1"] - c["y0"])
    v, boot = list(rec.values()), []
    for _ in range(500):
        p = rng.choices(v, k=len(v))
        boot.append(sum(map(sum, p)) / sum(map(len, p)))
    lo = sorted(boot)[12]
    high = 0
    for _ in range(199):
        d = []
        for q, moves, good in tags:
            u, span = rng.uniform(60, 600) * rng.choice((-1, 1)), q["end"] - q["lo"]
            for s, e in good:
                a = q["lo"] + (s - q["lo"] + u) % span
                if usable(q, a - 2.1, a + e - s + 2):
                    y0, y1 = pair(moves, a, a + e - s)
                    d.append(y1 - y0)
        high += bool(d) and st.fmean(d) >= D
    G = gains(cases)
    big = max(G, key=lambda g: sum(c["g"] == g for c in cases))
    H = gains([c for c in cases if c["g"] != big])
    ownD = st.fmean(own) if own else 0.0
    yes = (st.fmean(G.values()) > 0 and sum(x > 0 for x in G.values()) >= 3 and D > 0 and lo > 0
           and (1 + high) / 200 <= .05 and sum(x > 0 for x in H.values()) >= 2 and ownD < D)
    return dict(yes=yes, D=D, before=st.fmean(c["y0"] for c in cases), after=st.fmean(c["y1"] for c in cases), n=len(cases),
                gain=st.fmean(G.values()), g3=st.fmean(G.values()) > 0 and sum(x > 0 for x in G.values()) >= 3,
                d=D > 0 and lo > 0, p=(1 + high) / 200 <= .05, rest=sum(x > 0 for x in H.values()) >= 2, own=ownD < D, ownD=ownD)


def noise_level(q, memo={}):
    """share of 2 s windows with a movement, over the whole record"""
    k = id(q)
    if k not in memo:
        t = [q["lo"] + 2 * i for i in range(int((q["end"] - q["lo"]) / 2))]
        t = [x for x in t if usable(q, x, x + 2)]
        memo[k] = sum(between(q["moves"], x, x + 2) > 0 for x in t) / max(1, len(t))
    return memo[k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--samples", type=int, default=200)
    a = ap.parse_args()
    load(a.zip)
    who = [k for k, q in P.items() if q["moves"] is not None]
    print(f"{len(who)} listeners, {len({m for m, _ in who})} meetings, {len({m[:6] for m, _ in who})} groups, "
          f"{sum(len(P[k]['moves']) for k in who)} movements")
    where = collections.Counter()
    for m, w in who:
        calls = others(m, w)
        starts = [s for s, _ in calls]
        for x in P[m, w]["moves"]:
            c = calls[:bisect.bisect_right(starts, x)][-40:]
            where["during another's call" if any(e >= x for _, e in c) else "within 2 s after one" if any(e >= x - 2 for _, e in c) else "neither"] += 1
    print("movements: " + ", ".join(f"{k} {v / sum(where.values()):.0%}" for k, v in where.most_common()))
    share = {}
    with mp.get_context("fork").Pool(a.procs) as pool:
        for noise in (True, False):
            for strangers in (False, True):
                r = pool.map(sample, [(f"{noise}{strangers}{i}", strangers, noise) for i in range(a.samples)], 2)
                share[noise, strangers] = st.fmean(x["yes"] for x in r)
                D = sorted(x["D"] for x in r)
                print(f"{'whale-like noise' if noise else 'no noise'}, {'strangers' if strangers else 'people who listen'}: yes in "
                      f"{share[noise, strangers]:.1%}; before {st.fmean(x['before'] for x in r):.3f}, after {st.fmean(x['after'] for x in r):.3f}, "
                      f"D {st.fmean(D):+.3f} ({D[int(.025 * len(D))]:+.3f} to {D[int(.975 * len(D))]:+.3f}), own calls {st.fmean(x['ownD'] for x in r):+.3f}, "
                      f"calls {st.fmean(x['n'] for x in r):.0f}, gain {st.fmean(x['gain'] for x in r):+.5f}")
                print("   parts passed: " + ", ".join(f"{n} {st.fmean(x[k] for x in r):.0%}" for n, k in (("gain", "g3"), ("D and interval", "d"),
                      ("chance", "p"), ("without the largest", "rest"), ("own calls smaller", "own"))))
    y, s = share[True, False], share[True, True]
    print("VERDICT:", "blind" if y < .5 else "notices listeners" if y >= .8 and s <= .1 else "unreliable")


if __name__ == "__main__":
    main()
