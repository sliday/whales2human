"""T-1079 with dates weighted by how much each can tell: does the kind of coda heard say how the listener moves next?
The rules are in plan.md. Codas, movement and the listener's own past are those of ../same-call/same_call.py, unchanged.

  moves.py D --calibrate clocks     the movement record moved by 6 to 60 minutes: how often is a link found?
  moves.py D --calibrate replaced   made-up reactions of a known size, never the real pairing
  moves.py D --calibrate lasting    the same for reactions that go on for 20 s
  moves.py D --score labelled       the real pairing, without the tag that never says who called
  moves.py D --score all            the same with it, as on the page of T-1079
  moves.py D --score compass        without it and without the three tags whose compass has a wrong axis

D holds the files named in ../same-call/inputs.sha256. Needs numpy, scipy.
"""
import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sc, pl = load("sc", HERE.parent / "same-call" / "same_call.py"), load("pool", HERE / "pool.py")
UNITS = ["m/s", "(sine)", "of gravity", "(log10)", "rad"]
MIRRORED = "sw106b", "sw114b", "sw119b"                          # discoveries/compass-repair.md
HEARD, DAYS, ROOM = 5, 3, 2        # a kind counts on a date if heard 5 times and not almost alone in its exchanges, and needs 3 dates
CLOCKS = [m for m in range(-60, 61) if abs(m) >= 6]              # minutes
WAYS = ["pairs", "forecast, equal", "forecast, weighted", "kinds, equal", "kinds, weighted"]


def likeness(gaps, seen={}):
    """The numbers of sc.likeness, kept for the next call with the same codas."""
    key = gaps.tobytes()
    if key not in seen:
        seen.clear()
        size = (gaps ** 2).sum(1)
        seen[key] = np.exp(-np.maximum(size[:, None] + size - 2 * gaps @ gaps.T, 0) / (2 * sc.SCALE ** 2))
    return seen[key]


plain, sc.likeness = sc.likeness, likeness


@cache
def real(root, part="all", minutes=0):
    data = sc.gather(Path(root), shift=60. * minutes, skip=None if part == "all" else sc.UNLABELLED)
    data = {d: v for d, v in data.items() if part != "compass" or v["tag"] not in MIRRORED}
    return data, sc.stack(data)


def turned(c, draws, rng):
    """Row numbers: first the real pairing, then the movement of every exchange turned by a random step against its codas."""
    return np.column_stack([np.arange(len(c.date)), sc.rotations(c.exchange, draws, rng)])


def saved(e, c, turn, step=50):
    """Share of the error saved on each date by the coda heard, as sc.forecast gives it. Dates x draws x measures."""
    e, k, miss = e.astype(np.float32), sc.likeness(c.gaps).astype(np.float32), []
    for i in range(0, turn.shape[1], step):
        u, row = e[turn[:, i:i + step]].reshape(len(e), -1), []
        for d in np.unique(c.date):
            te = c.date == d
            tr = c.whale != c.whale[te][0]
            q = k[np.ix_(te, tr)]
            off = (q / (q.sum(1, keepdims=True) + np.float32(sc.PULL))) @ u[tr] - u[te]
            row.append(np.einsum("ij,ij->j", off, off, dtype=float).reshape(-1, e.shape[1]) / te.sum())
        miss.append(np.array(row))
    miss = np.concatenate(miss, 1)
    return 1 - miss / miss[:, 1:].mean(1, keepdims=True)


def saved_errors(s, c):
    """Standard error per date and measure. One noise level for all dates: a date that can say little must not look certain."""
    n = np.unique(c.date, return_counts=True)[1][:, None]
    return np.sqrt((n ** 2 * s[:, 1:].var(1)).sum(0) / n.sum() / n)


def leftover(y, x, whale):
    """Movement of each listener minus the forecast from its own past, as sc.surprise fits it, but in natural units."""
    out, names = np.zeros_like(y), np.unique(whale)
    share, k = 1 / np.array([(whale == q).sum() for q in whale]), len(names) - 1
    for q in names:
        tr = whale != q
        w = share[tr] / share[tr].sum()
        mx, my = w @ x[tr], w @ y[tr]
        sx = np.sqrt(w @ (x[tr] - mx) ** 2) + 1e-9
        z = (x[tr] - mx) / sx
        b = np.linalg.solve(k * z.T @ (z * w[:, None]) + np.eye(z.shape[1]), k * z.T @ ((y[tr] - my) * w[:, None]))
        lim = 4 * np.sqrt(w @ (y[tr] - my - z @ b) ** 2)
        out[~tr] = np.clip(y[~tr] - my - (x[~tr] - mx) / sx @ b, -lim, lim)
    return out


def reactions(e, c, turn, without=""):
    """For every kind of coda and date: how the movement after it differs from that after the other codas of the same
    exchange (a slope, without the mean and the straight-line drift of each exchange). Put together by pl.by_kind."""
    names, days = np.unique(c.kind), [d for d in np.unique(c.date) if d != without]
    is_kind = (c.kind[:, None] == names).astype(float)
    hit, cells = sc.steady(is_kind, c), {q: [] for q in names}
    for d in days:
        m = c.date == d
        room, sums = (hit[m] ** 2).sum(0), np.tensordot(hit[m].T, e[turn[m]], 1)
        for i, q in enumerate(names):
            if is_kind[m, i].sum() >= HEARD and room[i] > ROOM:
                cells[q].append((d, room[i], sums[i] / room[i], (e[m] ** 2).mean(0)))
    return pl.by_kind({q: [np.array(v) for v in zip(*r)] for q, r in cells.items() if len(r) >= DAYS})


def verdict(m):
    """m: draws x ten measures, five after the coda and the same five before it. p of the largest of five after it,
    the p of its excess over the window before, and p of each measure."""
    z = (m - m[1:].mean(0)) / m[1:].std(0)
    top = int(z[0, :5].argmax())
    return {"p": sc.tail(z[0, :5].max(), z[1:, :5].max(1)), "top": top, "p each": sc.tail(z[0], z[1:]),
            "excess": sc.tail(z[0, :5] - z[0, 5:], z[1:, :5] - z[1:, 5:])}


def steady_leftovers(views, c):
    return sc.steady(np.hstack([leftover(*v, c.whale) for v in views]), c)


def five(views, c, draws, rng):
    """p of the largest of five measures for each of the five WAYS, and the share of intervals per kind that leave out zero."""
    pairs, turn = [sc.surprise(*v, c.whale) for v in views], turned(c, draws, rng)
    s = saved(np.hstack(pairs), c, turn)
    cells, kinds = reactions(steady_leftovers(views, c), c, turn)
    forecast = [s.mean(0), pl.pool(np.moveaxis(s, 0, -1), saved_errors(s, c).T)[0]]
    p = [sc.test(sc.pairs(c), *pairs, c, draws, rng)["p"]] + [verdict(m)["p"] for m in forecast + kinds]
    out = []
    for d, b, se in cells.values():
        mean, err, _, _ = pl.pool(b[:, 0, :5].T, se[:, :5].T)
        lo, hi = pl.interval(mean, err, len(d))
        out += list((lo > 0) | (hi < 0))
    return p + [np.mean(out)]


# ---- known answers ----

def invent(data, c, measure, size, lasting, uneven, rng):
    """Movement turned inside each exchange, then pushed by the kinds of coda heard, as in sc.planted.
    If uneven, only half of the dates react, twice as strongly."""
    seed = rng.integers(2 ** 32)
    base, full = (sc.planted(data, c, measure, v, lasting, np.random.default_rng(seed)) for v in (0., size))
    if not uneven:
        return full
    days = np.unique(c.date)
    m = (2. * (rng.permutation(len(days)) < len(days) // 2))[np.searchsorted(days, c.date)][:, None]
    return [[a + m * (b - a) for a, b in zip(u, v)] for u, v in zip(base, full)]


def clock_job(a):
    root, part, minutes, draws = a
    data, c = real(root, part, minutes)
    return five(sc.views(data), c, draws, np.random.default_rng([1079, 100 + minutes]))


def push_job(a):
    root, measure, size, lasting, uneven, seed, draws = a
    data, c = real(root)
    rng = np.random.default_rng([1079, seed])
    return five(invent(data, c, measure, size, lasting, uneven, rng), c, draws, rng)


def clocks(root, part, draws=500, workers=3):
    with ProcessPoolExecutor(workers) as ex:
        return np.array(list(ex.map(clock_job, [(root, part, m, draws) for m in CLOCKS], chunksize=4)))


def calibrate(root, part, tries=40, draws=300, workers=3):
    if part == "clocks":
        for tags in ("all", "labelled"):
            r = clocks(root, tags)
            print(f"{len(r)} wrong clocks{', without ' + sc.UNLABELLED if tags == 'labelled' else ''}: " + ", ".join(
                f"{w} p<=.05 in {np.mean(q <= .05):.0%} (p<=.01 in {np.mean(q <= .01):.0%})" for w, q in zip(WAYS, r.T))
                  + f"; intervals per kind that leave out zero {r[:, 5].mean():.1%}", flush=True)
        return
    with ProcessPoolExecutor(workers) as ex:
        for measure, sizes in ((0, (.025, .05)), (1, (.025, .05)), (2, (.05, .1)), (3, (.05, .1))):
            for size, uneven in ((sizes[0], False), (sizes[1], False), (sizes[1], True)):
                r = np.array(list(ex.map(push_job, [(root, measure, size, part == "lasting", uneven, i, draws) for i in range(tries)], chunksize=2)))
                print(f"{part + ' push, ' + sc.MOVES[measure] + ' ' + str(size) + (', half of the dates twice' if uneven else ''):60} p<=.05: "
                      + "  ".join(f"{w} {np.mean(q <= .05):4.0%}" for w, q in zip(WAYS, r.T)), flush=True)


# ---- the real pairing ----

def tell(name, m, rest, wrong):
    v, w = verdict(m), verdict(rest)
    holds = [bool(q <= lim) for q, lim in ((v["p"], .01), (v["excess"][v["top"]], .05), (w["p each"][v["top"]], .05), (np.mean(wrong <= v["p"]), .05))]
    print(name)
    for title, q in (("p after the coda", v["p each"][:5]), ("p before it", v["p each"][5:]), ("p of the excess after", v["excess"]),
                     (f"p without {sc.LARGEST}", w["p each"][:5])):
        sc.line("  " + title, q, "{:15.3f}")
    print(f"    largest of five: {sc.MOVES[v['top']]}, p {v['p']:.4f}; as small on {np.mean(wrong <= v['p']):.0%} of {len(wrong)} wrong clocks. "
          f"Steps {holds}: " + ("supported" if all(holds) else "not supported" if v["p"] > .05 else "inconclusive"), flush=True)


def score(root, part, draws=2000):
    data, c = real(root, part)
    views, turn, wrong = sc.views(data), turned(c, draws, np.random.default_rng(1079)), clocks(root, part)
    print(f"== {part}: {len(c.date)} codas, {len(data)} dates, tags " + " ".join(d["tag"] for d in data.values()))
    print(f"{'':32}" + "".join(f"{v:>15}" for v in sc.MOVES))
    e, few = steady_leftovers(views, c), np.unique(c.date) != sc.LARGEST
    cells, kinds = reactions(e, c, turn)
    for i, (m, rest) in enumerate(zip(kinds, reactions(e, c, turn, sc.LARGEST)[1])):
        tell("Reaction to each kind of coda, " + ("dates weighted" if i else "equal dates"), m, rest, wrong[:, 3 + i])
    raw = [sc.surprise(*v, c.whale) for v in views]
    for title, f in (("", np.hstack(raw)), (" without each exchange's mean and drift", np.hstack([sc.steady(v, c) for v in raw]))):
        s = saved(f, c, turn)
        se = saved_errors(s, c)
        for i, how in enumerate(("equal dates", "dates weighted")):
            m, rest = ((v.mean(0), pl.pool(np.moveaxis(v, 0, -1), q.T)[0])[i] for v, q in ((s, se), (s[few], se[few])))
            sc.line(f"Forecast{title}, {how}:", 100 * m[0, :5])
            tell("  % of the error saved after the coda, above. Tests", m, rest, wrong[:, 1 + i])
        for q in range(5):
            print(f"  {sc.MOVES[q]}, % of the error saved")
            pl.report(np.unique(c.date), 100 * s[:, 0, q], 100 * se[:, q], " %", "{:+.2f}")
    print("Reaction to each kind of coda, against the other codas of the same exchange. In brackets the 95% interval of the mean, then of a new date")
    for q, (d, b, err) in cells.items():
        for k in range(5):
            mean, sd, tau, share = pl.pool(b[:, 0, k], err[:, k])
            (lo, hi), (low, high) = pl.interval(mean, sd, len(d)), pl.interval(mean, np.hypot(sd, tau), len(d))
            z = pl.pool(b[:, :, k].T, err[:, k])[0]
            z = abs(z - z[1:].mean())
            print(f"  {q:7} {sc.MOVES[k]:14} {mean:+.4f} ({lo:+.4f} to {hi:+.4f}; {low:+.4f} to {high:+.4f}) {UNITS[k]:10} p {sc.tail(z[0], z[1:]):.3f}, "
                  f"equal dates {b[:, 0, k].mean():+.4f}, up on {(b[:, 0, k] > 0).sum()} of {len(d)}, largest weight {share.max():.0%}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    {"--calibrate": calibrate, "--score": score}[sys.argv[2]](sys.argv[1], sys.argv[3])
