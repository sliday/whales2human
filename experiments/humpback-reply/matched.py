"""After the review: only the time in which EVERY whale of the group had a tag,
which is the condition of Zeh et al. ("Validation" in the tables; the rest is
"Concurrent"). Not in the plan. Uses the study's own functions.

python3 -I matched.py TABLES SMALL      (numpy only, about a minute)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calls as C     # noqa: E402
import planted as L   # noqa: E402
import reply as R     # noqa: E402

tables, small = sys.argv[1:3]


def cut(ps, spans):
    """Calls inside the all-tagged stretch of each pair, first to last mark of it."""
    out = []
    for (n, A, B, lo, hi), (a, b) in zip(ps, spans):
        a, b = max(a, lo), min(b, hi)
        A, B = (Z[(Z[:, 0] >= a) & (Z[:, 0] <= b)] for Z in (A, B))
        out.append((n, A, B, a, b))
    return out


def rest(ps, spans):
    """The other time, as up to two stretches a pair."""
    out = []
    for (n, A, B, lo, hi), (a, b) in zip(ps, spans):
        for u, v in ((lo, max(a, lo)), (min(b, hi), hi)):
            if v - u > 2 * R.EDGE:
                out.append((n,) + tuple(Z[(Z[:, 0] >= u) & (Z[:, 0] <= v) & ((Z[:, 0] < a) | (Z[:, 0] > b))]
                                        for Z in (A, B)) + (u, v))
    return out


def line(name, s):
    print("  %-34s starts %4d  heard %3d  chance %6.1f  ratio %5.2f  p %.4f" % (
        name, s["n"], s["O"], s["E"], s["ratio"], s["p"]))


P, S = {}, {}
print("1. Calls while every whale of the group had a tag")
total = np.zeros(2, int)
for g, tags in C.GROUPS.items():
    marks, _ = C.group(tables, tags)
    cs, _ = C.calls(marks, C.load_sound(small, tags))
    P[g] = C.pairs(marks, cs)
    period = {(t, r["t"]): r["period"] for t in marks for r in marks[t]}
    inside = [period[c["tag"], c["t"]] == "Validation" for c in cs]
    total += [len(cs), sum(inside)]
    S[g] = []
    for i, a in enumerate(tags):
        for b in tags[i + 1:]:
            v = [[r["t"] for r in marks[t] if r["period"] == "Validation"] for t in (a, b)]
            S[g].append((max(v[0][0], v[1][0]), min(v[0][-1], v[1][-1])))
    print("  %s  %3d of %3d calls (%2.0f%%)   overlap of the tags, minutes: %s" % (
        g, sum(inside), len(cs), 100 * np.mean(inside), ", ".join("%.0f" % ((b - a) / 60) for a, b in S[g])))
print("  all %d of %d" % (total[1], total[0]))
ALL = {g: cut(P[g], S[g]) for g in P}
REST = {g: rest(P[g], S[g]) for g in P}

rng = np.random.default_rng(4)
for name, D in (("every whale tagged", ALL), ("the rest of the time", REST)):
    print("\n2. Main test, " + name)
    line("all calls, A-E", R.score([q for g in D for q in D[g]], rng, L.anyone))
    line("CLEAR calls, B and C", R.score(D["B"] + D["C"], rng, L.clear))
    line("all calls, B and C", R.score(D["B"] + D["C"], rng, L.anyone))
    for g in D:
        line(g + ", all calls", R.score(D[g], rng, L.anyone))

print("\n3. The 100 s number, every whale tagged, A-E")
ps = [q for g in ALL for q in ALL[g]]
k = R.shifts()
real = sum(R.handovers(A, B) for _, A, B, _, _ in ps)
near = np.array([sum(R.handovers(A + [d, d, 0], B) for (_, A, B, _, _), d in zip(ps, rng.choice(k, len(ps))))
                 for _ in range(500)])
far = np.array([sum(R.handovers(R.around(A, lo, hi, rng), B) for _, A, B, lo, hi in ps) for _ in range(500)])
for w, i, j in (("changes of caller", 1, 0), ("calls followed by the other whale", 3, 2)):
    print("  %-34s real %.2f   moved 8-16 s %.2f   moved anywhere %.2f" % (
        w, real[i] / real[j], (near[:, i] / near[:, j]).mean(), (far[:, i] / far[:, j]).mean()))

print("\n4. What would the clear test see in so little time? Strangers, B and C, every whale tagged, 400 trials")
Q = []
for g in P:
    for (n, A, B, lo, hi) in (ALL[g] if g in "BC" else P[g]):
        z = np.array([lo, lo, 0])
        Q.append((g, n, A - z, B - z, hi - lo))
for p in (0, .1, .2, .3):
    q = [R.score(L.world(Q, "BC", "answer", (p,), rng), rng, L.clear, 400) for _ in range(400)]
    r, v = np.array([x["ratio"] for x in q]), np.array([x["p"] for x in q])
    print("  %2.0f%% replies: ratio %.2f (95%% of trials %.2f to %.2f), p<=.05 in %.2f, chance %.1f" % (
        100 * p, np.nanmedian(r), *np.nanpercentile(r, [2.5, 97.5]), (v <= .05).mean(), np.median([x["E"] for x in q])))
