"""Recognise a sperm whale again by the spacing of the pulses in its clicks, and ask whose earlier pace foretells its pace. See plan.md.

    python3 who.py table out.csv FOLDER [...]         FOLDER from pull.py. One row per whale: the peaks of its mean cepstrum
    python3 who.py score NAME [...]                   NAME: 2022, 2023, 2024 (to 2025). Several are taken together"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
PACE = {"2022": ("sides-pace.csv", "aeon1"), "2023": ("pace.csv", "aeon1-nec"), "2024": ("last-pace.csv", "aeon1-nec"),
        # six recorders inside the Gulf of Maine, see inside-plan.md
        "georges2022": ("inner-pace.csv", "aeon2"), "georges2023": ("sides-pace.csv", "aeon2-ecs"), "georges2024": ("inner-pace.csv", "aeon2-ecs"),
        "jordan2023": ("inner-pace.csv", "aeon4-job"), "wilkinson2024": ("inner-pace.csv", "aeon5-wib"), "basin2023": ("inner-pace.csv", "aeon3-geb")}
LOW, HIGH = 4.3, 9.0                 # ms. Below it single peaks do not repeat from one recording to the next
STRONG, LEAD = 12.0, 2.0             # height of the best peak over the scatter, and over the next best
SAME, OTHER = 0.1, 0.3               # ms: less apart is one whale, more apart are two
TRACE = 4.0, 0.15, 0.12              # two whales only if neither shows a peak of this height, or of this share of its best, within 0.12 ms of the other's
USUAL = 180.0                        # hours on either side for the usual pace
EARLIER = 0.2, 1.5                   # hours


def table(out, folders):
    from scipy.ndimage import median_filter
    from scipy.signal import find_peaks

    import length
    q = length.LAG[length.KEEP] * 1e3
    slow, flat = int(1.2 / (q[1] - q[0])) | 1, (q > 7) & (q < 11)
    with open(out, "w") as f:
        f.write("recording,whale,clicks,peaks\n")
        for path in sorted(p for w in folders for p in Path(w).glob("*.npz") if ".part" not in p.name):
            with np.load(path) as z:
                for k in sorted(x for x in z.files if x[0] == "w"):
                    c = z[k] / np.median(z[k][..., q > 5], axis=-1, keepdims=True)
                    m = c.mean((0, 1))
                    m = m - median_filter(m, slow)
                    s = 1.48 * np.median(abs(m[flat] - np.median(m[flat])))
                    if not s > 0:
                        continue
                    i, a = find_peaks(m / s, prominence=3)
                    ok = (q[i] > 4) & (q[i] < 9.3)
                    top = sorted(zip(a["prominences"][ok], q[i][ok]), reverse=True)
                    f.write(f"{path.stem},{k[1:]},{int(z['n' + k[1:]])},{' '.join(f'{x:.3f}/{p:.1f}' for p, x in top)}\n")


def load(name):
    P = {}
    for r in csv.DictReader(open(HERE / f"{name}-peaks.csv")):
        P[r["recording"], r["whale"]] = np.array([[float(v) for v in x.split("/")] for x in r["peaks"].split()]).reshape(-1, 2)
    rows = [r for r in csv.DictReader(open(HERE.parent / "aeon" / PACE[name][0])) if r["station_day"][:-8] == PACE[name][1]]
    out = dict(rec=np.array([r["recording"] for r in rows]), t=np.array([float(r["hour"]) for r in rows]), pace=np.log([float(r["pace"]) for r in rows]),
               bearing=np.array([float(r["bearing"]) for r in rows]), peaks=[P.get((r["recording"], r["whale"]), np.zeros((0, 2))) for r in rows])
    near = abs(out["t"][:, None] - out["t"]) < USUAL
    out["z"] = out["pace"] - near @ out["pace"] / near.sum(1)
    best = np.full((len(rows), 2), np.nan)
    for n, p in enumerate(out["peaks"]):
        p = p[(p[:, 0] > LOW) & (p[:, 0] < HIGH)]
        if len(p) and p[0, 1] >= STRONG and (len(p) < 2 or p[0, 1] >= LEAD * p[1, 1]):
            best[n] = p[0]
    out["best"], out["week"] = best, np.array([f"{name} {int(t // 168)}" for t in out["t"]])
    return out


def shows(p, best, x):
    return bool(((abs(p[:, 0] - x) < TRACE[2]) & (p[:, 1] >= max(TRACE[0], TRACE[1] * best))).any())


def relate(d, hours=72):
    """Pairs of whales with a clear spacing: later, earlier, hours between, one recording, and 1 for the same whale, -1 for two whales, 0 for neither"""
    k = np.flatnonzero(np.isfinite(d["best"][:, 0]))
    i, j = (k[x] for x in np.triu_indices(len(k), 1))
    i, j = np.where(d["t"][i] >= d["t"][j], i, j), np.where(d["t"][i] >= d["t"][j], j, i)
    m = d["t"][i] - d["t"][j] < hours
    i, j = i[m], j[m]
    gap = abs(d["best"][i, 0] - d["best"][j, 0])
    kind = np.where(gap < SAME, 1, 0)
    for n in np.flatnonzero(gap > OTHER):
        a, b = i[n], j[n]
        if not shows(d["peaks"][a], *d["best"][a, ::-1][:1], d["best"][b, 0]) and not shows(d["peaks"][b], *d["best"][b, ::-1][:1], d["best"][a, 0]):
            kind[n] = -1
    return i, j, d["t"][i] - d["t"][j], d["rec"][i] == d["rec"][j], kind


def targets(d, rel=None, window=EARLIER):
    """One row per whale: week, its pace, the mean earlier pace of itself and of other whales, and of other whales in the same recording"""
    i, j, dt, one, kind = rel or relate(d)
    z, out = d["z"], []
    early = ~one & (dt > window[0]) & (dt < window[1])
    for x in np.unique(np.r_[i, j]):
        own, oth = z[j[(i == x) & early & (kind == 1)]], z[j[(i == x) & early & (kind == -1)]]
        now = z[np.r_[j[(i == x) & one & (kind == -1)], i[(j == x) & one & (kind == -1)]]]
        out.append((x, z[x], *(v.mean() if len(v) else np.nan for v in (own, oth, now))))
    return np.array(out)


def fit(y, X, week, reps=4000):
    """Least squares without a constant, every whale once, whole weeks drawn"""
    g = np.unique(week, return_inverse=True)[1]
    k = g.max() + 1
    A, B = np.zeros((k, X.shape[1], X.shape[1])), np.zeros((k, X.shape[1]))
    np.add.at(A, g, X[:, :, None] * X[:, None])
    np.add.at(B, g, X * y[:, None])
    r = np.random.default_rng(0).integers(k, size=(reps, k))
    b = np.array([np.linalg.lstsq(A[s].sum(0), B[s].sum(0), rcond=None)[0] for s in r])
    return np.linalg.solve(A.sum(0), B.sum(0)), np.percentile(b, [2.5, 97.5], 0), b, k


def text(v, q):
    return f"{v:+.2f} ({q[0]:+.2f} to {q[1]:+.2f})"


def share(kind, m, week, reps=4000):
    """Share of pairs with one spacing, whole weeks drawn"""
    g = np.unique(week, return_inverse=True)[1]
    n, s = np.bincount(g[m], minlength=g.max() + 1), np.bincount(g[m], kind[m] == 1, g.max() + 1)
    r = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    return s.sum() / n.sum(), s[r].sum(1) / np.maximum(n[r].sum(1), 1), n.sum()


def score(names):
    D = [load(n) for n in names]
    R = [relate(d) for d in D]
    print(" and ".join(names), f"{sum(len(d['t']) for d in D)} whales, {np.mean(np.concatenate([np.isfinite(d['best'][:, 0]) for d in D])):.0%} with a clear spacing")
    dt, one, kind = (np.concatenate([r[k] for r in R]) for k in (2, 3, 4))
    week = np.concatenate([d["week"][r[0]] for d, r in zip(D, R)])
    apart = np.concatenate([abs((d["bearing"][r[0]] - d["bearing"][r[1]] + 180) % 360 - 180) for d, r in zip(D, R)])
    print("  pairs with one spacing")
    first = None
    for lab, m in (("one recording, surely two whales", one & (apart > 12)), ("12 to 90 minutes apart", ~one & (dt > .2) & (dt < 1.5)), ("1.5 to 3 hours", (dt > 1.5) & (dt < 3)),
                   ("3 to 6 hours", (dt > 3) & (dt < 6)), ("6 to 12 hours", (dt > 6) & (dt < 12)), ("1 to 3 days", dt > 24)):
        v, b, n = share(kind, m, week)
        print(f"    {lab:34s} {v:.1%} ({np.percentile(b, 2.5):.1%} to {np.percentile(b, 97.5):.1%}) of {n}")
        first = b if first is None else first
        if lab.startswith("12"):
            print(f"      more than in one recording: {v - share(kind, one & (apart > 12), week)[0]:+.1%} ({np.percentile(b - first, 2.5):+.1%} to {np.percentile(b - first, 97.5):+.1%})")
    T = [targets(d, r) for d, r in zip(D, R)]
    week = np.concatenate([d["week"][t[:, 0].astype(int)] for d, t in zip(D, T)])
    T = np.concatenate(T)
    print("  pace of a whale from pace heard 12 to 90 minutes earlier, 1 would be a perfect forecast")
    for lab, c in (("its own", [2]), ("another whale's", [3]), ("own and another's together", [2, 3]), ("another's in the same recording", [4]), ("own, and another's in the same recording", [2, 4])):
        m = np.isfinite(T[:, c]).all(1)
        if m.sum() < 20:
            print(f"    {lab:42s} {m.sum()} whales")
            continue
        v, q, b, k = fit(T[m, 1], T[m][:, c], week[m])
        print(f"    {lab:42s} " + ", ".join(text(x, y) for x, y in zip(v, q.T)) + (f", own less other's {text(v[0] - v[1], np.percentile(b[:, 0] - b[:, 1], [2.5, 97.5]))}" if len(c) > 1 else "")
              + f"  {m.sum()} whales, {k} weeks")


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3:])
    else:
        score(sys.argv[2:])
