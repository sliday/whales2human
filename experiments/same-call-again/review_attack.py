"""Attacks for the review of T-2637. Chosen by the reviewer after the score. Uses review_check.py only.

python3 -I review_attack.py TABLE     (NumPy; about two minutes)
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import review_check as R  # noqa: E402


def show(name, st, X, keep=None):
    keep = np.ones(len(st.y), bool) if keep is None else keep
    e = st.fit(X, keep)[0]
    days = sorted(set(st.date[keep]))
    v = np.array([st.fit(X, keep & (st.date != d))[0] for d in days])
    se = math.sqrt((len(v) - 1) / len(v) * ((v - v.mean()) ** 2).sum())
    u = (X[:, 0] == 1) & keep
    a = (X[:, 0] == 0) & keep
    print("%-52s %+5.1f points, 95%% %+.1f to %+.1f; raw %d/%d and %d/%d" % (
        name, 100 * e, 100 * (e - 1.96 * se), 100 * (e + 1.96 * se), st.y[u].sum(), u.sum(), st.y[a].sum(), a.sum()))


tags = R.load(sys.argv[1])
R.mark_two_wearers(tags)
sess = R.sessions(tags)
st = R.Study(sess)
X = st.moving()
print("A. What counts as an answer")
late, during_only, joint = [], 0, 0
for n, (k, i) in enumerate(st.pairs):
    w, t, dur, _, _ = st.s[k]
    a, b = w[i], w[i + 1]
    late.append(bool(np.any((t >= a["e"]) & (t < b["t"] - .15))))
    if X[n, 0] == 0 and not late[-1]:
        during_only += 1
    if X[n, 0] == 1 and np.any((t < b["t"]) & (t + dur > a["t"])):
        joint += 1
late = np.array(late)
print("answered pairs in which every 'answer' began before her first coda had ended: %d of %d" % (during_only, (X[:, 0] == 0).sum()))
print("unanswered pairs in which another whale's coda sounds between the start of a and the start of b: %d of %d" % (joint, (X[:, 0] == 1).sum()))
show("as planned", st, X)
Y = X.copy()
Y[:, 0] = ~late
show("answer = starts after the end of her first coda", st, Y)
ov = X[:, 3:5].any(1)
Z = X.copy()
Z[:, 3:5] = 0
show("as planned, without the two overlap terms", st, Z)
show("only pairs without overlap", st, Z, ~ov)
show("first coda not 1+1+3", st, X, st.typ != "1+1+3")

print("B. A true effect when the table misses others' codas (400 trials a row, 60 moved worlds; missed at random, an assumption)")
rng = np.random.default_rng(5)
full = list(st.s)
big = st.date != "2015-03-02"


def rule(e, q, e2, null, nq):
    pe, pq = R.two_sided(e, null), R.two_sided(q, nq)
    if pe <= .05:
        return "found" if pq <= .05 and e * q > 0 and e * e2 > 0 else "not told"
    return "no" if abs(e) + 1.96 * null.std() < .10 else "undecided"


def rotated(base):
    out = []
    for w, t, dur, b, s in base:
        if len(t):
            t = b + (t - b + rng.uniform(.05, .95) * (s - b)) % (s - b)
            q = np.argsort(t)
            t, dur = t[q], dur[q]
        out.append((w, t, dur, b, s))
    return out


y0, m = st.y.copy(), st.y.mean()
for miss in (0, .2, .4):
    truth, seen = [], []
    for _ in range(60):
        st.s = world = rotated(full)
        truth.append(st.moving()[:, 0])
        st.s = []
        for w, t, dur, b, s in world:
            k = rng.random(len(t)) >= miss
            st.s.append((w, t[k], dur[k], b, s))
        seen.append(st.moving())
    H = [np.linalg.pinv(np.hstack([x, st.fixed]))[:3] for x in seen]
    H2 = [np.linalg.pinv(np.hstack([x, st.fixed])[big])[0] for x in seen]
    for d in (.10, -.10):
        c = {}
        for _ in range(400):
            j = rng.integers(60)
            y, h = y0.copy(), rng.random(len(y0))
            up = (truth[j] == 1) == (d > 0)
            y[up & (y0 == 0) & (h < abs(d) / 2 / (1 - m))] = 1
            y[~up & (y0 == 1) & (h < abs(d) / 2 / m)] = 0
            B = np.array([g @ y for g in H])
            q = B[:, 0] - B[:, 1:].mean(1)
            o = np.arange(60) != j
            r = rule(B[j, 0], q[j], H2[j] @ y[big], B[o, 0], q[o])
            c[r] = c.get(r, 0) + 1
        print("missed %2.0f%%, true %+.0f points: " % (100 * miss, 100 * d) + ", ".join("%s %.0f%%" % (k, v / 4) for k, v in sorted(c.items())))
st.s = full

print("D. Codas credited to a wearer after her tag had come off (sw106a at 30,625 s, T-298 and PR #1953)")
cut = {"sw106a": 30625.0}
gone = np.array([st.tag[n] in cut and st.s[k][0][i + 1]["t"] > cut[st.tag[n]] for n, (k, i) in enumerate(st.pairs)])
print("pairs after the tag came off: %d (repeats %d); unanswered %d" % (gone.sum(), st.y[gone].sum(), (X[gone, 0] == 1).sum()))
if gone.any():
    show("without them", st, X, ~gone)
