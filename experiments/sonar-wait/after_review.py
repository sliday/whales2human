"""Written after the maintainer's review of #1623: starts listed on two tags, one event counted twice, the tags left out. after_review.py DATA"""
import csv
import sys
from pathlib import Path

import numpy as np

import sonar_wait as m

# T-1284 / T-429 clocks: time on the tag plus this is time on the first tag of the day
CLOCK = {"119": {"a": 0, "b": 1870.17}, "061": {"b": 0, "c": 3833.84}, "078": {"a": 0, "b": 1224.22, "c": 2466.84}, "090": {"a": 0, "b": 1449.80}, "091": {"a": 0, "b": 2011.47}}
CUT = m.END.copy()
m.END.clear()
whole = m.load(sys.argv[1])                                    # 078c with its full pressure record
D = {t: (z[:CUT.get(t)], c, k) for t, (z, c, k) in whole.items()}  # as scored


def begins(D):
    """for each row of m.dives: tag, second of the dive, second of the sonar on the click list's own clock"""
    out = []
    for tag, (z, c, k) in sorted(D.items()):
        n = len(m.dives({tag: (z, c, k)}))
        if not n:
            continue
        s = k[:, 0].copy()
        if tag == "sw091a":
            s[s > 6432] -= 11.23
        i = np.flatnonzero(s[4:] - s[:-4] <= m.RUN[1])
        e = np.flatnonzero(np.diff(np.r_[0, (z >= m.SURFACE).astype(int), 0]))
        got = []
        for a, b in zip(e[::2], e[1::2]):
            if a == 0 or b >= len(z) or z[a:b].max() < m.DEEP:
                continue
            j = i[(s[i] >= a) & (s[i] < b)]
            if len(j) and s[j[0]] - a <= m.L:
                continue
            got.append((tag, int(a), k[j[0], 0] if len(j) else None))
        assert len(got) == n
        out += got
    return out


def shared(tag, start, raw):
    """largest part of the first minute of sonar that another tag of the day lists within 20 ms, clocks free by 1 s"""
    best, day, me = (0, ""), tag[2:5], tag[5]
    if start is None or day not in CLOCK:
        return best
    k = raw[tag]
    k = k[(k >= start) & (k < start + 60)]
    for other, off in CLOCK[day].items():
        if other == me or "sw" + day + other not in raw:
            continue
        q = raw["sw" + day + other]
        for shift in np.arange(-1, 1.001, .01):
            t = k + CLOCK[day][me] - off + shift
            j = np.clip(np.searchsorted(q, t), 1, len(q) - 1)
            best = max(best, (np.mean(np.minimum(abs(q[j] - t), abs(q[j - 1] - t)) < .02), "sw" + day + other))
    return best


def show(name, rows, power=False):
    print(f"   {name}: {len(rows)} dives")
    for title, cue, strata, adjust in (("another whale, same tag", 2, (0,), True), ("another whale, same tag and own calling", 2, (0, 3), True),
                                       ("own coda, same tag", 3, (0,), True), ("own coda, without depth", 3, (0,), False)):
        t, rng = m.Test(rows, cue, strata, adjust), np.random.default_rng(7)
        real, null, p = t.run(rng)
        if cue == 3:
            p = min(1, 2 * (1 + min((null <= real + 1e-9).sum(), (null >= real - 1e-9).sum())) / (len(null) + 1))
        print(f"      {title}: {t.size()}; {real:+.0f} s ({'{:+d} to {:+d}'.format(*t.bounds(rng))}), {'two-sided' if cue == 3 else 'later'} p {p:.4f}"
              + (f"; found if the delay is 40 s {t.power(rng, 40):.0%}, 60 s {t.power(rng, 60):.0%}, 90 s {t.power(rng, 90):.0%}" if power and cue == 2 else ""))


raw = {t: k[:, 0] for t, (_, _, k) in whole.items()}
rows, who = m.dives(D), begins(D)
part = [shared(t, s, raw) for t, _, s in who]
twice = [p[0] >= .5 for p in part]
print("1. sonar starts whose first minute is on another tag of the day, 50% or more")
for (t, _, _), (p, o) in zip(who, part):
    if p >= .5:
        print(f"   {t}, {p:.0%} on {o}")
print(f"   {sum(twice)} of {len(rows)}; the next highest share is {max(p[0] for p, x in zip(part, twice) if not x):.0%}")
mid = []
for (t, _, s), (p, o) in zip(who, part):
    q = raw[o] if p >= .5 else np.array([])
    at = p >= .5 and s + CLOCK[t[2:5]][t[5]] - CLOCK[t[2:5]][o[5]]
    mid.append(p >= .5 and np.sum((q > at - 60) & (q < at - 1)) >= m.RUN[0])
print(f"   on {', '.join(t for (t, _, _), x in zip(who, mid) if x)} the other tag already lists a run of clicks in the minute before")
print("2. the score")
show("as scored", rows)
show("without starts on two tags", [r for r, x in zip(rows, twice) if not x], power=True)
show("without the shared starts that begin on both tags", [r for r, x, y in zip(rows, twice, mid) if not x or y])
for t in ("sw119a", "sw119b"):
    (i,) = [i for i, w in enumerate(who) if w[0] == t and twice[i]]
    show(f"only the shared start of {t} left out", [r for j, r in enumerate(rows) if j != i])
print("3. tags left out")
z, c, k = whole["sw078c"]
for name, d in (("cut at 16346 s, as scored", z[:CUT["sw078c"]]), ("whole", z)):
    print(f"   078c, pressure {name}: clicks and depth disagree by {np.median(np.abs(np.interp(k[:, 0], np.arange(len(d)), d) - k[:, 1])):.1f} m")
print(f"   078c: {np.mean(k[:, 0] > CUT['sw078c']):.0%} of its clicks come after the cut")
rows, who = m.dives(whole), begins(whole)
part = [shared(t, s, raw) for t, _, s in who]
print(f"   078c whole adds {sum(r[0] == 'sw078c' for r in rows)} dives, {sum(r[0] == 'sw078c' and r[2] for r in rows)} after another whale's coda, {sum(r[0] == 'sw078c' and r[3] for r in rows)} after its own")
show("with 078c whole", rows)
show("with 078c whole, without starts on two tags", [r for r, p in zip(rows, part) if p[0] < .5])
with open(Path(sys.argv[1]) / "retag.csv", newline="", encoding="utf-8-sig") as h:
    codas = [(float(r["TsTo"]), r["Focal"][:1]) for r in csv.DictReader(h) if r["Tag"] == "sw114a"]
with open(Path(sys.argv[1]) / "clall.txt") as h:
    near = np.array([(float(x[1]), float(x[3])) for x in (l.split() for l in h if '114a"' in l) if x[3] != "NA"])
for t, f in codas:
    j = np.argmin(abs(near[:, 0] - t))
    print(f"   114a has {len(codas)} listed coda, `Focal` {f}; the listed click nearest to it, {abs(near[j, 0] - t):.0f} s away, was made {'below' if near[j, 1] > m.DEEP else 'above'} {m.DEEP:.0f} m, with sonar on in the minute before: {bool(np.sum((near[:, 0] > t - 60) & (near[:, 0] < t)) >= m.RUN[0])}")
