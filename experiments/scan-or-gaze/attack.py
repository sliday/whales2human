"""After the score: attempts to break it. Usage: attack.py clall_dominica.txt S06_DIR S06_NEW_DIR"""
import pathlib
import sys

import numpy as np

src = pathlib.Path(__file__).with_name("score.py").read_text()


def world(steep=20, win=None, step=None):
    t = src.replace("np.radians(20)", f"np.radians({steep})")
    g = {"__name__": "x", "__file__": str(pathlib.Path(__file__).with_name("score.py"))}
    exec(compile(t, "score.py", "exec"), g)
    return g


def data(g, least=25):
    if not hasattr(data, "clicks"):
        data.clicks = {k: np.sort(v.sss.values) for k, v in g["pd"].read_csv(sys.argv[1], sep=" ").groupby("tag")}
    D = {}
    for f in sorted(g["glob"].glob(sys.argv[2] + "/sw*prh*.mat") + g["glob"].glob(sys.argv[3] + "/sw*prh*.mat")):
        t = g["re"].search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t in data.clicks and t not in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
            w = g["table"](f, data.clicks[t])
            if w is not None and len(w):
                k = [d for d in np.unique(w[:, 0]) if (w[:, 0] == d).sum() >= 4]
                w = w[np.isin(w[:, 0], k)]
                if len(w) >= least:
                    D[t] = w
    return D


def say(word, g, D):
    r = g["trust"](D)
    m, q, B = g["test"](D)
    print(f"{word}: {len(D)} tags, {sum(map(len, D.values()))} windows, trust {r:.2f}; on the speed {m[1] / r:+.2f} ({q[0, 1] / r:+.2f} to {q[1, 1] / r:+.2f}), above zero on {(B[:, 1] > 0).sum()}; on the gap {m[0]:+.2f} ({q[0, 0]:+.2f} to {q[1, 0]:+.2f})", flush=True)


g = world()
D = data(g)
say("as scored", g, D)
for a in (30, 40):
    h = world(a)
    say(f"nose more than {a} degrees up or down", h, data(h, 15))
say("nose down", g, {t: v for t, w in D.items() if len(v := w[w[:, 5] < 0]) >= 15})
say("nose up", g, {t: v for t, w in D.items() if len(v := w[w[:, 5] > 0]) >= 15})
# the speed of the first half against the turning of the whole window, and of the second half: a brake in the turn shows as a difference
for word, k in (("speed of the first half alone", 7), ("speed of the second half alone", 8)):
    E = {}
    for t, w in D.items():
        E[t] = w.copy()
        E[t][:, 6] = w[:, k]
    m, q, B = g["test"](E)
    print(f"{word}, no allowance for error: {m[1]:+.2f} ({q[0, 1]:+.2f} to {q[1, 1]:+.2f})")
# without the gap in the fit, and the tie with the gap in these windows without the speed
for word, j in (("speed alone, gap not in the fit", 6), ("gap alone, speed not in the fit", 3)):
    b = np.array([(x := g["clean"](w, w[:, j])) @ g["clean"](w, w[:, 4]) / (x @ x) for w in D.values()])
    v = np.sqrt([len(w) for w in D.values()])
    print(f"{word}: {(b * v).sum() / v.sum():+.2f}, above zero on {(b > 0).sum()} of {len(b)}")
r = np.concatenate([np.column_stack([g["clean"](w, w[:, 3]), g["clean"](w, w[:, 6])]) for w in D.values()])
print(f"gap and speed within dives: r {np.corrcoef(r.T)[0, 1]:+.2f}")
u = np.concatenate([np.exp(w[:, 6]) for w in D.values()])
a = np.concatenate([np.exp(w[:, 4]) for w in D.values()])
i = np.concatenate([np.exp(w[:, 3]) for w in D.values()])
step = a * i
print(f"in these windows: turning {np.median(a):.2f} degrees a second, gap {np.median(i):.2f} s, step {np.median(step):.2f} degrees")
k = np.radians(np.median(step)) * 1500 / 2
print(f"a thing at the distance of the echo that fills the gap would have to cross the sight at {k:.1f} m/s to give this step; the whale swims {np.median(u):.2f} m/s. If the thing is n times nearer, {k:.1f}/n.")
