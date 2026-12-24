"""Checks asked for by @siriusfreak in the review of #2420, after the score. after_review.py S06 clall.txt

1 the published headings of 106b and 114b, without any repair   2 how far the listed clicks of each tag reach, and 106a cut at its last one
3 does the caller come up when it falls silent?                 4 do courses agree with one clock moved by 30 to 60 minutes?"""
import sys

import numpy as np

import silence_course as s

folder, path = sys.argv[1:3]
rng = lambda: np.random.default_rng(20261224)
fixed, s.MIRROR = s.MIRROR, ()
s.show(s.load(folder, path, s.NEW), rng(), 1999, "1 headings of 106b and 114b as published")
s.MIRROR = fixed
clicks = {t: [] for t in s.NEW}
with open(path) as f:
    next(f)
    for line in f:
        _, x, t, _ = line.split()
        if t[1:-1] in clicks:
            clicks[t[1:-1]].append(float(x))
W = s.load(folder, path, s.NEW)
for t in s.NEW:
    end, z = s.END.get(t), W[t]["did"][:, 0] * 500
    end = end or len(z)
    x = max(clicks[t])
    print(f"2 {t}: record ends {end} s, last listed click {x:.0f} s, after it {(end - x) / 60:.0f} min, of them {np.nansum(z[int(x):int(end)] > 200) / 60:.0f} min below 200 m, deepest {np.nanmax(z[int(x):int(end)], initial=0):.0f} m")
keep = dict(s.END)
s.END["sw14_106a"] = max(clicks["sw14_106a"]) + 120
s.show(s.load(folder, path, s.NEW), rng(), 1999, "2 with 106a cut 120 s after its last listed click")
s.END.clear(), s.END.update(keep)
up = []
for x, c in s.permutations(sorted(W), 2):
    if x[:8] != c[:8]:
        continue
    L, S = W[x], W[c]
    k = L["k"] + L["first"] - S["first"]
    ok = (k >= 330) & (k < len(S["now"]) - 181)
    k = np.where(ok, k, 0)
    ok &= S["fine"][k] & ~np.isnan(S["did"][k]).any(1)
    q, l = k[ok], L["k"][ok]
    for j in np.flatnonzero(np.diff(np.r_[0, S["cue"][q][:, 0]]) > 0):
        up.append((S["did"][q[j], 0] * 500 - S["did"][q[j] + 180, 0] * 500, L["did"][l[j], 0] * 500 - L["did"][l[j] + 180, 0] * 500))
up = np.array(up)
print(f"3 {len(up)} silences: the silent one rises 100 m or more in the next three minutes after {(up[:, 0] >= 100).sum()}, median {np.median(up[:, 0]):.0f} m; the listener does after {(up[:, 1] >= 100).sum()}, both after {(up >= 100).all(1).sum()}")
for a, b in (("sw14_106a", "sw14_106b"), ("sw14_114a", "sw14_114b"), ("sw15_100a", "sw15_100b")):
    A, B = W[a], W[b]
    def alike(move):
        t = np.arange(max(A["first"], B["first"] + move) + 60, min(A["first"] + len(A["now"]), B["first"] + move + len(B["now"])), 60)
        i, j = t - A["first"], t - B["first"] - move
        d = (A["did"][i, 0] > .2) & (B["did"][j, 0] > .2)              # both below 100 m
        x, y = A["now"][i][d], B["now"][j][d]
        return np.nanmean(np.real(x * np.conj(y)) / (abs(x) * abs(y)))
    far = [alike(m) for m in (-3600, -2700, -1800, 1800, 2700, 3600)]
    print(f"4 {a[2:]}/{b[-1]}: courses alike {alike(0):+.2f}, with one clock moved by -60, -45, -30, 30, 45, 60 min " + ", ".join(f"{v:+.2f}" for v in far))
s.END.update(sw14_114a=27988, sw15_100a=20510)                         # off times of T-1632, which #1953 took over after our score
W = s.load(folder, path, s.NEW)
s.show(W, rng(), 4999, "5 114a and 100a cut where their tags came off")
for day in ("sw14_114", "sw15_100"):
    s.show(W, rng(), 1999, f"5   {day} alone", days=[day])
s.show(s.load(folder, path, s.NEW, "mag"), rng(), 1999, "5   the magnetometer blamed")
