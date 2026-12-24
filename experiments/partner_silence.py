"""When one tagged sperm whale stops clicking, does the other soon stop too?

See experiments/partner-silence-plan.md. Reads click times only (S429C, not redistributed).
  partner_silence.py clall.txt --design        opportunities and planted effects, no outcome at a cue
  partner_silence.py clall.txt --score         the frozen score
"""
import argparse
import hashlib
import itertools

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Seconds to add to each tag's clock to reach the first tag's clock. Sources in the plan.
CLOCK = {
    "sw03_253": dict(a=0, b=582.55, c=2363.7), "sw05_199": dict(a=0, b=5848, c=13885),
    "sw14_119": dict(a=0, b=1870.17), "sw15_061": dict(b=0, c=3833.84),
    "sw15_078": dict(a=0, b=1224.22, c=2466.84, d=3053.39), "sw15_090": dict(a=0, b=1449.8),
    "sw15_091": dict(a=0, b=2011.47), "sw17_182": dict(a=0, b=1285.2),
    "sw17_186": dict(a=0, b=21907), "sw18_140": dict(a=0, b=2093.46),
    "sw19_241": dict(a=0, b=4230.0), "sw19_259": dict(a=0, b=3804.0),
    "sw21_215": dict(a=0, b=13570.05)}
SILENCE, BOUT, HORIZON, RECENT, YOUNG = 180.0, 600.0, 600.0, 60.0, 120.0
PHASE, SETS, MIN_CUES = 600.0, 2, 3
SEED = 20261221


def read(path):
    digest = hashlib.sha256()
    want = {k + s for k, v in CLOCK.items() for s in v}
    out = {t: [] for t in want}
    with open(path, "rb") as f:
        for line in f:
            digest.update(line)
            p = line.split()
            if len(p) == 4:
                tag = p[2].strip(b'"').decode()
                if tag in out:
                    out[tag].append((float(p[1]), float(p[3]) if p[3] != b"NA" else np.nan))
    if digest.hexdigest() != SHA:
        raise SystemExit("clall.txt differs from the version in the plan")
    data = {}
    for date, tags in CLOCK.items():
        data[date] = {}
        for s, off in tags.items():
            x = np.array(out[date + s])
            _, i = np.unique(x[:, 0], return_index=True)
            data[date][s] = x[i, 0] + off, np.abs(x[i, 1])
    return data


def bouts(t):
    """Runs of clicks with no silence of SILENCE seconds inside."""
    cut = np.nonzero(np.diff(t) >= SILENCE)[0]
    return np.r_[t[0], t[cut + 1]], np.r_[t[cut], t[-1]]


def shared(x, y, run=4, tol=.003, near=1.5):
    """Click times of x inside a run of gaps that y repeats at nearly the same time."""
    gx, gy = np.diff(x), np.diff(y)
    i = np.arange(len(gx) - run + 1)
    first, hit = np.searchsorted(y, x[i]), []
    for step in range(-6, 7):
        j = first + step
        ok = (j >= 0) & (j + run <= len(gy))
        a, b = i[ok], j[ok]
        m = np.abs(x[a] - y[b]) < near
        for q in range(run):
            m &= np.abs(gx[a + q] - gy[b + q]) < tol
        hit.append(x[a[m]])
    return np.unique(np.concatenate(hit))


def state(clicks, starts, ends, t):
    """Is this whale clicking at t? Its bout, and whether that bout ends within HORIZON.

    None when t is outside the record that can show the ending or the whale is not clicking."""
    x = clicks[0]
    if t < x[0] or t + HORIZON + SILENCE > x[-1]:
        return None
    k = np.searchsorted(x, t, "right") - 1
    if t - x[k] > RECENT:
        return None
    q = np.searchsorted(starts, x[k], "right") - 1
    return q, t - starts[q], float(ends[q] <= t + HORIZON)


def before(clicks, t):
    """Depth now, and its change over the last three minutes, from depths listed at clicks."""
    x, z = clicks
    now = np.searchsorted(x, t, "right") - 1
    then = max(0, np.searchsorted(x, t - 180, "right") - 1)
    return z[now], z[now] - z[then]


def cases(tags, shift=None, skip_shared=True):
    """Cue moments on every directed pair of a date, each with its matched moments."""
    rows = []
    B = {s: bouts(v[0]) for s, v in tags.items()}
    for a, b in itertools.permutations(tags, 2):
        (sa, ea), (sb, eb) = B[a], B[b]
        xa, xb = tags[a][0], tags[b][0]
        keep = np.arange(len(sa) - 1)                     # the last bout may end with the tag
        keep = keep[ea[keep] - sa[keep] >= BOUT]
        cue, began = ea[keep] + SILENCE, sa[keep]
        if shift:                                         # slide A's cues round the shared record
            lo, hi = max(xa[0], xb[0]), min(xa[-1], xb[-1])
            inside = (cue > lo) & (cue < hi)
            cue, began = cue[inside], began[inside]
            move = (cue - lo + shift * (hi - lo)) % (hi - lo) + lo - cue
            cue, began = cue + move, began + move
        both = shared(xa, xb) if skip_shared and not shift else np.zeros(0)
        for t, s in zip(cue, began):
            now = state(tags[b], sb, eb, t)
            if now is None or now[1] < YOUNG:
                continue
            q, age, y = now
            if ((both > t - SILENCE - 600) & (both <= t)).any():
                continue
            moments = []
            for r in range(len(sb)):
                u = sb[r] + age
                if r == q or not xa[0] < u < xa[-1] or ((cue > u - HORIZON) & (cue <= u)).any():
                    continue
                m = state(tags[b], sb, eb, u)
                if m is None or m[0] != r:
                    continue
                moments.append((u, m[2]))
            if len(moments) >= SETS:
                rows.append(dict(a=a, b=b, t=t, age=age, y=y, lag=sb[q] - s, moments=moments,
                                 hist=(age, *before(tags[b], t)),
                                 mhist=[(age, *before(tags[b], u)) for u, _ in moments]))
    return rows


def excess(rows):
    return np.array([r["y"] - np.mean([y for _, y in r["moments"]]) for r in rows])


def by_date(groups, pick=lambda r: True):
    out = {}
    for d, rows in groups.items():
        rows = [r for r in rows if pick(r)]
        if len(rows) >= MIN_CUES:
            out[d] = excess(rows).mean()
    return out


def flip(values):
    """One-sided exact sign-flip tail of the mean over dates."""
    v = np.array(list(values))
    signs = np.array(list(itertools.product((1, -1), repeat=len(v))))
    return ((signs * v).mean(1) >= v.mean() - 1e-12).mean()


def forecast(groups):
    """Leave one date out. Brier error from B's own history, then adding the cue."""
    use = [d for d in groups if len(groups[d]) >= MIN_CUES]
    X, Y, C, D, W = [], [], [], [], []
    for d in use:
        for r in groups[d]:
            k = len(r["moments"])
            for h, y, c, w in [(r["hist"], r["y"], 1, 1)] + [
                    (h, m[1], 0, 1 / k) for h, m in zip(r["mhist"], r["moments"])]:
                X.append((h[0] / 1200, (h[0] / 1200) ** 2, h[1] / 500, h[2] / 200))
                Y.append(y), C.append(c), D.append(d), W.append(w / (2 * len(groups[d])))
    X, Y, C, D, W = np.nan_to_num(np.array(X)), *map(np.array, (Y, C, D, W))

    def fit(Z, y, w):
        Z1, b = np.c_[np.ones(len(Z)), Z], np.zeros(Z.shape[1] + 1)
        w, R = w / w.mean(), np.diag([0.] + [1.] * Z.shape[1])
        for _ in range(50):
            p = 1 / (1 + np.exp(-Z1 @ b))
            step = np.linalg.solve((Z1 * (w * p * (1 - p))[:, None]).T @ Z1 + R,
                                   Z1.T @ (w * (y - p)) - R @ b)
            b = b + step
            if np.abs(step).max() < 1e-10:
                break
        return b
    gain = {}
    for d in use:
        tr, te = D != d, (D == d) & (C == 1)
        err = []
        for Z in (X, np.c_[X, C]):
            b = fit(Z[tr], Y[tr], W[tr])
            p = 1 / (1 + np.exp(-(b[0] + Z[te] @ b[1:])))
            err.append(((p - Y[te]) ** 2).mean())
        gain[d] = err
    return gain


def design(groups):
    rng = np.random.default_rng(SEED)
    print("date       cues  matched moments (median)  out of phase")
    for d, rows in groups.items():
        print(f"{d}  {len(rows):4d}  {np.median([len(r['moments']) for r in rows]) if rows else 0:8.1f}"
              f"  {sum(abs(r['lag']) >= PHASE for r in rows):16d}")
    use = {d: r for d, r in groups.items() if len(r) >= MIN_CUES}
    base = np.mean([np.mean([np.mean([y for _, y in r["moments"]]) for r in rows]) for rows in use.values()])
    print(f"{len(use)} dates, {sum(map(len, use.values()))} cues, ending rate at matched moments {base:.3f}")
    # One matched moment stands in for the cue. No outcome at a real cue is used.
    for add in (0, .1, .2, .3):
        wins = 0
        for _ in range(400):
            v = []
            for rows in use.values():
                e = []
                for r in rows:
                    ys = [y for _, y in r["moments"]]
                    k = rng.integers(len(ys))
                    y = max(ys[k], float(rng.random() < add))
                    e.append(y - np.mean(ys[:k] + ys[k + 1:]))
                v.append(np.mean(e))
            wins += np.mean(v) >= .10 and flip(v) <= .025
        print(f"planted: {add:.0%} of quiet cues become endings, passes {wins / 400:.1%}")


def score(data, groups):
    use = {d: r for d, r in groups.items() if len(r) >= MIN_CUES}
    v = by_date(groups)
    print("date       cues  ended  expected  excess")
    for d, rows in groups.items():
        n, o = len(rows), sum(r["y"] for r in rows)
        e = o - excess(rows).sum()
        print(f"{d}  {n:4d}  {o:5.0f}  {e:8.2f}  {(o - e) / n if n else 0:+.3f}{'' if d in v else '  not counted'}")
    n, o = sum(map(len, use.values())), sum(r["y"] for x in use.values() for r in x)
    e = o - sum(excess(x).sum() for x in use.values())
    print(f"PRIMARY {o:.0f}/{n} ended vs {e:.2f} expected. Equal dates {np.mean(list(v.values())):+.3f}, "
          f"sign flip p {flip(v.values()):.4f}, {sum(x > 0 for x in v.values())}/{len(v)} dates positive")
    big = max(use, key=lambda d: len(use[d]))
    rest = [x for d, x in v.items() if d != big]
    print(f"without {big}: {np.mean(rest):+.3f}, p {flip(rest):.4f}")
    print("leave one date out:", *(f"{np.mean([x for e, x in v.items() if e != d]):+.3f}" for d in v))
    for name, pick in (("in phase", lambda r: abs(r["lag"]) < PHASE), ("OUT OF PHASE", lambda r: abs(r["lag"]) >= PHASE)):
        w, k = by_date(groups, pick), [r for x in use.values() for r in x if pick(r)]
        print(f"{name}: {sum(r['y'] for r in k):.0f}/{len(k)} vs {sum(r['y'] for r in k) - excess(k).sum():.2f}. "
              f"Equal dates {np.mean(list(w.values())) if w else np.nan:+.3f} on {len(w)}, p {flip(w.values()) if w else np.nan:.4f}")
    g = forecast(groups)
    m = np.array(list(g.values()))
    print(f"FORECAST Brier {m[:, 0].mean():.5f} own history, {m[:, 1].mean():.5f} with cue, "
          f"better on {(m[:, 1] < m[:, 0]).sum()}/{len(m)} dates")
    real, null = np.mean(list(v.values())), []
    for s in np.linspace(.1, .9, 161):
        w = by_date({d: cases(t, shift=s) for d, t in data.items()})
        if len(w) >= 5:
            null.append(np.mean(list(w.values())))
    plain = np.mean(list(by_date({d: cases(t, skip_shared=False) for d, t in data.items()}).values()))
    print(f"slid cues: {np.mean(np.array(null) >= real):.3f} of {len(null)} reach the real score, "
          f"mean {np.mean(null):+.3f}. Without the shared-click screen {plain:+.3f}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("clicks")
    p.add_argument("--design", action="store_true")
    p.add_argument("--score", action="store_true")
    p.add_argument("--details", action="store_true")
    o = p.parse_args()
    data = read(o.clicks)
    groups = {d: cases(t) for d, t in data.items()}
    if o.design:
        design(groups)
    if o.score:
        score(data, groups)
    if o.details:
        for d, rows in groups.items():
            for r in rows:
                print(d, r["a"], r["b"], f"t={r['t']:.0f} age={r['age'] / 60:.1f}min lag={r['lag'] / 60:+.1f}min "
                      f"ended={r['y']:.0f} matched={np.mean([y for _, y in r['moments']]):.2f}/{len(r['moments'])}")


if __name__ == "__main__":
    main()
