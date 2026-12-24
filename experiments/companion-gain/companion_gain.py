"""A companion has just come up, or just gone down. Will this sperm whale do the same within ten minutes, and how much does knowing help?

    python -I companion_gain.py INPUTS --counts       whales, dates, hours and cases; no outcome
    python -I companion_gain.py INPUTS --simulate N   the whole rule on N made-up seas of each kind
    python -I companion_gain.py INPUTS --mirror       the gain with time turned round, on made-up seas
    python -I companion_gain.py INPUTS --beaked       the same rule on beaked whales that are known to dive in step
    python -I companion_gain.py INPUTS --score        the planned score and every planned row

INPUTS holds the files of inputs.sha256. Rules: plan.md. NumPy and SciPy only.
"""
import collections
import csv
import datetime as dt
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AHEAD, STEP = 10, 1                       # minutes: how far ahead we forecast, and how often
SURFACE, DEEP, KM = 10.0, 200.0, 10.0     # a deep dive leaves 10 m and passes 200 m; companions are within 10 km
OWN_RIDGE, CUE_RIDGE = 3.0, 2.0          # penalties, the first on standardised columns
MARGIN = 5.0                              # per cent of the squared error: a gain that is surely less is too small to matter
SHIFT = (30, 120)                         # minutes by which the companion is moved for the comparison
DRAWS, BOOT, SEED = 999, 10000, 20261224
LONG_REST = 30.0                          # minutes: longer rests count as this long in the mean
UTC = dt.timezone.utc

# seconds on the clock of the first tag of the date, and the seconds each tag was on the whale (deployments.csv, T-1229, T-2023)
DOMINICA = {"sw14_106a": (0, 9925, 30598), "sw14_106b": (12898, 0, 32117), "sw14_114a": (0, 3050, 27988), "sw14_114b": (4286, 0, 23339),
            "sw14_119a": (0, 697, 33363), "sw14_119b": (1870.17, 0, 31572), "sw15_078a": (0, 0, 35538), "sw15_078b": (1224.22, 642, 18930),
            "sw15_078c": (2466.84, 0, 16346), "sw15_090a": (0, 0, 36851), "sw15_090b": (1449.72, 0, 32423), "sw15_091a": (0, 0, 31504),
            "sw15_091b": (2011.47, 5373, 29500), "sw15_100a": (0, 0, 20510), "sw15_100b": (2751, 0, 33917)}
BAHAMAS = {"bah12": ["111665", "111666"], "bah13": ["111671", "111673"]}


def checked(folder, name):
    known = {b: a for a, b in (x.split(maxsplit=1) for x in (HERE / "inputs.sha256").read_text().splitlines())}
    f = Path(folder) / name
    with open(f, "rb") as h:
        if hashlib.file_digest(h, "sha256").hexdigest() != known[name]:
            raise SystemExit(f"another version of {name}")
    return f


class Whale:
    """Minute by minute: is it on a deep dive, since when, how deep. Unknown minutes are NaN."""

    def __init__(self, name, group, t0, down, since, z=None, v=None, dives=None, rests=None):
        self.name, self.group, self.t0 = name, group, int(t0)         # t0 in minutes
        self.down, self.since = down, since                           # 1 down, 0 not, NaN unknown; minutes since that began
        n = len(down)
        self.z = np.full(n, np.nan) if z is None else z
        self.v = np.full(n, np.nan) if v is None else v
        self.dives, self.rests = dives, rests                         # (end minute, length) of the complete ones
        self.x = self.y = None                                        # position each minute, km


def from_spells(name, group, t0, n, spells, z=None, v=None):
    """spells: (start, end, 1 down or 0 not, start seen, end seen) in minutes from t0"""
    down, since = np.full(n, np.nan), np.full(n, np.nan)
    m = np.arange(n)
    D, R = [], []
    for a, b, s, seen, ended in spells:
        k = (m >= a) & (m < b)
        down[k] = s
        if seen:
            since[k] = m[k] - a
        if seen and ended:
            (D if s else R).append((b, b - a))
    return Whale(name, group, t0, down, since, z, v, D, R)


def from_depth(name, group, t, z):
    """t in seconds, once a second (gaps hold the last depth, 10 minutes or more are unknown)"""
    s = np.round(t).astype(int)
    every = np.arange(s[0], s[-1] + 1)
    j = np.searchsorted(s, every, "right") - 1
    q = np.asarray(z, float)[j]
    q[every - s[j] > 600] = np.nan
    e = np.flatnonzero(np.diff(np.r_[0, (np.nan_to_num(q) >= SURFACE).astype(int), 0]))
    cut = [(a, b) for a, b in zip(e[::2], e[1::2]) if np.nanmax(q[a:b]) >= DEEP]
    n = len(q) // 60
    spells, last = [], None
    for a, b in cut:
        A, B = a / 60, b / 60
        spells.append((last if last is not None else 0, A, 0, last is not None, True))
        spells.append((A, B, 1, a > 0, b < len(q)))
        last = B
    spells.append((last if last is not None else 0, n, 0, last is not None, False))
    m = np.arange(n) * 60
    speed = np.full(n, np.nan)
    speed[1:] = (q[m[1:]] - q[m[1:] - 60]) / 60
    w = from_spells(name, group, s[0] // 60, n, spells, q[m], speed)
    w.down[np.isnan(q[m])] = np.nan
    return w


def dominica(folder):
    from scipy.io import loadmat
    out = []
    for tag, (add, on, off) in DOMINICA.items():
        m = loadmat(checked(folder, f"S06-depth/{tag}prh10.mat"), variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        s = np.arange(int(on), min(int(off), int((len(p) - 1) / fs)))
        t = s + (np.where(s > 6432, 11.23, 0) if tag == "sw15_091a" else 0) + add
        out.append(from_depth(tag, "dom" + tag[2:8], t, p[np.round(s * fs).astype(int)]))
    return out


def seconds(s, day={}):
    if s[:10] not in day:
        day[s[:10]] = dt.datetime.fromisoformat(s[:10]).replace(tzinfo=UTC).timestamp()
    return day[s[:10]] + int(s[11:13]) * 3600 + int(s[14:16]) * 60 + float(s[17:])


def gulf(folder):
    z = zipfile.ZipFile(checked(folder, "irvine-goc/accessory.csv.zip"))
    name = next(x for x in z.namelist() if x.endswith("accessory.csv") and "MACOSX" not in x)
    rows = csv.reader(io.TextIOWrapper(z.open(name), "utf-8"))
    head = next(rows)
    w, t, v = (head.index(k) for k in ("individual-local-identifier", "timestamp", "bar:barometric-depth"))
    raw = collections.defaultdict(lambda: ([], []))
    for r in rows:
        if r[v] and r[t][:4] == "2007":
            raw[r[w]][0].append(seconds(r[t]))
            raw[r[w]][1].append(-float(r[v]))
    fixes = collections.defaultdict(list)
    with open(checked(folder, "irvine-goc-gps/gps.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r["manually-marked-outlier"].lower() != "true" and r["location-lat"] and float(r["gps:satellite-count"] or 0) >= 5:
                fixes[r["individual-local-identifier"]].append((seconds(r["timestamp"][:23]), (float(r["location-long"]) + 111.5) * 98.6,
                                                                (float(r["location-lat"]) - 27.5) * 111.195))
    out = []
    for k, (a, b) in sorted(raw.items()):
        a, b = np.array(a), np.array(b)
        i = np.argsort(a)
        a, b = a[i], b[i]
        u, c = np.unique(b[b < 6], return_counts=True)
        q = from_depth(k, "gulf07", a, b - u[c.argmax()])
        f = np.array(sorted(fixes[k]))
        m = (q.t0 + np.arange(len(q.down))) * 60
        j = np.searchsorted(f[:, 0], m).clip(1, len(f) - 1)
        far = f[j, 0] - f[j - 1, 0] > 4 * 3600
        q.x, q.y = (np.where(far, np.nan, np.interp(m, f[:, 0], f[:, c], np.nan, np.nan)) for c in (1, 2))
        out.append(q)
    return out


def from_log(name, group, rows, deep):
    """rows of a dive log: (start s, end s, what, depth), sorted; 'message' rows say what was received"""
    t0 = int(rows[0][0] // 60)
    n = int(max(r[1] for r in rows) // 60) - t0 + 1
    blocks = []                                                       # stretches without a gap
    for a, b, what, _ in rows:
        if what == "Message":
            if blocks and a - blocks[-1][1] <= 120:
                blocks[-1][1] = max(b, blocks[-1][1])
            else:
                blocks.append([a, b])
    spells = []
    for lo, hi in blocks:
        cut = [(a, b) for a, b, what, z in rows if what == "Dive" and z >= deep and a >= lo - 60 and b <= hi + 60]
        last, seen = lo, False
        for a, b in cut:
            if a > last:
                spells.append((last / 60 - t0, a / 60 - t0, 0, seen, True))
            spells.append((a / 60 - t0, b / 60 - t0, 1, True, True))
            last, seen = b, True
        spells.append((last / 60 - t0, hi / 60 - t0, 0, seen, False))
    return from_spells(name, group, t0, n, spells)


def bahamas(folder):
    stamp = lambda s: dt.datetime.strptime(s, "%m/%d/%Y %H:%M").replace(tzinfo=UTC).timestamp()
    rows = collections.defaultdict(list)
    with open(checked(folder, "joyce-bahamas-4989990/BEHAV.csv"), newline="") as f:
        for r in csv.DictReader(f):
            z = float(r["DepthMin"]) if r["DepthMin"] not in ("", "NA") else 0
            rows[r["Ptt"]].append((stamp(r["Start"]), stamp(r["End"]), r["What"], z))
    return [from_log(k, g, sorted(rows[k], key=lambda r: (r[0], r[2] != "Message")), DEEP) for g, v in BAHAMAS.items() for k in v]


def beaked(folder):
    """tags 54, 55, 56 and 67, 68: the adult males that Cioffi et al. 2021 found diving in step. Deep: 800 m, their hunting dives."""
    rows = collections.defaultdict(list)
    with open(checked(folder, "cioffi-zc-sync/zcsync_behavior.csv"), newline="") as f:
        for r in csv.DictReader(f):
            z = float(r["DepthMean"]) if r["DepthMean"] not in ("", "NA") else 0
            rows[r["DeployID"]].append((float(r["Start"]), float(r["End"]), r["What"], z))
    team = {"ZcTag054": "zcA", "ZcTag055": "zcA", "ZcTag056": "zcA", "ZcTag067": "zcI", "ZcTag068": "zcI"}
    return [from_log(k, g, sorted(rows[k], key=lambda r: (r[0], r[2] != "Message")), 800.0) for k, g in team.items()]


# ---------------------------------------------------------------- the two forecasts

def typical(w, prior):
    """length of its usual dive and rest at each minute, from complete ones already over; the training mean counts as two"""
    n, out = len(w.down), []
    for past, (mean, cap) in ((w.dives, prior[0]), (w.rests, prior[1])):
        use, last = np.full(n, float(mean)), np.full(n, float(mean))
        tot, k = 2.0 * mean, 2
        for end, length in sorted(past):
            tot, k = tot + min(length, cap), k + 1
            use[int(np.ceil(end)):] = tot / k
            last[int(np.ceil(end)):] = min(length, cap)
        out += [use, last]
    return out


def priors(W):
    """mean length of dives and rests over whales, long rests cut at LONG_REST"""
    d = np.mean([np.mean([x for _, x in w.dives]) for w in W if w.dives])
    r = np.mean([np.mean([min(x, LONG_REST) for _, x in w.rests]) for w in W if w.rests])
    return (d, 120.0), (r, LONG_REST)


def own_columns(w, prior):
    dive, dive1, rest, rest1 = typical(w, prior)
    e, z, v = np.nan_to_num(w.since), np.nan_to_num(w.z), np.nan_to_num(w.v)
    some = (~np.isnan(w.z)).astype(float)
    r, q = e / dive, e / rest
    h = lambda x, k: np.maximum(x - k, 0)
    D = [r, h(r, .5), h(r, .7), h(r, .85), h(r, 1), h(r, 1.2), dive1 / dive - 1, some, some * (v < -.5), some * (v > .5), some * z / 500, some * (v < -.5) * z / 500]
    U = [q, h(q, .5), h(q, 1), h(q, 1.5), h(q, 2.5), h(q, 4), rest1 / rest - 1, dive1 / dive - 1, dive1 / 40, some, some * (z > SURFACE), some * (v > .5)]
    return np.stack(D, 1), np.stack(U, 1)


def fit(X, y, ridge, offset=None, intercept=True):
    """logistic regression with a ridge on every column but the first constant one"""
    X = np.c_[np.ones(len(X)), X] if intercept else X
    pen = np.full(X.shape[1], ridge)
    if intercept:
        pen[0] = 1e-6
    b, o = np.zeros(X.shape[1]), 0 if offset is None else offset
    for _ in range(12):
        p = 1 / (1 + np.exp(-np.clip(X @ b + o, -30, 30)))
        g = X.T @ (y - p) - pen * b
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen), g)
        b += step
        if np.abs(step).max() < 1e-4:
            break
    return b


def near(a, b, i, j, km=None):
    """within 10 km at that minute; tags put on side by side without positions count as near"""
    if a.x is None or b.x is None:
        return np.ones(len(i), bool)
    with np.errstate(invalid="ignore"):
        return np.hypot(a.x[i] - b.x[j], a.y[i] - b.y[j]) <= (km or KM)


class Table:
    """one row for each whale and forecast time at which it and at least one companion near it are known"""

    def __init__(self, W, by="block", ahead=AHEAD, skip=0):
        self.W, self.by = W, by                                       # what is left out at a time: a date, or a whole encounter
        self.mate = {i: [j for j, c in enumerate(W) if j != i and c.group == w.group] for i, w in enumerate(W)}
        G, I, M, Y, S, B = [], [], [], [], [], []
        for i, w in enumerate(W):
            m = np.arange(skip, len(w.down) - ahead, STEP)
            nxt = np.stack([w.down[m + a] for a in range(1, ahead + 1)], 1)
            turned, unknown = (nxt == 1 - w.down[m][:, None]), np.isnan(nxt)
            first = np.where(turned.any(1), turned.argmax(1), ahead)
            ok = ~np.isnan(w.since[m]) & (np.where(unknown.any(1), unknown.argmax(1), ahead + 1) > first - (first == ahead))
            ok &= self.known(i, m)
            m, change = m[ok], turned.any(1)[ok].astype(float)
            G += [w.group] * len(m)
            I.append(np.full(len(m), i)); M.append(m); Y.append(change); S.append(w.down[m])
            B += [f"{w.group} {(w.t0 + x) // 1440}" for x in m] if w.group[:3] != "dom" else [w.group] * len(m)
        self.group, self.i, self.m, self.y, self.s, self.block = np.array(G), np.concatenate(I), np.concatenate(M), np.concatenate(Y), np.concatenate(S), np.array(B)

    def known(self, i, m):
        """minutes m of whale i at which a companion within reach is on record and its last move was seen"""
        a, ok = self.W[i], np.zeros(len(m), bool)
        for j in self.mate[i]:
            b = self.W[j]
            k = m + a.t0 - b.t0
            c = np.clip(k, 0, len(b.down) - 1)
            ok |= (k == c) & near(a, b, m, c) & ~np.isnan(b.since[c])
        return ok

    def own(self):
        """held-out own forecast (log odds) for every row, the group of the row left out, and the same inside training"""
        self.fold, self.left = {}, self.block if self.by == "block" else self.group
        prior = priors(self.W)                                        # two means, the only numbers that see every date
        cols = [own_columns(w, prior) for w in self.W]
        for g in np.unique(self.left):
            L = np.zeros(len(self.y))
            for s in (0, 1):
                X = np.zeros((len(self.y), cols[0][1 - s].shape[1]))
                for i in range(len(self.W)):
                    k = self.i == i
                    X[k] = cols[i][1 - s][self.m[k]]
                k = self.s == s
                tr = k & (self.left != g)
                mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
                b = fit((X[tr] - mu) / sd, self.y[tr], OWN_RIDGE)
                L[k] = np.clip(b[0] + (X[k] - mu) / sd @ b[1:], -8, 8)
            self.fold[g] = L
        self.p0 = np.zeros(len(self.y))
        for g, L in self.fold.items():
            k = self.left == g
            self.p0[k] = 1 / (1 + np.exp(-L[k]))


def shifts(W, rng, lo=SHIFT[0], hi=SHIFT[1]):
    return rng.integers(lo, hi + 1, len(W)) * rng.choice([-1, 1], len(W))


# ---------------------------------------------------------------- the moments after a companion's move

def cases(T, shift=None, wait=0, km=None, tell=False):
    """rows of T at which a companion has just changed and this whale is still in the state the companion has left.

    kind 1: it came up and this one is down. kind 0: it went down and this one is not. One case for each whale and each move of a
    companion within reach. The forecast is made at the first whole minute after the move, or `wait` minutes later."""
    if not hasattr(T, "at"):
        T.at = {(i, m): r for r, (i, m) in enumerate(zip(T.i.tolist(), T.m.tolist()))}
    R, K, J, lost = [], [], [], collections.Counter()
    for i, a in enumerate(T.W):
        for j in T.mate[i]:
            b = T.W[j]
            for s in (1, 0):
                e = np.flatnonzero((b.down[1:] == 1 - s) & (b.down[:-1] == s)) + 1
                m = e + b.t0 - a.t0 - (0 if shift is None else int(shift[j]))
                m = m[(m >= 0) & (m + wait < len(a.down))]
                m = m[near(a, b, m, np.clip(m + a.t0 - b.t0, 0, len(b.down) - 1), km)] + wait
                for x in m.tolist():
                    r = T.at.get((i, x))
                    if r is None:
                        lost["this whale or its next minutes unknown"] += 1
                    elif T.s[r] != s:
                        lost["this whale already in the new state"] += 1
                    else:
                        R.append(r); K.append(s); J.append(j)
    out = np.array(R, int), np.array(K, int), np.array(J, int)
    return (*out, lost) if tell else out


def forecasts(T, R, K, slope=False):
    """own forecast, and the same with one number added to its log odds for each kind of move, learned on the other dates"""
    y, p0 = T.y[R], T.p0[R]
    p1, size = p0.copy(), {0: [], 1: []}
    for g, L in T.fold.items():
        te = T.left[R] == g
        if not te.any():
            continue
        for s in (0, 1):
            tr, k = ~te & (K == s), te & (K == s)
            if tr.sum() < 5 or not k.any():
                continue
            f = lambda q: np.c_[np.ones(len(q)), L[q]] if slope else np.ones((len(q), 1))
            b = fit(f(R[tr]), y[tr], CUE_RIDGE, L[R[tr]], intercept=False)
            p1[k] = 1 / (1 + np.exp(-(L[R[k]] + f(R[k]) @ b)))
            size[s].append(b[0])
    return y, p0, p1, size


def tally(T, shift=None, keep=None, wait=0, km=None, slope=False):
    """sums by date: squared error of the own forecast, what the cue takes off it, wrong own forecasts, wrong ones avoided, cases"""
    R, K, J = cases(T, shift, wait, km)
    y, p0, p1, size = forecasts(T, R, K, slope)
    k = np.ones(len(R), bool) if keep is None else keep(T, R, K)
    a = lambda v: np.bincount(T.date[R[k]], v[k], T.dates)
    w0, w1 = (p0 >= .5) != (y > .5), (p1 >= .5) != (y > .5)
    return np.array([a((p0 - y) ** 2), a((p0 - y) ** 2 - (p1 - y) ** 2), a(w0 * 1.), a(w0 * 1. - w1), a(np.ones(len(y)))]), (R, K, J, y, p0, p1, size)


def rule(T, rng, draws=DRAWS, boot=BOOT, move=shifts, alike=False, **how):
    """the gain from the companion's real moves less the gain from the same moves put at other times"""
    if not hasattr(T, "p0"):
        T.own()
    _, T.date = np.unique(T.block, return_inverse=True)
    T.dates = T.date.max() + 1
    A, raw = tally(T, **how)
    M = np.array([tally(T, move(T.W, rng), **how)[0] for _ in range(draws)])
    if alike:                                                         # every date with 10 cases or more counts the same
        use = A[4] >= 10
        A, M = (np.where(use, S / np.maximum(S[..., 4:, :], 1), 0) for S in (A, M))
    gain = lambda S: 100 * S[..., 1, :].sum(-1) / S[..., 0, :].sum(-1)
    wrong = lambda S: 100 * S[..., 3, :].sum(-1) / S[..., 4, :].sum(-1)
    m = M.mean(0)
    C = rng.integers(0, T.dates, (boot, T.dates))
    draw = lambda S: np.moveaxis(S[:, C], 1, 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        g, w = gain(draw(A)) - gain(draw(m)), wrong(draw(A)) - wrong(draw(m))
        null = gain(M)
    out = {"cases": len(raw[0]) if alike else int(A[4].sum()), "dates": int((A[4] > 0).sum()), "own wrong": 100 * A[2].sum() / A[4].sum(), "real": gain(A), "moved": null.mean(),
           "gain": gain(A) - null.mean(), "range": np.nanpercentile(g, [2.5, 97.5]), "p": (1 + (null >= gain(A)).sum()) / (draws + 1),
           "wrong": wrong(A) - wrong(M).mean(), "wrong range": np.nanpercentile(w, [2.5, 97.5]), "sums": A, "moved sums": m, "raw": raw}
    lo, hi = out["range"]
    seen = out["p"] <= .025 and lo > 0
    out["verdict"] = ("HELPS, BUT LITTLE" if seen else "TOO SMALL TO MATTER") if hi < MARGIN else ("HELPS" if seen and out["gain"] >= MARGIN else "UNDECIDED")
    return out


def backwards(W):
    """the same records with time turned round: a companion's later move, and what this whale had done ten minutes before"""
    out = []
    for w in W:
        n, d = len(w.down), w.down[::-1]
        e = np.flatnonzero(np.r_[True, (d[1:] != d[:-1]) & ~(np.isnan(d[1:]) & np.isnan(d[:-1])), True])
        sp = [(x, y, d[x], x > 0 and not np.isnan(d[x - 1]), y < n and not np.isnan(d[y])) for x, y in zip(e, e[1:]) if not np.isnan(d[x])]
        u = from_spells(w.name, w.group, -(w.t0 + n - 1), n, sp, w.z[::-1], -w.v[::-1])
        if w.x is not None:
            u.x, u.y = w.x[::-1], w.y[::-1]
        out.append(u)
    return out


# ---------------------------------------------------------------- made-up whales

def pieces(w):
    """a whale's own cycles: minutes of one dive and the rest after it, as (down, z, v), only whole and known ones"""
    d = w.down
    on = np.flatnonzero((d[1:] == 1) & (d[:-1] == 0)) + 1
    out = []
    for a, b in zip(on, on[1:]):
        if not np.isnan(d[a:b]).any():
            out.append((d[a:b], w.z[a:b], w.v[a:b]))
    return out


def world(W, rng, react=0.0, step=0.0, shared=False, order_kept=False, wave=False, late=0):
    """the same whales, dates, coverage and positions; every whale deals its own cycles anew.

    react: chance that a whale answers. A companion comes up: one that has done 30% of its usual dive turns up. A companion goes
    down: one that has rested 3 minutes goes too. Both 1 to 5 minutes later, or `late` minutes more. step: chance that a whale which
    goes down within 10 minutes of a companion comes up with it, up to 3 minutes later. shared: everybody rests for 30 to 60 minutes
    at common times, every 4 to 8 hours, begun up to 15 minutes apart, and nobody answers. order_kept: the cycles keep their real
    order and only begin at another one. wave: long and short dives come at the same hours for all, and nobody answers."""
    out = []
    pool = {}
    for w in W:
        p = pieces(w)
        if len(p) < 4:                                                # few whole cycles: borrow from the whales of the same archive
            p = p + [c for x in W if x.group[:3] == w.group[:3] and x is not w for c in pieces(x)]
        pool[w.name] = p
    for g in dict.fromkeys(w.group for w in W):
        team = [w for w in W if w.group == g]
        lo, hi = min(w.t0 for w in team), max(w.t0 + len(w.down) for w in team)
        D = np.zeros((len(team), hi - lo)); Z = np.full_like(D, np.nan); V = np.full_like(D, np.nan)
        deal = lambda n: list(np.roll(np.arange(n), rng.integers(n))[::-1]) if order_kept else list(rng.permutation(n))
        order = [deal(len(pool[w.name])) for w in team]
        size = [np.array([c[0].sum() for c in pool[w.name]]) for w in team]
        rank = [np.argsort(np.argsort(v)) / max(len(v) - 1, 1) for v in size]
        turn, start = rng.uniform(240, 600), rng.uniform(0, 600)
        now, pos, when = [None] * len(team), [0] * len(team), [None] * len(team)
        with_ = [None] * len(team)
        mean = [np.mean([c[0].sum() for c in pool[w.name]]) for w in team]
        pause = [np.zeros(hi - lo, bool) for _ in team]
        if shared:
            t = rng.integers(0, 360)
            while t < hi - lo:
                n = rng.integers(30, 61)
                for i in range(len(team)):
                    a = max(t + rng.integers(-15, 16), 0)
                    pause[i][a:a + n] = True
                t += rng.integers(240, 480)
        for i in range(len(team)):
            now[i] = pool[team[i].name][order[i].pop()]
            pos[i] = rng.integers(0, len(now[i][0]))
        for t in range(hi - lo):
            for i in range(len(team)):
                c = now[i]
                if when[i] == t:                                      # it acts on what its companion did
                    when[i] = None
                    k = int(c[0].sum())
                    if pos[i] < k:
                        pos[i] = max(pos[i], k - 6)
                    else:
                        pos[i] = len(c[0])
                if pos[i] >= len(c[0]):
                    if pause[i][t]:
                        D[i, t] = 0
                        continue
                    if not order[i]:
                        order[i] = deal(len(pool[team[i].name]))
                    pick = order[i].pop()
                    if wave:                                          # of four of its cycles, the one whose length suits the hour
                        four = rng.integers(0, len(rank[i]), 4)
                        pick = four[np.abs(rank[i][four] - .5 - .5 * np.sin(2 * np.pi * (t + start) / turn)).argmin()]
                    now[i] = c = pool[team[i].name][pick]
                    pos[i], with_[i] = 0, None
                    if step and rng.random() < step:
                        near_ = [j for j in range(len(team)) if j != i and t and D[j, t - 1] == 1 and pos[j] <= 10]
                        with_[i] = near_[0] if near_ else None
                if with_[i] is not None and c[0][pos[i]] == 1:        # in step: it stays down until the other has come up
                    if D[with_[i], t - 1] == 1 and pos[i] == int(c[0].sum()) - 6:
                        pos[i] -= 1
                    elif D[with_[i], t - 1] == 0:
                        pos[i], with_[i] = max(pos[i], int(c[0].sum()) - rng.integers(1, 4)), None
                D[i, t], Z[i, t], V[i, t] = c[0][pos[i]], c[1][pos[i]], c[2][pos[i]]
                pos[i] += 1
            if react and t:
                for i in range(len(team)):
                    if when[i] is None:
                        for j in range(len(team)):
                            if j != i and D[j, t] != D[j, t - 1] and D[i, t] != D[j, t] and rng.random() < react:
                                k = int(now[i][0].sum())
                                if (D[i, t] and pos[i] > .3 * mean[i]) or (not D[i, t] and pos[i] - k >= 3):
                                    when[i] = t + late + rng.integers(1, 6)
        for i, w in enumerate(team):
            a = w.t0 - lo
            d = D[i, a:a + len(w.down)]
            e = np.flatnonzero(np.r_[True, np.diff(d) != 0, True])
            hole = np.isnan(w.down)
            sp = []
            for x, y in zip(e, e[1:]):                                # what the tag did not report stays unknown
                k = np.flatnonzero(~hole[x:y])
                for r in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1) if len(k) else []:
                    sp.append((x + r[0], x + r[-1] + 1, d[x], r[0] == 0 and x > 0 and not hole[x - 1], r[-1] == y - x - 1 and y < len(d) and not hole[min(y, len(d) - 1)]))
            some = ~np.isnan(w.z).all()
            u = from_spells(w.name, w.group, w.t0, len(d), sp, Z[i, a:a + len(d)] if some else None, V[i, a:a + len(d)] if some else None)
            if some:
                u.z = np.where(np.isnan(u.z), 0, u.z); u.v = np.nan_to_num(u.v)
            u.x, u.y = w.x, w.y
            out.append(u)
    return out


WORLDS = {"no link, cycles dealt": {}, "no link, order kept": dict(order_kept=True), "no link, shared rests": dict(shared=True), "no link, shared long dives": dict(wave=True),
          "answers 1 in 4": dict(react=.25), "answers 1 in 3": dict(react=1 / 3), "answers 1 in 2": dict(react=.5), "in step 1 in 2": dict(step=.5), "in step always": dict(step=1.0)}


def one(job):
    W, name, seed = job
    rng = np.random.default_rng(seed)
    r = rule(Table(world(W, rng, **WORLDS[name])), rng, 99, 1000)
    return r["verdict"], r["p"] <= .025 and r["range"][0] > 0, r["gain"], *r["range"], r["wrong"], r["own wrong"], r["cases"]


def simulate(W, rounds):
    from multiprocessing import get_context
    print(f"{rounds} made-up seas of each kind, 99 moved copies, 1,000 redraws of the dates")
    print(f"{'made-up sea':27s} {'help seen':>9s} {'HELPS':>6s} {'LITTLE':>6s} {'TOO SMALL':>9s} {'UNDEC.':>6s}   gain % (middle 90%)      half range  wrong fewer/100  own wrong/100  cases")
    with get_context("spawn").Pool(3) as pool:
        for n in WORLDS:
            R = pool.map(one, [(W, n, SEED + 1000 * i + 7) for i in range(rounds)], chunksize=4)
            v, g = [r[0] for r in R], np.array([r[2] for r in R])
            f = lambda x: np.mean([a == x for a in v])
            print(f"{n:27s} {np.mean([r[1] for r in R]):9.1%} {f('HELPS'):6.0%} {f('HELPS, BUT LITTLE'):6.0%} {f('TOO SMALL TO MATTER'):9.0%} {f('UNDECIDED'):6.0%}"
                  f"   {g.mean():+5.1f} ({np.percentile(g, 5):+5.1f} to {np.percentile(g, 95):+5.1f})   {np.mean([(r[4] - r[3]) / 2 for r in R]):6.1f}"
                  f"      {np.mean([r[5] for r in R]):+6.2f}         {np.mean([r[6] for r in R]):5.1f}       {np.mean([r[7] for r in R]):5.0f}", flush=True)


def mirror(W, rounds=25):
    """how much of the gain is left with time turned round, in made-up seas"""
    for n in ("answers 1 in 2", "in step 1 in 2", "in step always"):
        A = []
        for i in range(rounds):
            rng = np.random.default_rng(100 + i)
            V = world(W, rng, **WORLDS[n])
            A.append([rule(Table(x), rng, 20, 200)["gain"] for x in (V, backwards(V))])
        A = np.array(A)
        print(f"{n:16s} gain forward {A[:, 0].mean():+.1f}, backward {A[:, 1].mean():+.1f}, share left: middle 90% {np.percentile(A[:, 1] / A[:, 0], 5):.2f} to {np.percentile(A[:, 1] / A[:, 0], 95):.2f}", flush=True)


# ---------------------------------------------------------------- output

def load(folder):
    return dominica(folder) + gulf(folder) + bahamas(folder)


def line(name, r):
    print(f"{name:52s} {r['cases']:6d} {r.get('dates', 0):4d}  {r['own wrong']:5.1f}  {r['gain']:+6.1f} ({r['range'][0]:+5.1f} to {r['range'][1]:+5.1f})  p {r['p']:.3f}"
          f"   {r['wrong']:+5.2f} ({r['wrong range'][0]:+5.2f} to {r['wrong range'][1]:+5.2f})   {r.get('verdict', '')}", flush=True)


HEAD = f"{'':52s} {'cases':>6s} {'days':>4s}  wrong/100  gain, % of squared error        wrong forecasts fewer per 100"


def day(b):
    g, _, n = b.partition(" ")
    return f"{g} {dt.datetime.fromtimestamp(int(n) * 86400, UTC):%Y-%m-%d}" if n else g


def counts(W):
    T = Table(W)
    R, K, _ = cases(T)
    print(f"{'date':20s} {'whales':>6s} {'whale-hours':>11s} {'companion came up':>18s} {'companion went down':>20s}")
    for b in np.unique(T.block):
        k, q = T.block == b, T.block[R] == b
        print(f"{day(b):20s} {len(set(T.i[k])):6d} {k.sum() / 60:11.1f} {(q & (K == 1)).sum():18d} {(q & (K == 0)).sum():20d}")
    print(f"{'all':20s} {len(set(T.i)):6d} {len(T.y) / 60:11.1f} {(K == 1).sum():18d} {(K == 0).sum():20d}")


def score(W):
    rng = np.random.default_rng(SEED)
    T = Table(W)
    r = rule(T, rng)
    print(HEAD)
    line("PLANNED SCORE", r)
    R, K, J, y, p0, p1, size = r["raw"]
    for s, n in ((1, "companion came up"), (0, "companion went down")):
        k = K == s
        print(f"  {n}: {k.sum()} cases, followed {y[k].mean():.1%}, own forecast {p0[k].mean():.1%}, told {p1[k].mean():.1%}; added to the log odds {np.median(size[s]):+.2f} ({min(size[s]):+.2f} to {max(size[s]):+.2f})")
    print("  left out:", dict(cases(T, tell=True)[3]))
    usual = np.array([y[K == s].mean() for s in K])
    print(f"  the own forecast itself takes {100 * (1 - ((p0 - y) ** 2).sum() / ((usual - y) ** 2).sum()):.0f}% off the squared error of always naming the usual share")
    print("every date: cases, wrong by the own forecast, wrong ones avoided, % of squared error gained, the same for moved companions")
    A, m = r["sums"], r["moved sums"]
    for i, b in enumerate(np.unique(T.block)):
        if A[4][i]:
            print(f"  {day(b):20s} {A[4][i]:4.0f} {A[2][i]:4.0f} {A[3][i]:+4.0f} {100 * A[1][i] / A[0][i]:+6.1f} {100 * m[1][i] / m[0][i] if m[0][i] else np.nan:+6.1f}")
    few = dict(draws=199, boot=4000)
    print("planned rows, no vote" + "\n" + HEAD)
    line("after a companion came up", rule(T, rng, keep=lambda T, R, K: K == 1, **few))
    line("after a companion went down", rule(T, rng, keep=lambda T, R, K: K == 0, **few))
    line("the same moves moved by 10 to 30 min", rule(T, rng, move=lambda W, g: shifts(W, g, 10, 30), **few))
    line("companion of another day, same hour (gulf only)", rule(T, rng, 199, 4000, move=lambda W, g: 1440 * g.choice([-2, -1, 1, 2], len(W)), keep=lambda T, R, K: T.group[R] == "gulf07"))
    line("told three minutes later", rule(T, rng, wait=3, **few))
    line("companions within 5 km (gulf by satellite)", rule(T, rng, km=5.0, **few))
    line("one more number: how sure the own forecast was", rule(T, rng, slope=True, **few))
    for n, f in (("Dominica", "dom"), ("Gulf of California", "gul"), ("Bahamas", "bah")):
        line("cases of " + n, rule(T, rng, keep=lambda T, R, K, f=f: np.char.startswith(T.group[R].astype(str), f), **few))
        line("whales of " + n + " left out", rule(Table([w for w in W if w.group[:3] != f]), rng, **few))
    line("trained on other encounters, not only other dates", rule(Table(W, by="group"), rng, **few))
    line("without the first three hours of each record", rule(Table(W, skip=180), rng, **few))
    line("every date with 10 cases or more alike", rule(T, rng, alike=True, **few))
    line("within 5 minutes", rule(Table(W, ahead=5), rng, **few))
    line("within 15 minutes", rule(Table(W, ahead=15), rng, **few))
    line("time turned round", rule(Table(backwards(W)), rng, **few))
    one_out = [100 * ((np.delete(A[1], i).sum() / np.delete(A[0], i).sum()) - (np.delete(m[1], i).sum() / np.delete(m[0], i).sum())) for i in range(T.dates)]
    print(f"without any one date: gain {min(one_out):+.1f} to {max(one_out):+.1f}")


if __name__ == "__main__":
    folder, what = sys.argv[1], sys.argv[2]
    if what == "--beaked":
        LONG_REST = 150.0
        W, rng = beaked(folder), np.random.default_rng(SEED)
        T = Table(W)
        print("Cuvier's beaked whales, adult males tagged together, deep dives of 800 m\n" + HEAD)
        r = rule(T, rng, 199, 4000)
        line("after a companion's move", r)
        print("  left out:", dict(cases(T, tell=True)[3]))
    elif what == "--counts":
        counts(load(folder))
    elif what == "--simulate":
        simulate(load(folder), int(sys.argv[3]))
    elif what == "--mirror":
        mirror(load(folder))
    elif what == "--score":
        score(load(folder))
