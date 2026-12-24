"""Usage: python3 -I experiments/near_join.py [--calls DATA_DIR | --tags CSV | --gate | --test | --pairs]

Do sperm whales told apart only by direction start codas together off Hawaii? The scorer of near-join-plan.md.

--calls builds near-join-calls.csv from the click tables in DATA_DIR/S08K (near-join.sha256), --tags fits the forecast on
S19A, --gate shows power on calls whose close timing was destroyed, --test runs the self-tests, --pairs lists the joins,
and no flag scores near-join-calls.csv and far-groups-codas.csv. Needs numpy; --calls also needs scipy.
"""

import argparse
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DAYS = ("2017-07-16", "2017-07-31", "2017-09-18", "2017-10-28")
STRAY, EDGE = 8, 0.4  # stray clicks allowed; ms from the largest delay, where the ship is
APART, FAR = 1.0, 2.5  # ms of long delay between two callers; between the far groups of 19 July
JOIN, WAIT, LATER = (0.15, 1.0), (1.0, 3.0), (3.0, 10.0)  # s from one start to the next
REACH, BLOCK = 60.0, 300.0  # s: memory of the forecast; time left out at once
Z = 1.96  # question 2 counts only if question 1 succeeds, so both keep 95%
TAGS = (3.58, 1.88, 6.83)  # join over wait on the tags of S19A, with its 95% interval
FULL = (1.003, -0.373, 0.120, -0.162)  # --tags: other's start 0.15-1 s ago, 1-3 s ago, log others 3-60 s, log own 0-60 s
OWN = (0.174, -0.135)  # --tags: the last two alone


# ---------------------------------------------------------------- calls


def build(data):
    """near-join-calls.csv: the runs that pass #1090's coda rules, timed from each encounter's first minute."""
    sys.path.insert(0, str(HERE))
    import array_codas

    with (HERE / "near-join-calls.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["encounter", "start", "end", "clicks", "delay_ms", "kind", "stray", "gaps_ms"])
        for line in (HERE / "near-join.sha256").read_text().splitlines():
            sha, name = line.split()
            path = data / "S08K" / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                raise SystemExit(f"SHA-256 mismatch for {name}")
            k = np.load(path, allow_pickle=False)
            zero = np.zeros(len(k))
            rows = array_codas.table(np.column_stack([k[:, 0] / 1e5, zero, k[:, 1] / 1e4, zero]))
            top = np.abs(k[:, 1]).max() / 1e4 - EDGE
            for t0, t1, n, delay, _, what, stray, gaps in rows:
                if what in ("coda", "three") and stray <= STRAY and abs(delay) < top:
                    shown = " ".join(f"{1000 * g:.1f}" for g in gaps)
                    out.writerow([name[:-4], f"{t0:.4f}", f"{t1:.4f}", n, f"{delay:.3f}", what, stray, shown])


def same(a, b):
    """Is one call an echo of the other: most clicks of the shorter one, three at least, at one constant offset?"""
    d = np.subtract.outer(b[3], a[3])
    most = max((np.abs(d - o).min(1) <= 0.0015).sum() for o in d.ravel())
    return most >= max(3, math.ceil(0.75 * min(d.shape)))


def load(name, least=3):
    """{encounter: calls as (start, end, delay, click times)}, without the later copy of an echoed call."""
    with (HERE / name).open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["kind"] in ("coda", "three") and int(r["stray"]) <= STRAY]
    if name.startswith("far"):
        with (HERE / name).open(newline="") as f:
            top = max(abs(float(r["delay_ms"])) for r in csv.DictReader(f)) - EDGE
        rows = [r for r in rows if abs(float(r["delay_ms"])) < top]
    out = {}
    for r in rows:
        if int(r["clicks"]) >= least:
            t = float(r["start"]) + np.concatenate([[0], np.cumsum([float(g) / 1000 for g in r["gaps_ms"].split()])])
            out.setdefault(r.get("encounter", "2017-07-19"), []).append((t[0], t[-1], float(r["delay_ms"]), t))
    for e, v in out.items():
        v.sort(key=lambda q: q[:3])
        near = [[a for a in v[max(0, j - 40) : j] if b[0] - a[0] <= 8 and abs(a[2] - b[2]) >= APART] for j, b in enumerate(v)]
        out[e] = [b for b, some in zip(v, near) if not any(same(a, b) for a in some)]
    return out


# ---------------------------------------------------------------- question 1: join or wait


def lags(v, lo, hi=np.inf):
    """Lag, block and both indices for every two calls less than REACH apart whose delays differ by lo to hi."""
    s, d = np.array([q[0] for q in v]), np.array([q[2] for q in v])
    i, j = np.triu_indices(len(s), 1)
    keep = (s[j] - s[i] < REACH) & (np.abs(d[j] - d[i]) >= lo) & (np.abs(d[j] - d[i]) < hi)
    i, j = i[keep], j[keep]
    return s[j] - s[i], (s[i] // BLOCK).astype(int), i, j


def pool(calls, lo, hi=np.inf):
    """The same over encounters, with blocks numbered apart."""
    found = [lags(v, lo, hi)[:2] for v in calls.values()]
    return np.concatenate([a for a, _ in found]), np.concatenate([b + 1000 * k for k, (_, b) in enumerate(found)])


def count(x, window):
    return int(((x >= window[0]) & (x < window[1])).sum())


def rate(x, over, under):
    return (count(x, over) + 0.5) / (count(x, under) + 0.5) * (under[1] - under[0]) / (over[1] - over[0])


def ratio(x, block, over=JOIN, under=WAIT):
    """Pairs per second of lag in one window over another, and the standard error of its log, leaving out blocks."""
    some = np.unique(block)
    g = np.log([rate(x[block != k], over, under) for k in some])
    return rate(x, over, under), math.sqrt((len(some) - 1) / len(some) * ((g - g.mean()) ** 2).sum())


def span(r, z=Z):
    return r[0] * math.exp(-z * r[1]), r[0] * math.exp(z * r[1])


def shown(r):
    return "{:.2f} ({:.2f} to {:.2f})".format(r[0], *span(r))


# ---------------------------------------------------------------- question 2: the forecast


def silences(own, end, last=np.inf):
    """From the end of each of a caller's calls to its next start: (end, stop, did it start), at most REACH long."""
    out = []
    for k, e in enumerate(end):
        after = own[k + 1] if k + 1 < len(own) else np.inf
        stop = min(after, e + REACH, last)
        if stop > e:
            out.append((e, stop, after <= stop))
    return out


def state(t, others, own):
    """What the forecast knows just before t, or None within 0.15 s of another's start, when it abstains."""
    n = lambda a, lo, hi: np.searchsorted(a, t - lo, "right") - np.searchsorted(a, t - hi, "right")
    if n(others, 0, JOIN[0]):
        return None
    cue = [n(others, *JOIN) > 0, n(others, *WAIT) > 0]
    return [float(c) for c in cue] + [math.log1p(n(others, 3, REACH)), math.log1p(n(own, 1e-6, REACH))]


def risk(strata):
    """For every scored start: the state of its caller, then of all silences that had lasted as long.

    strata: (silence, block, others' starts, own starts)."""
    end, stop = np.array([s[0][0] for s in strata]), np.array([s[0][1] for s in strata])
    out, block = [], []
    for i, ((e, s, started), b, _, _) in enumerate(strata):
        if started:
            some = [j for j in np.flatnonzero(stop - end >= s - e - 1e-9) if j != i]
            x = [state(end[j] + s - e, strata[j][2], strata[j][3]) for j in (i, *some)]
            if x[0] is not None and sum(q is not None for q in x) > 1:
                out.append(np.array([q for q in x if q is not None]))
                block.append(b)
    return out, block


def by_direction(v, name):
    """One silence after every call: its caller is whoever calls from within APART, the others are all beyond."""
    s, d = np.array([q[0] for q in v]), np.array([q[2] for q in v])
    out = []
    for i, q in enumerate(v):
        mine = np.abs(d - d[i]) < APART
        after = s[mine & (np.arange(len(s)) > i)][:1]
        for one in silences(np.concatenate([s[i : i + 1], after]), [q[1]], s[-1]):
            out.append((one, f"{name}/{int(s[i] // BLOCK)}", s[~mine], s[mine]))
    return out


def logs(x, beta):
    """Log probability of the caller that started, for every start."""
    eta = [q @ np.array(beta) for q in x]
    return np.array([e[0] - e.max() - math.log(np.exp(e - e.max()).sum()) for e in eta])


def fit(x, cols):
    """Conditional likelihood with a ridge of 1."""
    x, b = [q[:, cols] for q in x], np.zeros(len(cols))
    for _ in range(50):
        g, h = -b, np.eye(len(cols))
        for q in x:
            w = np.exp(q @ b - (q @ b).max())
            w /= w.sum()
            m = w @ q
            g, h = g + q[0] - m, h + (q.T * w) @ q - np.outer(m, m)
        step = np.linalg.solve(h, g)
        b = b + step
        if np.abs(step).max() < 1e-9:
            break
    return b


def on_tags(path):
    """The silences of the tag wearers in S19A, with any other whale on the same tag."""
    tags = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["Focal"] in ("0.0", "1.0"):
                both = tags.setdefault((r["Tag"], r["Date"]), ([], []))
                both[int(float(r["Focal"]))].append((float(r["TsTo"]), float(r["Duration"])))
    out = []
    for (_, date), (others, wearer) in tags.items():
        if others and len(wearer) > 1:
            w = np.array(sorted(wearer))
            o = np.sort([t for t, _ in others])
            out += [(one, date, o, w[:, 0]) for one in silences(w[:, 0], w.sum(1))]
    return out


def gain(x, block):
    """Nats per start that the other's call adds to the caller's own clock, with its standard error."""
    g, block = logs(x, FULL) - logs([q[:, 2:] for q in x], OWN), np.array(block)
    left = np.array([g[block != k].mean() for k in np.unique(block)])
    return g.mean(), math.sqrt((len(left) - 1) / len(left) * ((left - left.mean()) ** 2).sum())


def scored(calls):
    """Risk sets stay within an encounter."""
    found = {e: risk(by_direction(v, e)) for e, v in calls.items()}
    return found, [q for x, _ in found.values() for q in x], [b for _, y in found.values() for b in y]


# ---------------------------------------------------------------- readings


def read_join(calls, far):
    c = ratio(*pool(calls, APART))
    left = [rate(pool({e: v for e, v in calls.items() if e != d}, APART)[0], JOIN, WAIT) for d in calls]
    over = (c[0] / far[0], math.hypot(c[1], far[1]))
    if span(c)[0] > 1 and span(over)[0] > 1 and min(left) > 1:
        return "transfers", c, left, over
    return "does not transfer" if span(c)[1] < TAGS[1] else "undetermined", c, left, over


def read_forecast(found, x, block):
    m, se = gain(x, block)
    each = {e: gain(*q) for e, q in found.items()}
    if m - Z * se > 0 and sum(g > 0 for g, _ in each.values()) >= 3:
        return "holds", m, se, each
    return "fails" if m <= 0 else "undetermined", m, se, each


def far_groups():
    calls = load("far-groups-codas.csv")
    return calls, ratio(*pool(calls, FAR))


def score():
    calls, (groups, far) = load("near-join-calls.csv"), far_groups()
    word, c, left, over = read_join(calls, far)
    print("calls", {e: len(v) for e, v in calls.items()})
    print(f"QUESTION 1, join over wait: {shown(c)}; far groups {shown(far)}; quotient {shown(over)}")
    print("  without one encounter:", " ".join(f"{q:.2f}" for q in left), f"-> {word.upper()}")
    found, x, block = scored(calls)
    word, m, se, each = read_forecast(found, x, block)
    print(f"QUESTION 2, nats per start: {m:+.4f} ({m - Z * se:+.4f} to {m + Z * se:+.4f}) over {len(x)} starts")
    print("  each:", " ".join(f"{e} {g:+.3f}±{s:.3f}" for e, (g, s) in each.items()), f"-> {word.upper()}")
    _, xf, bf = scored(groups)
    print("  far groups: {:+.4f} ± {:.4f}".format(*gain(xf, bf)), "over", len(xf), "starts")
    print("  refitted ratios of hazard:", np.exp(fit(x, [0, 1, 2, 3])).round(2), "tags", np.exp(FULL).round(2))
    print("REPORTED")
    windows = ((0, 0.05), (0.05, 0.15), JOIN, WAIT, LATER, (10, 20), (20, 60))
    parts = [(f"{lo:g} to {hi:g} ms", calls, lo, hi) for lo, hi in ((APART, np.inf), (FAR, np.inf), (1, 2.5), (2.5, 6), (6, np.inf))]
    parts += [(e, {e: v}, APART, np.inf) for e, v in calls.items()]
    parts += [("four clicks or more", load("near-join-calls.csv", 4), APART, np.inf), ("far groups", groups, FAR, np.inf)]
    print("  pairs per second of lag at", *(f"{a:g}-{b:g}" for a, b in windows), "s")
    for name, some, lo, hi in parts:
        lag, b = pool(some, lo, hi)
        per = " ".join(f"{count(lag, w) / (w[1] - w[0]):.1f}" for w in windows)
        print(f"  {name}: {per}; join/wait {count(lag, JOIN)}/{count(lag, WAIT)} {shown(ratio(lag, b))}, join/later {shown(ratio(lag, b, JOIN, LATER))}")


# ---------------------------------------------------------------- gate


def loosen(v, rng, share=0.0):
    """Move every call by 10 to 30 s either way; then let some start 0.15 to 1 s after a call from elsewhere."""
    s = np.array([q[0] for q in v]) + rng.uniform(10, 30, len(v)) * rng.choice([-1, 1], len(v))
    d = np.array([q[2] for q in v])
    for i in np.flatnonzero(rng.random(len(v)) < share):
        some = np.flatnonzero((np.abs(d - d[i]) >= APART) & (np.abs(s - s[i]) < 30))
        if len(some):
            s[i] = s[rng.choice(some)] + rng.uniform(*JOIN)
    return sorted([(t, t + q[1] - q[0], q[2], q[3] - q[0] + t) for t, q in zip(s, v)], key=lambda q: q[:3])


def gate(runs=200):
    calls, (groups, far) = load("near-join-calls.csv"), far_groups()
    _, x, block = scored(groups)
    print(f"far groups: join over wait {shown(far)}, forecast {{:+.4f}} ± {{:.4f}} over {len(x)} starts".format(*gain(x, block)))
    lag, _ = pool(calls, APART)
    print("pairs 20 to 60 s apart", count(lag, (20, 60)), "; if flat, joins and waits", *(f"{count(lag, (20, 60)) / 40 * (w[1] - w[0]):.0f}" for w in (JOIN, WAIT)))
    rng = np.random.default_rng(1)
    for share in (0, 0.03, 0.05, 0.07, 0.1, 0.15):
        got = []
        for k in range(runs):
            now = {e: loosen(v, rng, share) for e, v in calls.items()}
            word, c, _, _ = read_join(now, far)
            line = [word, c[0]]
            if k < runs // 5:
                line += read_forecast(*scored(now))[:2]
            got.append(line)
        words = [g[0] for g in got]
        few = [g for g in got if len(g) > 2]
        print(
            f"joiners {share:.0%}: join over wait {np.median([g[1] for g in got]):.2f},",
            ", ".join(f"{w} {words.count(w) / runs:.0%}" for w in ("transfers", "undetermined", "does not transfer")),
            f"| forecast {np.median([g[3] for g in few]):+.3f}, holds {np.mean([g[2] == 'holds' for g in few]):.0%},",
            f"fails {np.mean([g[2] == 'fails' for g in few]):.0%}",
            flush=True,
        )


# ---------------------------------------------------------------- self-tests


def self_test():
    call = lambda t, d, gaps=(0.2, 0.2, 0.3): (t, t + sum(gaps), d, t + np.concatenate([[0], np.cumsum(gaps)]))
    assert same(call(0, 1), call(2.1, 5)) and not same(call(0, 1), call(2.1, 5, (0.21, 0.23, 0.26)))
    v = [call(0, 1), call(0.5, 1.5), call(0.9, 5), call(2.4, 9), call(400, 1), call(401.5, 3)]
    lag, block, _, _ = lags(v, APART)
    assert sorted(lag.round(2)) == [0.4, 0.9, 1.5, 1.5, 1.9, 2.4] and set(block) == {0, 1}
    assert math.isclose(rate(lag, JOIN, WAIT), 2.5 / 4.5 * 2 / 0.85)
    assert silences(np.array([0.0, 10.0]), [1.0, 11.0]) == [(1.0, 10.0, True), (11.0, 71.0, False)]
    others, own = np.array([5.0, 8.0]), np.array([0.0, 7.0])
    assert state(8.1, others, own) is None
    assert state(8.5, others, own) == [1.0, 0.0, math.log(2), math.log(3)]
    rng = np.random.default_rng(2)
    x = [rng.normal(size=(30, 2)) for _ in range(3000)]
    for q in x:
        p = np.exp(q @ [0.8, -0.4])
        q[[0, k]] = q[[k, 0]] if (k := rng.choice(30, p=p / p.sum())) else q[[0, 0]]
    assert np.abs(fit(x, [0, 1]) - [0.8, -0.4]).max() < 0.08
    free = {}
    for e in "abcd":
        t = np.sort(np.concatenate([b + rng.uniform(0, 120, 12) for b in range(0, 45000, 900)]))
        free[e] = [call(a, d, rng.uniform(0.1, 0.3, 3)) for a, d in zip(t, rng.choice([-9, -3, 2, 8], len(t)))]
    joined = {e: loosen(v, rng, 0.3) for e, v in free.items()}
    none, some = (ratio(*pool(q, APART)) for q in (free, joined))
    assert span(none)[0] < 1 < span(none)[1] and span(some)[0] > 2
    assert gain(*scored(joined)[1:])[0] > 0.03 > gain(*scored(free)[1:])[0]
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--calls", type=Path, metavar="DATA_DIR")
    mode.add_argument("--tags", type=Path, metavar="CSV")
    for name in ("--gate", "--test", "--pairs"):
        mode.add_argument(name, action="store_true")
    args = ap.parse_args()
    if args.calls:
        build(args.calls)
    elif args.tags:
        x, _ = risk(on_tags(args.tags))
        print(len(x), "starts, FULL", fit(x, [0, 1, 2, 3]).round(3), "OWN", fit(x, [2, 3]).round(3))
    elif args.gate:
        gate()
    elif args.test:
        self_test()
    elif args.pairs:
        for e, v in load("near-join-calls.csv").items():
            for lag, _, i, j in zip(*lags(v, APART)):
                if JOIN[0] <= lag < JOIN[1]:
                    print(e, *(f"{v[k][0]:.3f} {v[k][2]:+.2f}ms {len(v[k][3])}" for k in (i, j)), f"{lag:.3f}")
    else:
        score()


if __name__ == "__main__":
    main()
