"""The test of plan.md with labels made from the rhythm alone, without the clock. After the score, no vote.

  rhythm.py GULF.zip CLICKS.zip
CLICKS.zip is GOM_2010-2021.zip of Frasier et al. 2025 (doi 10.5061/dryad.9zw3r22n4, CC0): the time of every click at the same recorders. Needs NumPy and h5py, a minute on eight cores.
Only deployments up to May 2017 are read. GC11 to 13, MC13 and 14 and DT12 and 13 have not been read.
"""
import hashlib, importlib.util, io, os, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import h5py
import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
sys.modules["score"] = s
spec.loader.exec_module(s)
PIN = "f23425272803921e353aedce9e3bf6407bdeae3c5c82e254298a46743d3b3d93"
LAST = {"DT": 10, "GC": 10, "MC": 12}
DAY = 288
slot = lambda day: int((np.datetime64(day) - np.datetime64("2010-01-01")).astype(int)) * DAY
END, GC10 = slot("2017-05-17"), slot("2016-07-19")
BINS = 52                                                                        # lags of 0.30 to 1.60 s, 0.025 s each
NAME = re.compile(r"/(GC|MC|DT)_ID/\w*?_(?:GC|MC|DT)_?(\d+)_?disk\w+?_Delphin_ID1\.mat$")


def clicks(job):
    """Times of the clicks labelled Pm in one file, seconds since 2010."""
    path, name = job
    with h5py.File(io.BytesIO(zipfile.ZipFile(path).read(name)), "r") as h:
        names = ["".join(chr(c) for c in h[r][()].ravel()) for r in h["mySpID"][()].ravel()]
        z = h["zID"][()].T
    t = (z[z[:, 1] == names.index("Pm") + 1, 0] - 734139) * 86400
    return t[t < END * 300]


def lags(t):
    """Slots with clicks and the number of click pairs of every slot by lag. All pairs, so that a missed click does not double the rhythm."""
    own = (t // 300).astype(np.int64)
    slots, at = np.unique(own, return_inverse=True)
    H, k = np.zeros((len(slots), BINS), np.float32), 1
    while k < len(t):
        d = t[k:] - t[:-k]
        if not (d < 1.6).any():
            break
        m = (d >= 0.3) & (d < 1.6)
        b = ((d[m] - 0.3) / 0.025).astype(int).clip(0, BINS - 1)
        H += np.bincount(at[:-k][m] * BINS + b, minlength=H.size).reshape(H.shape)
        k += 1
    return slots, H


def shape(H):
    h = H.reshape(len(H), -1, 2).sum(2)
    n = h.sum(1, keepdims=True)
    return np.log((h + 2) / (n + 2 * h.shape[1])), n[:, 0]


def around(slots, H):
    """Pairs of a slot and of the slots before and after it."""
    out = H.copy()
    for d in (-1, 1):
        i = np.searchsorted(slots, slots + d).clip(0, len(slots) - 1)
        m = slots[i] == slots + d
        out[m] += H[i[m]]
    return out


def fit(X, y, penalty=3.0):
    """Three-class ridge logistic regression, accelerated gradient steps."""
    Z, Y = np.c_[np.ones(len(X)), X], np.eye(3)[y]
    step = np.linalg.eigvalsh(Z.T @ Z / len(Z)).max() / 2
    W = V = last = np.zeros((3, Z.shape[1]))
    a = 1.0
    for _ in range(1500):
        g = (chance(V, X) - Y).T @ Z / len(Z) + penalty / len(Z) * np.c_[np.zeros(3), V[:, 1:]]
        W, b = V - g / step, (1 + np.sqrt(1 + 4 * a * a)) / 2
        V, last, a = W + (a - 1) / b * (W - last), W, b
    return W


def chance(W, X):
    q = np.c_[np.ones(len(X)), X] @ W.T
    q = np.exp(q - q.max(1, keepdims=True))
    return q / q.sum(1, keepdims=True)


def one_sided(sites, name, least=1, own=None):
    """Is the small class heard within 4 h after a slow whale and not before, or before and not after? least: small slots that make a group.
    own: slots of group visits by site. Then the episodes are parted by whether their slow clicks touch such a visit."""
    T = []
    for k, q in enumerate(sites):
        e = q.episodes(s.MIDDLE | s.LARGE)
        e = e[q.windows(e[:, 0], e[:, 1], s.SPAN)[0]]
        i = np.arange(48)
        touch = np.array([own is not None and np.any(own[k][a:b + 1] & (q.code[a:b + 1] > s.SMALL)) for a, b, _ in e], bool)
        T.append(np.c_[np.full(len(e), k), e[:, 0], q.heard[e[:, :1] - 1 - i].sum(1) >= least, q.heard[e[:, 1:2] + 1 + i].sum(1) >= least, touch])
    T = np.vstack(T)
    parts = [(name, np.ones(len(T), bool)), ("      without GC from July 2016", (T[:, 0] != 1) | (T[:, 1] < GC10)), ("      from August 2015", T[:, 1] >= slot("2015-08-01"))]
    if own is not None:
        parts = [("   slow clicks inside a visit of a group", T[:, 4] > 0), ("   slow clicks that touch no visit", T[:, 4] == 0), ("      from August 2015", (T[:, 4] == 0) & (T[:, 1] >= slot("2015-08-01")))]
    for text, m in parts:
        before, after = T[m, 2] > 0, T[m, 3] > 0
        w = np.unique(T[m, 0] * 10000 + T[m, 1] // s.WEEK, return_inverse=True)[1]
        d = np.bincount(w, after * 1.0 - before)
        far = abs(np.random.default_rng(1).choice((-1, 1), (20000, len(d))) @ d) >= abs(d.sum()) - 1e-9
        print(f"{text}: {m.sum()} episodes, only after {np.sum(after & ~before)}, only before {np.sum(before & ~after)}, p {(1 + far.sum()) / 20001:.4f}")


def visits(q):
    """Labelled slots with breaks of up to 4 h, an hour or longer, more than half small."""
    k = np.flatnonzero(q.code > 0)
    return [g for g in np.split(k, np.flatnonzero(np.diff(k) > 48) + 1) if g[-1] - g[0] >= 12 and np.mean(q.code[g] == s.SMALL) > 0.5]


def main(gulf, path):
    assert hashlib.file_digest(open(path, "rb"), "sha256").hexdigest() == PIN, "another release"
    sites, jobs = s.read(gulf), {n: [] for n in s.SITES}
    for name in zipfile.ZipFile(path).namelist():
        m = NAME.search(name)
        if m and int(m[2]) <= LAST[m[1]]:
            jobs[m[1]].append((path, name))
    data, rng = [], np.random.default_rng(1)
    with ProcessPoolExecutor(8) as pool:
        for q, n in zip(sites, s.SITES):
            t = np.sort(np.concatenate(list(pool.map(clicks, jobs[n], chunksize=8))))
            t = t[np.r_[True, np.diff(t) > 5e-4]]
            cut = np.unique(np.r_[0, np.searchsorted(t, np.arange(0, END * 300, 30 * 86400)), len(t)])
            got = list(pool.map(lags, [t[a:b] for a, b in zip(cut[:-1], cut[1:])]))
            slots, H = np.concatenate([g[0] for g in got]), np.vstack([g[1] for g in got])
            H, slots, m = around(slots, H), slots, slots < q.n
            X, pairs = shape(H[m])
            slots = slots[m]
            data.append(dict(t=t, slots=slots, X=X, pairs=pairs, hand=q.code[slots].copy(), day=(slots % DAY >= 12) & (slots % DAY < DAY - 12), new=(n == "GC") & (slots >= GC10)))
            print(f"{n}: {len(jobs[n])} files, {len(t)} clicks to 16 May 2017, {len(slots)} slots")

    def sample(ds, most=2500, new=False):
        X, y = [], []
        for d in ds:
            for j, v in enumerate((1, 2, 4)):
                i = rng.permutation(np.flatnonzero(d["day"] & (d["hand"] == v) & (d["pairs"] >= 40) & (d["new"] == new)))[:most]
                X.append(d["X"][i]), y.append(np.full(len(i), j))
        return np.vstack(X), np.concatenate(y)

    show = lambda W, X, y: "; ".join(f"by hand {n} {np.sum(y == j)}: " + "/".join(f"{np.mean(chance(W, X[y == j]).argmax(1) == k):.0%}" for k in range(3)) for j, n in enumerate(("small", "middle", "large")))
    print("\n1. Learnt from hand labels away from midnight, without GC from July 2016. Called small/middle/large:")
    for k, n in enumerate(s.SITES):
        print(f"   {n}, learnt without it: " + show(fit(*sample([d for d in data if d is not data[k]])), *sample([data[k]], 10**6)))
    W = fit(*sample(data))
    print("   GC from July 2016: " + show(W, *sample([data[1]], 10**6, True)))
    for d, n in ((data[1], "GC"), (data[2], "MC")):
        i = rng.permutation(np.flatnonzero((d["hand"] == 1) & (d["pairs"] >= 40) & ~d["new"]))[:1500]
        a, b = (np.searchsorted(d["t"], (d["slots"][i] + x) * 300.0) for x in (-1, 2))
        for keep in (0.5, 0.15):
            H = np.array([lags(x)[1].sum(0) if len(x) > 1 else np.zeros(BINS) for x in (d["t"][l:r][rng.random(r - l) < keep] for l, r in zip(a, b))])
            X, n_pairs = shape(H)
            call = chance(W, X[n_pairs >= 40]).argmax(1)
            print(f"   groups at {n} with {keep:.0%} of their clicks: called large {np.mean(call == 2):.1%}, middle {np.mean(call == 1):.1%} ({np.mean(n_pairs >= 40):.0%} have enough pairs)")

    for q, d in zip(sites, data):
        P, ok, code = chance(W, d["X"]), d["pairs"] >= 20, np.zeros(q.n, int)
        for j, (v, least) in enumerate(((1, 0.5), (2, 0.5), (4, 0.4))):
            code[d["slots"][ok & (P[:, j] > least)]] = v
        q.code = code
        q.small(code == s.SMALL)
    print("\n2. The test of the plan with these labels")
    first = np.concatenate([q.episodes()[:, 0] % DAY for q in sites])
    print(f"   {len(first)} large episodes, {np.sum(first < 12)} begin in the first hour of a UTC day, even would be {len(first) / 24:.0f}")
    s.say("   24 h before and after", s.cases(sites))
    s.say("   without GC from July 2016", s.cases(sites, keep=lambda q, e: (q is not sites[1]) | (e[:, 0] < GC10)))

    print("\n3. The first hours. A slow whale is one called middle or large")
    one_sided(sites, "   as labelled")
    F, E, pause = [], [], {(2, 12): [], (12, 25): [], (25, 49): []}
    for q in sites:
        for g in visits(q):
            slow, d = q.code[g] != s.SMALL, np.diff(g)
            if len(g) >= 8:
                F.append(slow[:3].mean()), E.append(slow[-3:].mean())
            for (lo, hi), out in pause.items():
                out += [slow[i + 1:i + 4].mean() - slow[i - 2:i + 1].mean() for i in np.flatnonzero((d >= lo) & (d < hi)) if i >= 2 and i + 4 <= len(g)]
    print(f"   visits of groups, {len(F)}: called slow in {np.mean(F):.1%} of the first three slots and {np.mean(E):.1%} of the last three")
    for (lo, hi), d in pause.items():
        print(f"      after a pause of {5 * lo} to {5 * hi - 5} min inside a visit less before it: {np.mean(d):+.3f} +- {np.std(d) / len(d) ** .5:.3f} ({len(d)})")
    own = [np.zeros(q.n, bool) for q in sites]
    for q, o in zip(sites, own):
        for g in visits(q):
            o[g] = True
            i = np.r_[g[:3], g[-3:]]
            q.code[i[q.code[i] != s.SMALL]] = 0
    one_sided(sites, "   slow labels at both ends of group visits taken away")
    print("\n4. Whose slow clicks are they? The same episodes, parted")
    one_sided(sites, "", own=own)
    one_sided(sites, "   a group is six small slots or more within the 4 h", least=6)


if __name__ == "__main__":
    main(*sys.argv[1:3])
