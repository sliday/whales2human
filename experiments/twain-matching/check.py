#!/usr/bin/env python3
"""Reviewer's recount of T-2689, written from plan.md without twain.py. Standard library only.
python3 -I check.py TimelineOfInteraction.pdf   (needs pdftotext)"""
import hashlib, math, random, re, subprocess, sys
from statistics import mean, median

R = random.Random(2689)
# Read again from Fig. 4C: "P1 26:37" and so on; phase 1 is P1 to P14.
P1 = "26:37 11:6 9:12 11:8 10:17 8:11 12:10 10:17 10:13 12:11 10:10 10:5 6:23 12:14"
P2 = "34:11 12:5 9:18 17:3 9:20 15:8 28:12 10:11 10:32 19:3 21:3 11:27 11:15"
rows = [(int(a), int(b), k) for k, s in ((1, P1), (2, P2)) for a, b in (w.split(":") for w in s.split())]


def resid(cols, v):
    """Least squares by Gram-Schmidt."""
    basis = []
    for c in cols:
        c = c[:]
        for q in basis:
            d = sum(i * j for i, j in zip(c, q)); c = [i - d * j for i, j in zip(c, q)]
        n = math.sqrt(sum(i * i for i in c))
        if n > 1e-9:
            basis.append([i / n for i in c])
    for q in basis:
        d = sum(i * j for i, j in zip(v, q)); v = [i - d * j for i, j in zip(v, q)]
    return v


def left(xs, ys, ks):
    ly = [math.log(v) for v in ys]
    cols = []
    for k in sorted(set(ks)):
        idx = [i for i, q in enumerate(ks) if q == k]; m = mean(idx)
        cols += [[float(q == k) for q in ks], [i - m if q == k else 0. for i, q in enumerate(ks)]]
    cols.append([mean(ly)] + ly[:-1])
    return resid(cols, [math.log(v) for v in xs]), resid(cols, ly)


def corr(a, b):
    return sum(i * j for i, j in zip(a, b)) / math.sqrt(sum(i * i for i in a) * sum(j * j for j in b))


def shuffled(v, ks):
    out = v[:]
    for k in set(ks):
        i = [j for j, q in enumerate(ks) if q == k]; w = [v[j] for j in i]; R.shuffle(w)
        for j, z in zip(i, w):
            out[j] = z
    return out


def score(rw, n=19999):
    xs, ys, ks = map(list, zip(*rw))
    a, b = left(xs, ys, ks); r = corr(a, b); hi = lo = 1
    for _ in range(n):
        s = corr(a, shuffled(b, ks)); hi += s >= r - 1e-12; lo += s <= r + 1e-12
    # mirror: the next wait of the people
    a2, b2 = resid_mirror(xs, ys, ks)
    return r, hi / (n + 1), lo / (n + 1), corr(a2, b2)


def resid_mirror(xs, ys, ks):
    ly = [math.log(v) for v in ys[:-1]]; lx = [math.log(v) for v in xs[1:]]; ks = ks[:-1]
    cols = []
    for k in sorted(set(ks)):
        idx = [i for i, q in enumerate(ks) if q == k]; m = mean(idx)
        cols += [[float(q == k) for q in ks], [i - m if q == k else 0. for i, q in enumerate(ks)]]
    cols.append([mean(ly)] + ly[:-1])
    return resid(cols, lx), resid(cols, ly)


def pct(x, y):
    return math.floor(100 * min(x, y) / (x + y) + .5)


def show(name, rw):
    r, u, l, m = score(rw)
    print(f"{name:<52} n {len(rw)}  r {r:+.2f}  upper p {u:.4f}  lower p {l:.4f}  mirror {m:+.2f}")


print("1. Main counts and planned score")
for k, n in ((1, 14), (2, 13)):
    print(f"   phase {k}: {sum(pct(x, y) >= 41 for x, y, q in rows if q == k)} matches of {n}")
show("   planned, all 27", rows)
show("   phase 1", [r for r in rows if r[2] == 1])
show("   phase 2", [r for r in rows if r[2] == 2])
show("   without pairs 1, 15, 21", [r for i, r in enumerate(rows, 1) if i not in (1, 15, 21)])

print("2. The odds ratio, and the paper's second measure (Fig. 4B, no cutoff), when her delays are shuffled in each phase")
xs, ys, ks = map(list, zip(*rows))


def odds(y):
    a, b = (sum(pct(x, v) >= 41 for x, v, q in zip(xs, y, ks) if q == k) for k in (1, 2))
    if a in (0, 14) or b in (0, 13):
        return (a + .5) / (14.5 - a) / ((b + .5) / (13.5 - b))
    return a / (14 - a) / (b / (13 - b))


def gap(y):
    g = [[100 * abs(x - v) / (x + v) for x, v, q in zip(xs, y, ks) if q == k] for k in (1, 2)]
    return mean(g[0]), mean(g[1])


g1, g2 = gap(ys); o0 = odds(ys)
S = []
for _ in range(19999):
    z = shuffled(ys, ks); S.append((odds(z), *gap(z)))
print(f"   odds ratio {o0:.1f}; shuffled at least as high {mean(s[0] >= o0 - 1e-9 for s in S):.3f}")
print(f"   mean gap between the two shares: phase 1 {g1:.1f}, phase 2 {g2:.1f}, log of the ratio {math.log(g2 / g1):.2f} (Fig. 4B prints 0.77, p .001)")
print(f"   shuffled: phase 1 {mean(s[1] for s in S):.1f} (as low {mean(s[1] <= g1 + 1e-9 for s in S):.3f}), phase 2 {mean(s[2] for s in S):.1f}"
      f" (as high {mean(s[2] >= g2 - 1e-9 for s in S):.3f}), log ratio middle {median(math.log(s[2] / s[1]) for s in S):.2f}"
      f" (as high {mean(math.log(s[2] / s[1]) >= math.log(g2 / g1) - 1e-9 for s in S):.3f})")

# the shares printed in the pies, "exemplar" side, P1 to P27
PIE = [41, 66, 42, 57, 36, 42, 53, 38, 43, 53, 52, 68, 21, 46, 76, 71, 33, 85, 31, 65, 70, 48, 24, 86, 87, 29, 42]
pg = [mean(abs(2 * v - 100) for v in PIE[:14]), mean(abs(2 * v - 100) for v in PIE[14:])]
print(f"   from the percentages printed in Fig. 4C: phase 1 {pg[0]:.1f}, phase 2 {pg[1]:.1f}, log of the ratio {math.log(pg[1] / pg[0]):.2f}")
print("3. How far 'followed throughout is excluded' depends on the assumed closeness (real waits, 4,000 made-up whales each)")
for slope in (1., .5):
    for sd in (.4, .5, .6, .8):
        rr, mt = [], []
        for _ in range(4000):
            y = [max(1, round(math.exp(slope * math.log(x) + (1 - slope) * math.log(11) + sd * R.gauss(0, 1)))) for x in xs]
            rr.append(corr(*left(xs, y, ks))); mt.append(mean(pct(x, v) >= 41 for x, v in zip(xs, y)))
        rr.sort()
        print(f"   slope {slope}, scatter {sd}: matches {mean(mt):.2f}, 5% point {rr[200]:+.2f}, middle {rr[2000]:+.2f}, at or below -0.17: {mean(r <= -.17 for r in rr):.3f}")

print("4. She follows every answer AND the people copy her last delay (own version, 27 pairs, 2,000 sessions)")
rr, mm, yes = [], [], []
for _ in range(2000):
    X, Y = [26], []
    for i in range(27):
        Y.append(max(2, round(X[i] * math.exp(.4 * R.gauss(0, 1)))))
        X.append(round(min(40, max(3, Y[i] * math.exp(.3 * R.gauss(0, 1))))))
    rw = list(zip(X[:27], Y, ks)); r, u, l, m = score(rw, 199)
    rr.append(r); mm.append(m); yes.append(u <= .02 and r > m)
rr.sort()
print(f"   'matched' {mean(yes):.3f}; r 5% point {rr[100]:+.2f}, middle {rr[1000]:+.2f}, at or below -0.17: {mean(r <= -.17 for r in rr):.3f}; mirror middle {median(mm):+.2f}")

print("5. The timeline")
raw = open(sys.argv[1], "rb").read()
print("   SHA-256", hashlib.sha256(raw).hexdigest()[:12])
txt = subprocess.run(["pdftotext", "-layout", sys.argv[1], "-"], capture_output=True, text=True, check=True).stdout
ev = [(int(m[1]) * 60 + int(m[2]), m[3]) for m in re.finditer(r"11:(\d\d):(\d\d)[ \t]+([ET]\d+)[ \t]+[YN]", txt)]
print("   calls with seconds:", sum(n[0] == "E" for _, n in ev), "played,", sum(n[0] == "T" for _, n in ev), "of Twain (T33 has no seconds)")
t2 = 26 * 60 + 31; t3 = 34 * 60 + 8
tl, nozero, ee, cens = [], [], [], []
prevE = None
for i, (t, n) in enumerate(ev):
    if n[0] != "E" or t >= t3:
        continue
    k = 1 if t < t2 else 2
    if i:
        w = t - ev[i - 1][0]; nt, nn = ev[i + 1]
        if nn[0] == "T":
            tl.append((w, max(1, nt - t), k)); cens.append(tl[-1])
            if nt > t:
                nozero.append((w, nt - t, k)); ee.append((t - prevE, nt - t, k))
        elif w > 0:
            cens.append((w, nt - t, k))       # no answer: at least this long
    prevE = t
show("   every answered call, 0 s set to 1 s", tl)
show("   the same without the calls in the same second", nozero)
show("   unanswered calls kept, delay at least to next call", cens)
show("   her delay against the last PLAYED-to-PLAYED interval", ee)
