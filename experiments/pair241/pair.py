"""One deployment, two controls: fixed tracks and a guarded chronological forecast."""

import sys
from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
import rdata
from scipy.special import expit

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
HOUR = 36000


def tick(h, m, s=0):
    return int(datetime(2019, 8, 29, h, m, s, tzinfo=UTC).timestamp() * 10)


CEE = tick(16, 43)
TEST = (tick(18, 58), tick(19, 2, 41))


def stamp(t):
    return datetime.fromtimestamp(t / 10, UTC).strftime("%d/%H:%M:%S")


class Track(NamedTuple):
    t: np.ndarray
    row: np.ndarray
    z: np.ndarray
    m: np.ndarray

    def prefix(self, i):
        return Track(self.t[: i + 1], self.row[: i + 1], self.z[: i + 1], self.m[:i])


def read(path):
    if sha256(Path(path).read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong data digest")
    src = rdata.read_rda(path)
    tbl = src["mtab"].copy()
    tbl["use"] = src["fitBool_baseline"]
    tracks = []
    for tag in ("sw19_241a", "sw19_241b"):
        f = tbl[tbl.ind == tag].sort_values("datetime")
        t, z, x = (
            f[["datetime", "depth_first", "BUZZ_pres"]]
            .to_numpy(float, na_value=np.nan)
            .T
        )
        ok = f.use.to_numpy(bool)
        ticks = np.rint(t * 10).astype(int)
        assert (np.diff(ticks) == 600).all() and max(abs(ticks - t * 10)) < 1e-4
        tracks.append(
            Track(
                ticks,
                f.index.to_numpy(int),
                np.where(ok, z, np.nan),
                np.where(ok & np.isfinite(x), x > 0, np.nan),
            )
        )
    return tuple(tracks)


def spans(a, b, drop=False):
    offset = (a.t[0] - b.t[0] + 299) // 600
    out = []
    for i in range(len(a.t) - 1):
        j = i + offset
        if not 0 <= j < len(b.t) - 1:
            continue
        if drop and any(t <= TEST[1] and t + 600 >= TEST[0] for t in (a.t[i], b.t[j])):
            continue
        z = (*a.z[i : i + 2], *b.z[j : j + 2])
        if np.isfinite((*z, a.m[i], b.m[j])).all() and min(z) >= 100:
            if out and i == out[-1][0] + out[-1][2]:
                k, l, n = out.pop()
                out.append((k, l, n + 1))
            else:
                out.append((i, j, 1))
    return out


def null(m, v, kind):
    if kind == "actual":
        return m
    phase = (v > 10).astype(int) - (v < -10).astype(int)
    group = {
        "any": np.zeros(len(m)),
        "phase": phase,
        "full": phase * 3 + 3 * np.arange(len(m)) // len(m),
    }[kind]
    q = np.empty(len(m))
    for g in np.unique(group):
        q[group == g] = m[group == g].mean()
    return q


def metrics(k, x, y):
    def norm(v):
        return v / v.sum()

    a, b = norm(x), norm(y)
    return np.array([a @ k @ b, (a - norm(1 - x)) @ k @ (b - norm(1 - y))])


KINDS = ("actual", "any", "phase", "full")


def profile(tag, i, n):
    z = tag.z[i : i + n + 1]
    m = tag.m[i : i + n]
    return (z[1:] + z[:-1]) / 2, [null(m, np.diff(z), kind) for kind in KINDS]


def cube(a, b, keep):
    pairs = [(profile(a, i, n), profile(b, j, n)) for i, j, n in keep]
    tab = np.empty((len(pairs), len(pairs), 4, 2))
    details = []
    for i, ((z, x), _) in enumerate(pairs):
        for j, (_, (d, y)) in enumerate(pairs):
            k = abs(z[:, None] - d) <= 100
            tab[i, j] = [metrics(k, u, v) for u, v in zip(x, y, strict=True)]
            if i == j:
                both = (x[0] * y[0]).astype(bool)
                free = [np.count_nonzero((u[-1] > 0) & (u[-1] < 1)) for u in (x, y)]
                details.append((*free, k.diagonal()[both].sum(), both.sum()))
    return tab, np.array(details)


def summary(tab, ix):
    sub = tab[np.ix_(ix, ix)]
    unit = np.eye(len(ix), dtype=bool)
    diag = sub[unit].mean(axis=0)
    other = sub[~unit].mean(axis=0) if len(ix) > 1 else np.full_like(diag, np.nan)
    e = diag[0] - diag[-1]
    return np.r_[
        diag[:, 0],
        e[0],
        other[0, 0],
        other[-1, 0],
        e[0] - other[0, 0] + other[-1, 0],
        diag[:, 1],
        e[1],
        other[0, 1],
        other[-1, 1],
        e[1] - other[0, 1] + other[-1, 1],
    ]


def fmt(x):
    return " ".join(f"{v:.7f}" for v in x)


def eligible(a, b, allruns):
    out = []
    for i, j, n in allruns:
        if all(2 <= f.sum() <= n - 2 for f in (a.m[i : i + n], b.m[j : j + n])):
            out.append((i, j, n))
    return out


def depths(a, b, verbose, drop=False):
    allruns = spans(a, b, drop)
    keep = eligible(a, b, allruns)
    tab, info = cube(a, b, keep)
    n = len(keep)
    ix = np.arange(n)
    minutes = sum(k for _, _, k in keep)
    movable = (info[:, :2] > 0).all(axis=1).sum()
    delta = tab[ix, ix, 0, 0] - tab[ix, ix, -1, 0]
    pos = (delta > 1e-12).sum()
    print(
        "runs kept minutes excluded-lengths:",
        len(allruns),
        n,
        minutes,
        ",".join(str(r[2]) for r in allruns if r not in keep),
    )
    print(
        "movable runs, free a/b, co-position hits/both, +/0/-:",
        movable,
        *info.sum(axis=0),
        pos,
        (abs(delta) <= 1e-12).sum(),
        (delta < -1e-12).sum(),
    )
    if verbose:
        print(
            "run day/time UTC(a, seconds floored) minutes a+ b+ freeA freeB sameHit both P11 any phase full delta S Sfull"
        )
        for r, (i, j, k) in enumerate(keep):
            m = tab[r, r]
            print(
                r + 1,
                stamp(a.t[i]),
                k,
                int(a.m[i : i + k].sum()),
                int(b.m[j : j + k].sum()),
                *info[r],
                fmt([*m[:, 0], delta[r], m[0, 1], m[-1, 1]]),
            )
        print("best/worst runs:", delta.argmax() + 1, delta.argmin() + 1)

    def report(name, rows):
        line = summary(tab, rows)
        if verbose or name == "all":
            print(name, len(rows), fmt(line))
        return line

    full = report("all", ix)
    first = report("first", ix[: n // 2])
    second = report("second", ix[n // 2 :])
    if verbose:
        report(
            "before",
            [
                r
                for r, (i, j, k) in enumerate(keep)
                if max(a.t[i + k], b.t[j + k]) <= CEE
            ],
        )
        report(
            "after",
            [r for r, (i, j, k) in enumerate(keep) if min(a.t[i], b.t[j]) >= CEE],
        )
    omit = np.array([report("omit-" + str(r + 1), ix[ix != r]) for r in ix])
    print(
        "omit min/max extra, min D:",
        fmt([omit[:, 4].min(), omit[:, 4].max(), omit[:, 7].min()]),
    )
    return (
        n >= 10 and movable * 2 >= n,
        full[4],
        bool(
            full[4] > 0.02
            and pos * 2 > n
            and min(first[4], second[4], omit[:, 4].min(), full[7]) > 0
        ),
    )


def history(k, i):
    z = k.z[i - 3 : i + 1]
    m = k.m[i - 3 : i]
    v = z[-1] - z[-2]
    age = 0
    while (
        age < min(i, 30) and k.z[i - age - 1] >= 100 and np.isfinite(k.m[i - age - 1])
    ):
        age += 1
    return (z[-1] / 1000, v / 100, abs(v) / 100, (z[-1] - z[0]) / 300, age / 30, *m)


def issue(b, a, i):
    t = b.t[i]
    j = np.searchsorted(a.t, t - 600, side="right") - 1
    if min(i, j) < 3 or t - a.t[j] >= 1200:
        return "edge"
    z = (*b.z[i - 3 : i + 1], *a.z[j - 3 : j + 1])
    if not np.isfinite((*z, *b.m[i - 3 : i], *a.m[j - 3 : j])).all():
        return "mask"
    if min(z) < 100:
        return "shallow"
    x, y = history(b, i), history(a, j)
    return j, (1.0, *x, *y[:-1], abs(b.z[i] - a.z[j]) / 500, y[-1])


def after(a, t):
    return np.searchsorted(a.t, t + 600, side="right")


class Case(NamedTuple):
    time: int
    key: tuple
    x: tuple
    y: float
    pre: float
    late: float


def enroll(b, a, role):
    out = []
    count = Counter()
    for i, t in enumerate(b.t):
        item = issue(b, a, i)
        j = np.searchsorted(a.t, t - 600, side="right") - 1
        assert item == issue(b.prefix(i), a.prefix(j), i)
        if isinstance(item, str):
            count[item] += 1
            continue
        j, x = item
        cue = int(x[-1])
        if not np.isfinite(b.m[i]):
            count[f"lost{cue}"] += 1
            continue
        r = after(a, t)
        pre = b.m[i - 5] if i >= 5 else np.nan
        assert t - 2400 < a.t[j] - 600 and (r == len(a.t) or a.t[r] > t + 600)
        out.append(
            Case(
                t,
                (role, b.row[i], a.row[j - 1]),
                x,
                b.m[i],
                pre,
                a.m[r] if r < len(a.t) else np.nan,
            )
        )
        count[f"known{cue}"] += 1
    assert sum(count.values()) == len(b.t)
    print(
        "receiver",
        role,
        "rows",
        len(b.t),
        *(
            f"{k}={count[k]}"
            for k in ["edge", "mask", "shallow", "lost0", "lost1", "known0", "known1"]
        ),
    )
    return out


def training(times, h):
    return times + 600 <= (h - 1) * HOUR


def fit(x, y):
    u = np.zeros(x.shape[1])
    penalty = np.eye(len(u))
    penalty[0, 0] = 0
    for _ in range(100):
        p = expit(x @ u)
        g = x.T @ (p - y) + penalty @ u
        if max(abs(g)) < 1e-9:
            return u
        u -= np.linalg.solve((x.T * (p * (1 - p))) @ x + penalty, g)
    raise ArithmeticError("unconverged fit")


def predict(rows):
    times = np.array([r.time for r in rows])
    y = np.array([r.y for r in rows])
    x = np.array([r.x for r in rows])
    out = []
    for h in np.unique(times // HOUR):
        train = training(times, h)
        if train.sum() < 40 or min(y[train].sum(), train.sum() - y[train].sum()) < 5:
            continue
        models = [fit(x[train, :k], y[train]) for k in (9, 17, 18)]
        for i in np.flatnonzero(times // HOUR == h):
            ph, pc, pf = [expit(x[i, : len(co)] @ co) for co in models]
            fake = expit(np.r_[x[i, :-1], rows[i].late] @ models[-1])
            out.append((rows[i], (ph, pc, pf, fake)))
    print("scored / insufficient training:", len(out), len(rows) - len(out))
    return out


def reduce(groups, values, omit=None):
    cells = {}
    for g, v in zip(groups, values, strict=True):
        if g[1] != omit:
            cells.setdefault(g, []).append(v)
    return np.mean(
        [
            np.mean(
                [np.mean(v, axis=0) for (r, _), v in cells.items() if r == tag], axis=0
            )
            for tag in sorted({k[0] for k in cells})
        ],
        axis=0,
    )


def forecast(a, b, verbose):
    scored = predict(enroll(a, b, "a")) + predict(enroll(b, a, "b"))
    rows, prob = zip(*scored, strict=True)
    prob = np.array(prob)
    groups = [(r.key[0], r.time // HOUR) for r in rows]
    times = np.array([r.time for r in rows])
    flag = np.array([r.x[-1] for r in rows])
    pre = np.array([r.pre for r in rows])
    y = np.array([r.y for r in rows])
    loss = -np.log2(np.where(y[:, None] > 0, prob, 1 - prob))
    common = np.isfinite(loss[:, -1])
    hrs = np.unique(times // HOUR)
    ok = True

    def report(name, mask, show=True, omit=None):
        cols = 4 if name.startswith("decoy") else 3
        stats = reduce(
            [g for g, take in zip(groups, mask, strict=True) if take],
            loss[mask, :cols],
            omit,
        )
        if show:
            print(
                name, mask.sum(), int(y[mask].sum()), fmt([*stats, stats[1] - stats[2]])
            )
        return stats

    def counts(tag, mask):
        print("outcome / rows; pre / common; outcome / common by cue", tag)
        for f in [0, 1]:
            sel = mask & (flag == f)
            old = sel & np.isfinite(pre)
            print(
                f,
                int(y[sel].sum()),
                sel.sum(),
                int(pre[old].sum()),
                old.sum(),
                int(y[old].sum()),
                old.sum(),
            )

    gains = []
    for tag in "ab":
        sel = np.array([g[0] == tag for g in groups])
        n = sel.sum()
        ok &= (
            n >= 100
            and min(flag[sel].sum(), n - flag[sel].sum()) >= 20
            and len(set(times[sel] // HOUR)) >= 4
            and common[sel].sum() >= 0.8 * n
        )
        if verbose:
            counts(tag, sel)
            for h in np.unique(times[sel] // HOUR):
                report(
                    "receiver-" + tag + "-" + stamp(h * HOUR),
                    sel & (times // HOUR == h),
                )
        val = report("receiver-" + tag, sel)
        gains.append(val[1] - val[2])
        report("decoy-" + tag, sel & common)
    allrows = np.ones(len(rows), bool)
    if verbose:
        counts("both", allrows)
        for name, mask in [("before", times + 600 <= CEE), ("after", times >= CEE)]:
            if mask.any():
                report(name, mask)
        win = loss[:, 2] - loss[:, 1]
        worst = win.argmax()
        r = rows[worst]
        print(
            "F vs C wins ties losses",
            sum(win < -1e-12),
            sum(abs(win) <= 1e-12),
            sum(win > 1e-12),
        )
        print(
            "worst receiver B-row A-row day/time cue y H C F late",
            *r.key,
            stamp(r.time),
            int(r.x[-1]),
            int(r.y),
            fmt(prob[worst]),
        )
    vals = report("all", allrows)
    late = report("decoy-common", common)
    omit = np.array(
        [report("omit-" + stamp(h * HOUR), times // HOUR != h, verbose, h) for h in hrs]
    )
    low = (omit[:, 1] - omit[:, 2]).min()
    print("omit C-F min/max", fmt([low, (omit[:, 1] - omit[:, 2]).max()]))
    keys = {r.key for r in rows}
    assert len(keys) == len(rows)
    return (
        ok,
        vals[1] - vals[2],
        bool(
            min(vals[:2]) - vals[2] >= 0.001 and min(*gains, low, late[3] - late[2]) > 0
        ),
        keys,
    )


def main(path):
    a, b = read(path)
    print(
        "profile rows: P11 then S; each actual any phase full extra other other-full D"
    )
    print("forecast rows: n positive H C F [late] C-F (bits)")
    ds = []
    fs = []
    for shift in (0, -20, 20):
        print("b shift seconds:", shift)
        other = b._replace(t=b.t + 10 * shift)
        ds.append(depths(a, other, not shift))
        fs.append(forecast(a, other, not shift))
        if shift:
            print("same nominal scored row keys:", len(fs[0][3] & fs[-1][3]))
    print("remove test-signal minutes")
    depths(a, b, False, True)
    for label, results in [("profile", ds), ("forecast", fs)]:
        passed = results[0][2] and min(r[1] for r in results[1:]) > 0
        print(
            label,
            "inconclusive"
            if not all(r[0] for r in results)
            else "pass"
            if passed
            else "fail",
        )


if __name__ == "__main__":
    main(sys.argv[1])
