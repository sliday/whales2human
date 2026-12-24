"""How many whales that follow another down would step.py notice, and how well would it know the moment? See plan.md.

    python3 plant.py clicks tracks.pkl WORK planted.csv      the clicks of a real whale on its way down, with their echoes, are laid into another file with a whale
                                                             on its way down, turned to a new bearing, 0 to 3 minutes behind. Then the whales are searched again
    python3 plant.py power descents.csv.gz planted.csv       followers with these faults are added to the table and the score is taken"""
import csv
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
import lander  # noqa: E402
import step as S  # noqa: E402

MANY, BEHIND = 600, 180.0
G = {}


def start(tracks, work):
    x = pickle.load(open(tracks, "rb"))
    G.update(cal=x["cal"], depth=x["depth"], work=Path(work) / "clicks", all=[(k, w, S.descent(w)) for k in sorted(x["files"]) for w in x["files"][k][0]])
    G["all"] = [q for q in G["all"] if q[2] is not None]


def clicks(k):
    with np.load(next(p for p in (G["work"] / (k + e) for e in (".npz", "")) if p.exists()) if not k.endswith(".flac") else G["work"] / (k[:-5] + ".npz")) as z:
        return z["d"].astype(float)


def one(a):
    host, guest, lag, turn = a
    k, _, h = G["all"][host]
    o, w, g = G["all"][guest]
    d, c = clicks(k), clicks(o)
    t = c[:, 0]
    c = c[np.isin(t.round(3), w["t"].round(3)) | np.isin(t.round(2), (w["t"] + w["lag"]).round(2))]
    want = h[0] + lag
    c[:, 0] += want - g[0]
    c = c[(c[:, 0] > 0) & (c[:, 0] < d[-1, 0])]
    up, T = G["cal"]["up"] / np.linalg.norm(G["cal"]["up"]), G["cal"]["T"]
    x = np.array([[0, -up[2], up[1]], [up[2], 0, -up[0]], [-up[1], up[0], 0]])
    R = np.eye(3) + np.sin(np.radians(turn)) * x + (1 - np.cos(np.radians(turn))) * x @ x
    c[:, 2:5] = c[:, 2:5] @ T.T @ R.T @ np.linalg.inv(T).T
    d = np.concatenate([d, c])
    d = d[np.argsort(d[:, 0], kind="stable")]
    d = d[np.r_[True, np.diff(d[:, 0]) > 0.004]]
    found = [S.descent(v) for v in lander.whales(d.astype("f4"), G["cal"], G["depth"])[0]]
    off = [f[0] - want for f in found if f is not None and min(abs((f[7] - g[7] - s * turn + 180) % 360 - 180) for s in (1, -1)) < 8]
    return min(off, key=abs) if off else np.nan


if __name__ == "__main__":
    if sys.argv[1] == "clicks":
        start(*sys.argv[2:4])
        rng, jobs = np.random.default_rng(1), []
        while len(jobs) < MANY:
            h, g = rng.integers(len(G["all"]), size=2)
            if G["all"][h][0] != G["all"][g][0]:
                jobs.append((h, g, rng.uniform(0, BEHIND), rng.uniform(30, 330)))
        with Pool(4, start, sys.argv[2:4]) as p:
            r = p.map(one, jobs, chunksize=5)
        with open(sys.argv[4], "w") as f:
            f.write("behind,off\n" + "".join(f"{j[2]:.1f},{v:.1f}\n" for j, v in zip(jobs, r)))
        r = np.array(r)
        print(f"  {MANY} followers planted, {np.isfinite(r).mean():.0%} noticed. Moment off by {np.nanmedian(abs(r)):.0f} s in the middle, more than a minute in {np.mean(abs(r[np.isfinite(r)]) > 60):.0%}")
    else:
        d = S.load(sys.argv[2])
        lost = np.array([[float(r["behind"]), float(r["off"])] for r in csv.DictReader(open(sys.argv[3]))])
        rng, n = np.random.default_rng(2), len(d["left"])
        i, j = S.pairs(d)
        print(f"  {n} whales on their way down, {len(i)} pairs in one file")
        for habit in (0, 0.05, 0.1, 0.15, 0.2, 0.3):
            out = []
            for k in range(200):
                # moments anew: every whale takes the moment of another whale of another day, so that nobody follows anybody
                e = {a: v.copy() for a, v in d.items()}
                q = rng.permutation(n)
                for a in ("left", "start", "end"):
                    e[a] = d[a][q]
                f = np.flatnonzero(rng.random(n) < habit)
                z = lost[rng.integers(len(lost), size=len(f))]
                f, z = f[np.isfinite(z[:, 1])], z[np.isfinite(z[:, 1])]
                new = {a: np.r_[v, v[f]] for a, v in e.items()}
                new["left"][n:] += z.sum(1)
                new["bearing"][n:] += rng.uniform(30, 330, len(f))
                p, m = S.pairs(new)
                v, c = S.excess(new, p, m, 500, k)[:2]
                out.append((v, *c))
            v = np.array(out)
            print(f"  habit {habit:.0%}: score {v[:, 0].mean():+.1f}, interval above 0 in {np.mean(v[:, 1] > 0):.0%}, upper end in the middle {np.median(v[:, 2]):+.1f}")
