"""The wearers' own 1+1+3 once more, after a comment by @AnvarBakiyev on #1895. After the score, on the same tags.

  own.py INPUTS         INPUTS holds retagged.csv and S06/ as in README.md. Prints totals only
"""
import csv, glob, os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.io import loadmat

HERE, SLOW = os.path.dirname(os.path.abspath(__file__)), .925              # SLOW as in dives.py
rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8-sig")))
name = lambda t: "sw" + t[5:]


def movement(job):
    """Depth and pitch (degrees) ten times a second."""
    folder, tag = job
    m = loadmat(glob.glob(f"{folder}/S06/sw??_{tag[2:]}prh*.mat")[0], variable_names=["p", "pitch", "fs"])
    fs, p, q = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float), np.degrees(m["pitch"].ravel().astype(float))
    i = np.minimum((np.arange(int(len(p) / fs * 10)) * fs / 10).astype(int), len(p) - 1)
    return tag, (p[i], q[i])


def calls(folder):
    """{tag: rows of (start, duration, speed 6 to 1 s before, pitch, depth, speed in the next 30 s, speed over the last 5, 15, 30 s, situation)}"""
    on = {name(r["tag"]): (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in rows(HERE + "/../behaviour-labels/deployments.csv")}
    sit = defaultdict(list)
    for r in rows(HERE + "/situations.csv"):
        sit[name(r["tag"])].append((float(r["start_s"]), float(r["end_s"]), r["situation"]))
    R = [r for r in rows(folder + "/retagged.csv") if r["Focal"] not in ("", "0", "0.0") and int(float(r["nClicks"])) == 5]
    day = defaultdict(list)
    for j, r in enumerate(R):
        day[r["Tag"][2:5]].append((r["Tag"], np.array([round(1000 * float(r[f"ICI{i}"])) for i in range(1, 5)]), j))
    twice = {k for v in day.values() for a, x, i in v for b, y, j in v if a < b and abs(x - y).max() <= 1 for k in (i, j)}   # credited to two wearers, gaps within 1 ms: left out on both
    R = [r for j, r in enumerate(R) if j not in twice and r["decision_tree_coda_type"] == "1+1+3" and r["Tag"] in on]
    with ProcessPoolExecutor(8) as pool:
        M = dict(pool.map(movement, [(folder, t) for t in sorted({r["Tag"] for r in R})]))
    D = defaultdict(list)
    for r in R:
        t, s, d = r["Tag"], float(r["TsTo"]), float(r["Duration"])
        if on[t][0] + 60 <= s and s + d + 30 <= on[t][1]:
            (p, q), i, e = M[t], round(s * 10), round((s + d) * 10)
            back = lambda k: (p[i] - p[i - k * 10]) / k
            D[t].append((s, d, (p[i - 10] - p[i - 60]) / 5, np.nanmean(q[i - 50:i]), p[i], (p[e + 300] - p[e]) / 30, back(5), back(15), back(30), next((w for a, b, w in sit[t] if a <= s < b), "none")))
    return {t: sorted(v) for t, v in D.items()}


def main():
    D = calls(sys.argv[1])
    print(f"own 1+1+3 {sum(map(len, D.values()))} on {len(D)} tags")
    print("1. rising against sinking, speed 6 to 1 s before the coda beyond 0.2 m/s")
    for text, use in (("all", lambda x: True), ("without deep dives", lambda x: not x[9].startswith("deep"))):
        day = defaultdict(list)
        print(f" {text}")
        for t, v in D.items():
            down, up = [x[1] for x in v if x[2] > .2 and use(x)], [x[1] for x in v if x[2] < -.2 and use(x)]
            if min(len(down), len(up)) >= 3:
                g = np.mean(np.log(up)) - np.mean(np.log(down))
                day[t[2:5]].append(g)
                print(f"  {t}: sinking {np.exp(np.mean(np.log(down))):.2f} s ({len(down)}), rising {np.exp(np.mean(np.log(up))):.2f} s ({len(up)}), {np.exp(g) - 1:+.0%}")
        z = [np.mean(x) for x in day.values()]
        print(f"  mean of {len(z)} dates {np.exp(np.mean(z)) - 1:+.0%}, longer while rising on {sum(x > 0 for x in z)}")
    print("2. swimming down head first: 0.5 m/s or more, pitch -20 degrees or lower")
    for who in ("sw061b", "all tags"):
        for s in ("deep_descent", "sinking_shallow"):
            v = [x for t, w in D.items() if who in (t, "all tags") for x in w if x[2] >= .5 and x[3] <= -20 and x[9] == s]
            print(f"  {who}, {s}: {len(v)} codas, {SLOW} s or longer {sum(x[1] >= SLOW for x in v)}, speed {min(x[2] for x in v):.2f} to {max(x[2] for x in v):.2f} m/s, pitch {min(x[3] for x in v):.0f} to {max(x[3] for x in v):.0f}")
    v = [x for x in D["sw061b"] if x[2] >= .5 and x[3] <= -20 and x[9] == "sinking_shallow"]
    print("  sw061b, sinking_shallow, by pitch:", ", ".join(f"{a} to {b}: {sum(x[1] >= SLOW for x in v if a <= x[3] < b)} of {sum(a <= x[3] < b for x in v)} slow" for a, b in ((-50, -40), (-40, -30), (-30, -19))))
    talks = [i for i, x in enumerate(v) if not i or x[0] - v[i - 1][0] > 600]
    print(f"  they lie in {len(talks)} stretches parted by ten minutes or more:", ", ".join(str(b - a) for a, b in zip(talks, talks[1:] + [len(v)])))
    print("3. vertical speed in the next 30 s, decisions 30 s apart")
    Q, n = [], defaultdict(int)
    for t, v in D.items():
        last = -1e9
        for x in v:
            if x[0] - last >= 30:
                Q.append((t[2:5], *x[:9]))
                n[t[2:5]] += 1
                last = x[0] + x[1]
    Q = [q for q in Q if n[q[0]] >= 5]
    e, A = np.array([q[0] for q in Q]), np.array([q[1:] for q in Q], float)
    y, dates = A[:, 5], sorted(set(e))

    def error(X):
        out = {}
        for k in dates:
            m, w = e == k, np.array([1 / n[a] for a in e[e != k]]) ** .5
            out[k] = np.abs(y[m] - X[m] @ np.linalg.lstsq(X[~m] * w[:, None], y[~m] * w, rcond=None)[0]).mean()
        return out
    base = np.column_stack([np.ones(len(A)), A[:, [6, 7, 8, 3]], np.log(np.maximum(A[:, 4], 0) + 1)])
    a, b = error(base), error(np.column_stack([base, np.log(A[:, 1])]))
    mean = lambda E: np.mean(list(E.values()))
    print(f"  {len(y)} decisions on {len(dates)} dates. Mean absolute error: movement, pitch and depth {mean(a):.4f} m/s, the same and the duration {mean(b):.4f}, better on {sum(b[k] < a[k] for k in dates)} dates. Last 15 s carried on {np.mean([np.abs(y - A[:, 7])[e == k].mean() for k in dates]):.4f}")


if __name__ == "__main__":
    main()
