"""Do sperm whales within 5 km travel side by side in two other seas, seen by GPS and not by one lander?

    python3 -I rank.py counts DATA     who qualifies, no angle is computed
    python3 -I rank.py test DATA       made-up whales on the real fix times
    python3 -I rank.py score DATA [MINUTES]  the score, MINUTES from depth.py

DATA holds irvine-goc-gps/gps.csv and irvine-gom-2011-2013/<GPS file>. Rules are in plan.md. Needs NumPy."""
import collections
import csv
import datetime as dt
import hashlib
import sys

import numpy as np

FILES = {"California": ("irvine-goc-gps/gps.csv", "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"),
         "Mexico": ("irvine-gom-2011-2013/Sperm_whales_Gulf_of_Mexico_2011-2013_-_FastLoc_GPS_data.csv", "8ab1ac1ee55e2137ecb1766ec1c200638d42805616682495cc3273feabea9366")}
H = 3600.0
FIX = 20 * 60            # s, each whale has a fix this near to the moment
GAP = 2 * H              # s, longest gap bridged by a straight line
SIDE = H                 # s, the course runs from one hour before to one hour after
STEP = H / 2             # s, least time between two moments of a pair
NEAR, FAR = 0.5, 5.0     # km, distance of the two whales
SLOW = 0.4               # m/s, least speed of the pair
JUMP = 4.0               # m/s, a fix reached and left faster than this is dropped
LEAST = 3                # moments a day of a group needs
LIMIT = .03              # chance of the turned groups
WEAK = -0.21             # two thirds of the -0.30 that a rank as at the lander gives in this test


# ---------------------------------------------------------------- reading
def read(folder):
    """{sea: {whale: array of time s, east km, north km, satellites}}, fixes dropped"""
    out, dropped = {}, collections.Counter()
    for sea, (path, sha) in FILES.items():
        raw = open(f"{folder}/{path}", "rb").read()
        assert hashlib.sha256(raw).hexdigest() == sha, path
        t = collections.defaultdict(dict)
        for r in csv.DictReader(raw.decode().splitlines()):
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                dropped[sea, "marked"] += 1
                continue
            s = dt.datetime.fromisoformat(r["timestamp"]).replace(tzinfo=dt.timezone.utc).timestamp()
            t[r["individual-local-identifier"]][s] = float(r["location-long"]), float(r["location-lat"]), float(r["gps:satellite-count"] or 0)
        lat0 = np.median([p[1] for w in t.values() for p in w.values()])
        out[sea] = {}
        for w, fixes in t.items():
            a = np.array([(s, lo * 111.32 * np.cos(np.radians(lat0)), la * 111.13, n) for s, (lo, la, n) in sorted(fixes.items())])
            while len(a) > 2:                                               # the worst spike goes first
                v = np.hypot(np.diff(a[:, 1]), np.diff(a[:, 2])) * 1000 / np.diff(a[:, 0])
                worst = np.minimum(v[:-1], v[1:])
                if worst.max() <= JUMP:
                    break
                a = np.delete(a, worst.argmax() + 1, 0)
                dropped[sea, "spike"] += 1
            out[sea][w] = a
    return out, dropped


def at(a, t):
    """Position on the line between the two fixes around t; NaN across a gap or outside the record."""
    t = np.asarray(t, float)
    i = np.clip(np.searchsorted(a[:, 0], t, "right"), 1, len(a) - 1)
    ok = (t >= a[0, 0]) & (t <= a[-1, 0]) & ((a[i, 0] - a[i - 1, 0] <= GAP) | (t == a[i - 1, 0]) | (t == a[i, 0]))
    p = np.stack([np.interp(t, a[:, 0], a[:, k]) for k in (1, 2)], -1)
    p[~ok] = np.nan
    return p


def nearest(a, t):
    i = np.clip(np.searchsorted(a[:, 0], t), 1, len(a) - 1)
    return np.minimum(abs(a[i, 0] - t), abs(a[i - 1, 0] - t))


def moments(whales, fix=None, near=NEAR, far=FAR):
    """Rows (whale, whale, time) for one sea. Uses times, distance and speed, never an angle."""
    fix = FIX if fix is None else fix
    out, names = [], sorted(whales)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = whales[a], whales[b]
            if len(A) < 3 or len(B) < 3:
                continue
            t = np.union1d(A[:, 0], B[:, 0])
            t = t[(t >= max(A[0, 0], B[0, 0]) + SIDE) & (t <= min(A[-1, 0], B[-1, 0]) - SIDE)]
            t = t[(nearest(A, t) <= fix) & (nearest(B, t) <= fix)]
            if not len(t):
                continue
            line, u = geometry(A, B, t)
            d, v = np.hypot(*line.T), np.hypot(*u.T)
            last = -np.inf
            for k in range(len(t)):
                if near <= d[k] <= far and v[k] >= SLOW and t[k] >= last + STEP:
                    out.append((a, b, t[k]))
                    last = t[k]
    return out


def geometry(A, B, t, before=None, after=None):
    """Line between the whales, km, and the mean velocity of the two, m/s. The course runs over SIDE to each side as SIDE stands now:
    a default of before=SIDE would keep the hour of the import when after.py changes SIDE."""
    before, after = SIDE if before is None else before, SIDE if after is None else after
    line = at(A, t) - at(B, t)
    u = sum(at(w, t + after) - at(w, t - before) for w in (A, B)) / 2 * 1000 / (before + after)
    return line, u


def turn(line, u):
    """exp(2i angle) between line and course: real part +1 one behind the other, -1 side by side"""
    z = (line[:, 0] + 1j * line[:, 1]) * np.conj(u[:, 0] + 1j * u[:, 1])
    with np.errstate(invalid="ignore", divide="ignore"):
        return (z / abs(z)) ** 2


def drift(sea, rows):
    """exp(2i angle) between the course and the velocity of one whale as seen from the other, where that is at least 0.1 m/s; and its size"""
    z, s = np.full(len(rows), np.nan, complex), np.full(len(rows), np.nan)
    by = collections.defaultdict(list)
    for k, r in enumerate(rows):
        by[r[:3]].append(k)
    for (q, a, b), k in by.items():
        t = np.array([rows[i][3] for i in k])
        va, vb = [(at(sea[q][w], t + SIDE) - at(sea[q][w], t - SIDE)) * 1000 / (2 * SIDE) for w in (a, b)]
        z[k], s[k] = turn(va - vb, (va + vb) / 2), np.hypot(*(va - vb).T)
    return np.where(s >= .1, z, np.nan), s


def groups(rows):
    """Whales tied by any moment, in one season (year), are one group."""
    up = {}

    def top(x):
        while up.setdefault(x, x) != x:
            x = up[x]
        return x
    for a, b, t in rows:
        y = dt.datetime.fromtimestamp(t, dt.timezone.utc).year
        up[top((y, a))] = top((y, b))
    return [top((dt.datetime.fromtimestamp(t, dt.timezone.utc).year, a)) for a, b, t in rows]


# ---------------------------------------------------------------- score
def tally(z, grp, day, w=None):
    """Mean over groups of the mean of their days, a group weighs the root of its days.
    Returns score, group list [(name, days, moments, complex mean)]"""
    w = np.ones(len(z)) if w is None else w
    each, count = collections.defaultdict(list), collections.Counter()
    ids = collections.defaultdict(list)
    for k, g in enumerate(zip(grp, day)):
        if np.isfinite(z[k]):
            ids[g].append(k)
    for (g, _), k in sorted(ids.items(), key=str):
        if len(k) >= LEAST:
            each[g].append((w[k] * z[k]).sum() / w[k].sum())
            count[g] += len(k)
    return [(g, len(v), count[g], np.mean(v), v) for g, v in each.items()]


def verdict(table, rng, reps=4000):
    m, n = np.array([g[3] for g in table]), np.sqrt([g[1] for g in table])
    s = (m.real * n).sum() / n.sum()
    k = rng.integers(len(m), size=(reps, len(m)))
    lo, hi = np.percentile((m.real[k] * n[k]).sum(1) / n[k].sum(1), [2.5, 97.5])
    spin = np.exp(1j * rng.uniform(0, 2 * np.pi, (reps, len(m))))           # each group's line turned by its own random angle
    null = ((m * spin).real * n).sum(1) / n.sum()
    p = (1 + (null <= s).sum()) / (reps + 1)
    big = n.argmax()
    keep = np.arange(len(m)) != big
    rest = (m.real * n)[keep].sum() / n[keep].sum()
    word = ("SIDE BY SIDE" if hi < 0 and p <= LIMIT and rest < 0 else "NOT AS AT THE LANDER" if lo > WEAK else "UNDECIDED")
    return s, lo, hi, p, rest, word


def collect(sea, **k):
    rows, zs = [], []
    for name, whales in sea.items():
        r = moments(whales, **k)
        rows += [(name, *x) for x in r]
    grp = groups([r[1:] for r in rows])
    day = [int(r[3] // 86400) for r in rows]
    return rows, grp, day


def angles(sea, rows, before=None, after=None, shift=0.0):
    """z of every row; shift moves the course, not the line, by so many seconds"""
    z, v, d = np.full(len(rows), np.nan, complex), np.full(len(rows), np.nan), np.full(len(rows), np.nan)
    by = collections.defaultdict(list)
    for k, r in enumerate(rows):
        by[r[:3]].append(k)
    for (s, a, b), k in by.items():
        A, B, t = sea[s][a], sea[s][b], np.array([rows[i][3] for i in k])
        line, _ = geometry(A, B, t)
        _, u = geometry(A, B, t + shift, before, after)
        z[k], v[k], d[k] = turn(line, u), np.hypot(*u.T), np.hypot(*line.T)
    return z, v, d


# ---------------------------------------------------------------- made-up whales
def world(sea, rows, grp, rng, along, across, keep=6.0, course=6.0, stick=True, error=0.1, own=0.25, late=0.0, corridor=False, fixed=False, free=None):
    """New positions at the real fix times. Offsets of each whale have the given spread in km along and across the course
    and last `keep` hours; the course lasts `course` hours. fixed: every group
    keeps one shape at an angle to its course drawn once by chance. stick: offsets turn with the course, else they keep to the map.
    free: (degrees, m/s) no places at all. Each whale's course wanders by so much around the group's and its speed by so much, both for an
    hour, and only a slow pull, `keep` hours, holds the whales together. error: GPS km. own: m/s of private wobble along the course that lasts half an hour. late: minutes of wrong clock."""
    out = {s: {} for s in sea}
    members = collections.defaultdict(set)
    span = {}
    for r, g in zip(rows, grp):
        members[r[0], g] |= {r[1], r[2]}
        lo, hi = span.get((r[0], g), (np.inf, -np.inf))
        span[r[0], g] = min(lo, r[3]), max(hi, r[3])
    dtm = 600.0
    for (s, g), ws in members.items():
        ws = sorted(ws)
        t = np.arange(span[s, g][0] - 4 * H, span[s, g][1] + 4 * H, dtm)
        n = len(t)

        def slow(hours, k):                                                 # unit-variance noise that lasts so long
            f = np.exp(-dtm / H / hours)
            e, x = rng.normal(size=(n, k)), np.empty((n, k))
            x[0] = e[0]
            for i in range(1, n):
                x[i] = f * x[i - 1] + np.sqrt(1 - f * f) * e[i]
            return x
        c = slow(course, 2) if not corridor else slow(course, 2) * [1.0, 0.25]
        head = np.arctan2(c[:, 1], c[:, 0])
        speed = 0.8
        track = np.cumsum(np.stack([np.cos(head), np.sin(head)], -1) * speed * dtm / 1000, 0)
        o = slow(keep, 2 * len(ws)).reshape(n, len(ws), 2) * [along, across]
        wob = np.cumsum(slow(0.5, len(ws)) * own * dtm / 1000, 0)
        wob -= np.stack([np.convolve(np.pad(w, 18, "edge"), np.ones(37) / 37, "valid") for w in wob.T], -1)
        o[:, :, 0] += wob
        if free:
            turnd, v = np.radians(free[0]) * slow(1.0, len(ws)), speed + free[1] * slow(1.0, len(ws))
            step = np.stack([v * np.cos(turnd), v * np.sin(turnd)], -1) * dtm / 1000
            step -= step.mean((0, 1)) * [1, 0]
            o[0] = 0
            for i in range(1, n):                                           # offsets kept on the map, steps turned with the course
                o[i] = o[i - 1] * np.exp(-dtm / H / keep) + step[i] @ np.array([[np.cos(head[i]), np.sin(head[i])], [-np.sin(head[i]), np.cos(head[i])]])
        if corridor:
            o *= [2.0, 1.0]
        a = np.zeros(n) if corridor or free else head if stick else np.full(n, rng.uniform(0, 2 * np.pi))
        if stick and not free:                                              # the line needs about an hour to follow a turn
            sm = np.convolve(np.pad(np.exp(1j * head), 3, "edge"), np.ones(7) / 7, "valid")
            a = np.angle(sm) + (rng.uniform(0, 2 * np.pi) if fixed else 0)
        R = np.stack([np.stack([np.cos(a), -np.sin(a)], -1), np.stack([np.sin(a), np.cos(a)], -1)], 1)
        for j, w in enumerate(ws):
            p = track + np.einsum("nij,nj->ni", R, o[:, j])
            f = sea[s][w]
            f = f[(f[:, 0] >= t[0]) & (f[:, 0] <= t[-1])]
            if len(f) < 3:
                continue
            tt = f[:, 0] + rng.normal(0, 60 * late, len(f)) if late else f[:, 0]
            e = rng.normal(0, error, (len(f), 2)) * np.where(rng.random(len(f)) < .05, 5, 1)[:, None]
            x = np.stack([np.interp(tt, t, p[:, k]) for k in (0, 1)], -1) + e
            key = w if w not in out[s] else w + "'"
            out[s][key] = np.c_[f[:, 0], x, f[:, 3]]
    return out


def trial(sea, rows, grp, day, seed, **k):
    rng = np.random.default_rng(seed)
    w = world(sea, rows, grp, rng, **k)
    z, v, d = angles(w, rows)
    z[~((d >= NEAR) & (d <= FAR) & (v >= SLOW))] = np.nan
    apart, s = drift(w, rows)
    apart[np.isnan(z)] = np.nan
    steady = tally(np.where(s < .3, z, np.nan), grp, day)
    return (*verdict(tally(z, grp, day), rng, 1000), verdict(tally(apart, grp, day), rng, 10)[0], verdict(steady, rng, 10)[0] if len(steady) > 1 else np.nan,
            np.nanmedian(d), np.nanmedian(s), np.isfinite(z).mean())


def report(sea, rows, grp, day, minutes=None):
    grp, day = np.array(grp, dtype=object), np.array(day)
    grp = np.array([f"{g[0]} {g[1]}" for g in grp])
    z, v, d = angles(sea, rows)
    name = np.array([r[0] for r in rows])
    t = np.array([r[3] for r in rows])

    def line(label, z, w=None, m=None):
        x = np.where(np.ones(len(z), bool) if m is None else m, z, np.nan)
        table = tally(x, grp, day, w)
        if len(table) < 2:
            print(f"  {label:46s} fewer than two groups; {np.isfinite(x).sum()} moments, mean {np.nanmean(x.real) if np.isfinite(x).any() else np.nan:+.3f}")
            return
        s, lo, hi, p, rest, word = verdict(table, np.random.default_rng(0))
        print(f"  {label:46s} {s:+.3f} ({lo:+.3f} to {hi:+.3f})  p {p:.4f}  without the largest group {rest:+.3f}  "
              f"{len(table)} groups, {sum(g[1] for g in table)} days, {sum(g[2] for g in table)} moments")
        return word
    print("DECIDES")
    print("  verdict:", line("all", z))
    m = np.isfinite(z)
    print(f"  moments nearer to abeam than to ahead or behind: {(z[m].real < 0).mean():.1%} of {m.sum()}, mean of moments {z[m].real.mean():+.3f}")
    print("EACH GROUP")
    for g, n, k, mean, each in tally(z, grp, day):
        print(f"  {g:32s} {mean.real:+.3f}  days {n} (below 0: {sum(e.real < 0 for e in each)})  moments {k}  each day "
              + " ".join(f"{e.real:+.2f}" for e in each))
    for g in sorted(set(grp) - {x[0] for x in tally(z, grp, day)}):
        print(f"  {g:32s} no day of {LEAST} moments, {(grp == g).sum()} moments, mean {np.nanmean(z[grp == g].real):+.3f}")
    print("PLANNED ROWS, NO VOTE")
    for g in sorted(set(grp)):
        line("without " + g, z, m=grp != g)
    for s in sorted(set(name)):
        line(s, z, m=name == s)
    line("weighted by squared speed, as published", z, w=v ** 2)
    for lo, hi in ((.5, 1.5), (1.5, 3), (3, 5)):
        line(f"{lo} to {hi} km apart", z, m=(d >= lo) & (d < hi))
    line("faster than 0.8 m/s", z, m=v > .8)
    line("slower than 0.8 m/s", z, m=v <= .8)
    apart, s = drift(sea, rows)
    print(f"  velocity of one whale seen from the other: median {np.nanmedian(s):.2f} m/s")
    line("axis of that velocity, not of the whales", apart)
    line("whales that hold together, it is below 0.3 m/s", z, m=s < .3)
    line("whales that do not", z, m=s >= .3)
    line("course of the two hours before", angles(sea, rows, 2 * SIDE, 0)[0])
    line("course of the two hours after", angles(sea, rows, 0, 2 * SIDE)[0])
    for h in (-24, -12, -6, 6, 12, 24):
        line(f"course of the pair {h:+d} h away", angles(sea, rows, shift=h * H)[0])
    first = {g: t[grp == g].min() for g in set(grp)}
    line("later than 24 h after the group's first moment", z, m=t > np.array([first[g] for g in grp]) + 24 * H)
    good = {s: {w: a[a[:, 3] >= 6] for w, a in ws.items() if (a[:, 3] >= 6).sum() > 2} for s, ws in sea.items()}
    for label, other, k in (("fixes of six satellites or more", good, {}), ("both fixes within 10 minutes", sea, dict(fix=600)),
                            ("0.2 to 0.5 km apart", sea, dict(near=.2, far=.5)), ("5 to 10 km apart", sea, dict(near=5., far=10.))):
        r, g2, d2 = collect(other, **k)
        if not r:
            print(f"  {label:46s} no moment")
            continue
        table = tally(angles(other, r)[0], [str(g) for g in g2], d2)
        x = verdict(table, np.random.default_rng(0)) if len(table) > 1 else (np.nan,) * 5
        print(f"  {label:46s} {x[0]:+.3f} ({x[1]:+.3f} to {x[2]:+.3f})  p {x[3]:.4f}  without the largest group {x[4]:+.3f}  "
              f"{len(table)} groups, {sum(g[1] for g in table)} days, {sum(g[2] for g in table)} moments")
    own = np.full(len(rows), np.nan, complex)                               # course of the other tagged whales within 10 km
    for k, (s, a, b, x) in enumerate(rows):
        u, mid = [], (at(sea[s][a], [x]) + at(sea[s][b], [x])) / 2
        for c in sea[s]:
            if c not in (a, b) and len(sea[s][c]) > 2 and np.hypot(*(at(sea[s][c], [x]) - mid)[0]) <= 10:
                w = (at(sea[s][c], [x + SIDE]) - at(sea[s][c], [x - SIDE])) / 7.2
                if np.isfinite(w).all():
                    u.append(w)
        if u and np.hypot(*np.mean(u, 0)[0]) >= SLOW:
            own[k] = turn(at(sea[s][a], [x]) - at(sea[s][b], [x]), np.mean(u, 0))[0]
    line("course of other tagged whales only", own)
    if minutes:                                                             # whale, minute, deepest metre
        deep = {}
        for w, mm, q in csv.reader(open(minutes)):
            s = dt.datetime.fromisoformat(mm).replace(tzinfo=dt.timezone.utc).timestamp()
            deep[w, int(s // 60)] = float(q)
        known, hunt = np.zeros(len(rows), bool), np.zeros(len(rows), bool)
        for k, (s, a, b, x) in enumerate(rows):
            q = [[deep.get((w, int(x // 60) + i)) for i in range(-30, 31)] for w in (a, b)]
            q = [max(y for y in z if y is not None) for z in q if sum(y is not None for y in z) > 50]
            known[k], hunt[k] = bool(q), bool(q) and min(q) > 200
        print(f"  depth is known for {known.sum()} moments; in {hunt.sum()} every whale with a depth went below 200 m within half an hour")
        line("hunting by the depth tag", z, m=hunt)
        line("depth known, not hunting", z, m=known & ~hunt)


def main():
    what, folder = sys.argv[1:3]
    sea, dropped = read(folder)
    rows, grp, day = collect(sea)
    if what == "counts":
        print("dropped", dict(dropped))
        for s in sea:
            print(s, len(sea[s]), "whales", sum(map(len, sea[s].values())), "fixes")
        z = np.zeros(len(rows), complex)
        _, v, d = angles(sea, rows)
        print(len(rows), "moments,", len(set(zip(grp, day))), "days of groups,", len(set(grp)), "groups")
        for g, n, m, _, _ in tally(z, grp, day):
            k = [i for i in range(len(rows)) if grp[i] == g]
            print(g, "days", n, "moments", m, "of", len(k), "whales", len({x for i in k for x in rows[i][1:3]}), "pairs", len({rows[i][1:3] for i in k}),
                  "dates", dt.date.fromordinal(719163 + min(day[i] for i in k)), dt.date.fromordinal(719163 + max(day[i] for i in k)),
                  "km %.2f m/s %.2f" % (np.median(d[k]), np.median(v[k])))
        lost = [g for g in set(grp) if g not in {x[0] for x in tally(z, grp, day)}]
        print("groups without a day of", LEAST, "moments:", len(lost), [sum(x == g for x in grp) for g in lost])
    elif what == "test":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 200
        for label, k in WORLDS[int(sys.argv[4]) if len(sys.argv) > 4 else 0::3 if len(sys.argv) > 4 else 1]:
            r = [trial(sea, rows, grp, day, 1000 + i, **k) for i in range(n)]
            c = collections.Counter(x[5] for x in r)
            print(f"{label:58s} score {np.mean([x[0] for x in r]):+.2f} sd {np.std([x[0] for x in r]):.2f}  "
                  + "  ".join(f"{w} {c[w] / n:.0%}" for w in ("SIDE BY SIDE", "NOT AS AT THE LANDER", "UNDECIDED"))
                  + f"  p<=.03 {np.mean([x[3] <= LIMIT for x in r]):.0%}  velocity axis {np.mean([x[6] for x in r]):+.2f}  steady pairs {np.nanmean([x[7] for x in r]):+.2f}"
                  + f"  km {np.mean([x[8] for x in r]):.1f}  m/s {np.mean([x[9] for x in r]):.2f}  in reach {np.mean([x[10] for x in r]):.0%}", flush=True)
    elif what == "score":
        report(sea, rows, grp, day, sys.argv[3] if len(sys.argv) > 3 else None)


A = 1.4   # km, spread of one whale's place in the wide direction
WORLDS = [
    ("no rank, places last 6 h", dict(along=A, across=A, stick=False)),
    ("no rank, places last 2 days", dict(along=A, across=A, stick=False, keep=48.)),
    ("no rank, places and course last 2 days", dict(along=A, across=A, stick=False, keep=48., course=48.)),
    ("no rank, places last 2 days and turn with the group", dict(along=A, across=A, keep=48.)),
    ("each group keeps a shape at its own random angle", dict(along=.33 * A, across=A, keep=48., fixed=True)),
    ("rank as at the lander (true -0.45)", dict(along=.38 * A, across=A)),
    ("rank as at the lander, places last 1 day", dict(along=.38 * A, across=A, keep=24.)),
    ("rank as in the lander's first season (true -0.28)", dict(along=.56 * A, across=A)),
    ("half of the lander's rank (true -0.21)", dict(along=.65 * A, across=A)),
    ("weak rank (true -0.15)", dict(along=.74 * A, across=A)),
    ("rank as at the lander, course lasts 2 h", dict(along=.38 * A, across=A, course=2.)),
    ("no places kept, courses wander, speeds alike", dict(along=0, across=0, free=(15, .03))),
    ("no places kept, courses and speeds wander alike", dict(along=0, across=0, free=(15, .2))),
    ("in line (true +0.45)", dict(along=A, across=.38 * A)),
    ("artefact: no rank, clocks wrong by 10 min", dict(along=A, across=A, stick=False, late=10.)),
    ("artefact: no rank, a narrow corridor", dict(along=A, across=A, stick=False, corridor=True)),
    ("artefact: no rank, GPS error 0.4 km", dict(along=A, across=A, stick=False, error=.4)),
    ("artefact: rank -0.45, clocks wrong by 10 min", dict(along=.38 * A, across=A, late=10.)),
    ("artefact: rank -0.45, GPS error 0.4 km", dict(along=.38 * A, across=A, error=.4)),
]

if __name__ == "__main__":
    main()
