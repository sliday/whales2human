"""T-1791. Calibrate two published restart flags and a past-only ramp score."""
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "listener-map"))
import gap  # applies the published gap correction before load
import listener_map as m
import data as d

DAYS = sorted({t[:8] for t in d.ADD})
FLAGS = ("300s", "60s", "remaining")
TRIALS = ("zero", "repeated", "once", "up", "delayed")


def prepare(root):
    path = root / "clall.txt"
    m.load(root / "S06", path, root / "retag.csv")
    streams = {}
    for tag, clicks in d.clicks(path).items():
        starts = clicks[np.r_[True, np.diff(clicks) >= 120]]
        w = m.G["W"][tag]
        s = np.arange(len(w.z)) + w.t0
        i = starts.searchsorted(s, side="right")
        age = s - np.r_[-np.inf, starts][i]
        flags = np.column_stack((age <= 300, age <= 60, np.maximum(0, 1 - age / 60)))
        np.testing.assert_array_equal(flags[:, :2], m.G["cue"][tag][:, [2, 1]])

        # At most one restart in (t-delay-60, t-delay+60), since gaps >=120.
        def dose(delay):
            t = s - delay
            j = starts.searchsorted(t - 60, side="right")
            return 10 * np.maximum(0, 1 - abs(t - np.r_[starts, np.inf][j]) / 60)

        pre = np.r_[starts, np.inf][i] < s + 60
        streams[tag] = flags, dose(0), dose(10), i, pre
    return streams


def moments(streams, slide, inventory=False):
    """Weighted cross-products by day, so each omission refits the movement adjustment."""
    grams = np.zeros((len(DAYS), 12, 12))
    counts = np.zeros((len(DAYS), 6), int)
    represented = [set() for _ in DAYS]
    for b, a in permutations(sorted(d.ADD), 2):
        if b[:8] != a[:8] or a not in streams or b not in m.G["L"][2]:
            continue
        day = DAYS.index(a[:8])
        rec, w = m.G["L"][2][b], m.G["W"][a]
        k = rec["t"] + m.G["W"][b].t0 - w.t0 + slide.get(a, 0)
        idx = np.flatnonzero((k >= 330) & (k < len(w.z)))
        use = m.G["fine"][a][k[idx]] & np.isfinite(w.doing[k[idx]]).all(1)
        ix = idx[use]
        k = k[ix]
        x, once, delay, event, pre = streams[a]
        if inventory:
            on = x[k, 0] > 0
            represented[day].update((a, j) for j in event[k[on]])
            counts[day] += [len(rec["t"]), len(idx), len(k), on.sum(), x[k, 1].sum().astype(int), pre[k].sum()]
        weight = rec["w"][ix]
        mat = np.column_stack((np.ones(len(k)), w.doing[k], x[k],
                               rec["r"][ix] / weight, once[k], delay[k]))
        grams[day] += mat.T @ (weight[:, None] * mat)
    if inventory:
        print("day B-pair-rows in-range eligible 300s 60s pre distinct")
        for day, line, seen in zip(DAYS, counts, represented):
            print(day, *line, len(seen))
    return grams


def score(grams):
    # Residualize all six columns on intercept and five movement controls.
    h = grams[:6, :6] + 1e-6 * np.eye(6)
    b = np.linalg.solve(h, grams[:6, 6:])
    r = np.vstack((-b, np.eye(6)))
    g = r.T @ grams @ r
    v = np.diag(g)[:3]
    scale = np.sqrt(v + 1e-9)
    base, ramp, delayed = g[:3, 3:].T
    return np.array([base, base + 10*v, base + ramp, base - ramp, base + delayed]) / scale, scale


def wilson(n, total=200):
    p, z = n / total, 1.96
    mid = p + z*z / (2*total)
    half = z * np.sqrt((p*(1-p) + z*z / (4*total)) / total)
    lo, hi = (mid + np.array([-half, half])) / (1 + z*z / total)
    return f"{max(0., lo):.3f}..{hi:.3f}"


def report(label, grams, details):
    obs, scale = score(grams[0])
    draws = np.array([score(g)[0] for g in grams[1:]])
    ref = draws[:999, 0]
    mu, sd = ref.mean(0), ref.std(0)
    if np.any(sd == 0) or np.any(scale <= np.sqrt(1e-9)):
        raise ValueError("inconclusive: no support")
    z = (obs[0] - mu) / sd
    hits = (draws[999:] - mu) / sd
    detect = abs(hits) > 1.96
    print(label, "counts by flag:", *detect.sum(0).T.tolist())
    if not details:
        return
    for j, flag in enumerate(FLAGS):
        effect, se = (obs[0, j] - mu[j])/scale[j], sd[j]/scale[j]
        p = (1 + (abs((ref[:, j] - mu[j])/sd[j]) >= abs(z[j])).sum()) / 1000
        print(f"{flag} m={effect:.3f} se={se:.3f} interval={effect-1.96*se:.3f}..{effect+1.96*se:.3f}"
              f" z={z[j]:.3f} p={p:.3f}")
        for i, name in enumerate(TRIALS):
            n = detect[:, i, j].sum()
            wrong = ((hits[:, i, j] * (-1 if name == "up" else 1)) < -1.96).sum()
            print(name, n, wilson(n), "wrong", wrong if i else "-")
        a, b = detect[:, 1, j], detect[:, 2, j]
        print("both repeated-only once-only neither", (a & b).sum(),
              (a & ~b).sum(), (~a & b).sum(), (~a & ~b).sum())
    if "--trials" in sys.argv:
        print("seed", *(f"{f}/{t}" for f in FLAGS for t in TRIALS))
        for i, row in enumerate(hits):
            print(i, *(f"{v:.8f}" for v in row.T.flat))


def main(root):
    if not __debug__:
        raise RuntimeError("parent hash checks require assertions")
    streams = prepare(root)
    rows = [moments(streams, {}, True)]
    for group, n in [(1, 999), (2, 200)]:
        for i in range(n):
            rows.append(moments(streams, m.slide(np.random.default_rng([group, i]))))
    grams = np.array(rows)
    total = grams.sum(1)
    print("order:", *FLAGS, "|", *TRIALS)
    report("all", total, True)
    for i, day in enumerate(DAYS):
        report("omit " + day, total - grams[:, i], False)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
