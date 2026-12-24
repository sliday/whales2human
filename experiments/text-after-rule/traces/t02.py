"""Plan 2: change one rule of the published programs at a time. Usage: t02.py EXPERIMENTS_FOLDER CLICKS S06_DIR
CLICKS is clall.txt with the clicks of sw16_134ad under the name sw16_134a, as the page asks."""
import glob, re, sys, types
import numpy as np
import pandas as pd

E = sys.argv[1]
STEP, GAZE = (open(f"{E}/{k}/score.py").read() for k in ("scan-step", "scan-or-gaze"))
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[2], sep=" ", usecols=["tag", "sss"]).groupby("tag")}
FILES = sorted(glob.glob(sys.argv[3] + "/sw*prh*.mat"))
NOSE = {}
S, G = "step", "gaze"
RULES = {
    "gap counts if any part of it is near": (S, "j = np.searchsorted(odd, s - 20), np.searchsorted(odd, s + WIN + 20)",
        "j = (0, int(((ends > s - 20) & (odd < s + WIN + 20)).any() or s - 20 < t[0] or s + WIN + 20 > t[-1]))"),
    "bottom part 300 s from first to last": (S, "if len(deep) < 300:", "if deep[-1] - deep[0] < 300:"),
    "tags with 40 search windows, not 20": (G, "if len(w) < 20:", "if len(w) < 40:"),
    "0.3 to 5 m/s for the window only": (G, "min(v) > .3 and max(v) < 5", ".3 < v[0] < 5"),
    "smoothing of order 4, not 2": (S, "sg.butter(2, .08", "sg.butter(4, .08"),
}


def run(label, names):
    step, gaze = STEP, GAZE
    for n in names:
        where, a, b = RULES[n]
        if where == S:
            assert a in step, n; step = step.replace(a, b)
        else:
            assert a in gaze, n; gaze = gaze.replace(a, b)
    step = step.replace("    odd = t[:-1][(gap < .25) | (gap > 4)]", "    ends = t[1:][(gap < .25) | (gap > 4)]\n    odd = t[:-1][(gap < .25) | (gap > 4)]")
    s = types.ModuleType("s"); exec(step, s.__dict__)
    order = 4 if "smoothing of order 4, not 2" in names else 2
    raw = s.nose
    s.nose = lambda path: NOSE.setdefault((path, order), None) or NOSE.__setitem__((path, order), raw(path)) or NOSE[path, order]
    body = "\n".join(l for l in gaze.split("\n") if not l.startswith(("spec", "s = importlib")))
    g = {"__name__": "published", "__file__": E, "s": s}; exec(body, g)
    D, search = {}, 0
    for f in FILES:
        t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t not in clicks or t in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
            continue
        with np.errstate(invalid="ignore"):
            w = g["table"](f, clicks[t])
        if w is None or not len(w):
            continue
        k = [d for d in np.unique(w[:, 0]) if (w[:, 0] == d).sum() >= 4]
        w = w[np.isin(w[:, 0], k)]
        if len(w) >= 25:
            D[t] = w
    if "0.3 to 5 m/s for the window only" in names:  # the halves need a logarithm for the trust
        T = {t: w[np.isfinite(w[:, 7:9]).all(1)] for t, w in D.items()}
    else:
        T = D
    r = g["trust"](T)
    m, q, B = g["test"](D)
    print(f"{label:42s} tags {len(D):2d} dates {len({t[:-1] for t in D}):2d} windows {sum(map(len, D.values())):4d} trust {r:.3f} "
          f"slope {m[1] / r:+.4f} ({q[0, 1] / r:+.3f} to {q[1, 1] / r:+.3f}) {g['verdict'](q[0, 1] / r, q[1, 1] / r)}", flush=True)


NAMES = list(RULES)
run("published program", [])
for n in NAMES:
    run(n, [n])
run("all of these", NAMES)
