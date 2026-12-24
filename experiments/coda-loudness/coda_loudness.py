"""Does a hunting whale sound louder or fainter after another whale's coda? Rules: plan.md

coda_loudness.py TABLES --power       counts and power, codas moved by minutes only; never uses the real moments
coda_loudness.py TABLES [CASES.csv]   the planned score, and one row per listener for others to recount
coda_loudness.py --selftest           synthetic whales with a known answer
TABLES holds one .npy per encounter from levels.py: time (10 us), delay (0.1 us), level over noise (dB).
"""
import csv
import hashlib
import importlib.util
import multiprocessing
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FLOOR = 6.0                       # dB over the noise, the detector's threshold: a click that is not heard counts as this
BEFORE, WAIT, AFTER = 15.0, 1.0, 15.0
LEAST, PACE, STEADY = 8, (0.3, 2.0), 0.6
APART, SAME, REPEAT = 1.0, 0.15, 0.030      # ms, ms, s
QUIET, STRAY, END = 10.0, 8, 0.4  # s without another coda start; stray clicks; ms from the ship's axis
MOVE, MOVES, SEED = (60.0, 600.0), 999, 20261224
ALPHA = 0.025                     # each of two outcomes
NAMES = ("louder (+) or fainter (-)", "size of the change, either way")


def detector():
    path = next(p for p in (HERE / "array_codas.py", HERE.parent / "array_codas.py") if p.exists())
    spec = importlib.util.spec_from_file_location("array_codas", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Encounter:
    def __init__(self, name, t, z, v):
        self.name, self.t, self.z, self.v = name, t, z, np.maximum(v - FLOOR, 0)
        self.codas = []

    def find_codas(self, ac):
        rows = ac.table(np.column_stack([self.t, np.zeros(len(self.t)), self.z, np.zeros(len(self.t))]))
        edge = np.abs(self.z).max() - END
        c = sorted((r[0], r[1], r[3]) for r in rows if r[5] == "coda" and r[6] <= STRAY and abs(r[3]) <= edge)
        self.codas = [x for i, x in enumerate(c) if not i or x[0] - c[i - 1][0] > QUIET]
        return self


def middle(q):
    q = sorted(q)
    n = len(q)
    return q[n // 2] if n % 2 else 0.5 * (q[n // 2 - 1] + q[n // 2])


def listeners(E, t0, way):
    """Whales that click steadily in the BEFORE s that end at t0, from clicks up to t0 alone."""
    i, j = np.searchsorted(E.t, (t0 - BEFORE, t0))
    T, Z, groups = E.t[i:j].tolist(), E.z[i:j].tolist(), []      # a group: clicks, middle of its last three directions
    for k, (t, z) in enumerate(zip(T, Z)):
        near = [g for g in groups if abs(z - g[1]) <= SAME and t - T[g[0][-1]] <= 4]
        if near:
            g = min(near, key=lambda g: abs(z - g[1]))
            if t - T[g[0][-1]] > REPEAT:
                g[0].append(k)
                g[1] = middle([Z[m] for m in g[0][-3:]])
        else:
            groups.append([[k], z])
    out = []
    for g, now in groups:
        if len(g) < LEAST or t0 - T[g[-1]] > 4 or abs(now - way) < APART:
            continue
        gap = [T[y] - T[x] for x, y in zip(g, g[1:])]
        pace = middle(gap)
        if PACE[0] <= pace <= PACE[1] and sum(abs(x / pace - 1) <= 0.25 for x in gap) >= STEADY * len(gap):
            g = np.array(g) + i
            u, w = E.t[g] - E.t[g].mean(), E.z[g] - E.z[g].mean()
            out.append((g, pace, now, float(u @ w / (u @ u))))
    return out


def follow(E, last, z, slope, t0, t1):
    """Clicks of the same whale after t0, taken one at a time, each from the direction expected from the clicks before."""
    i, j = np.searchsorted(E.t, (t0, t1 + WAIT + AFTER))
    got = []
    for k, (t, x) in enumerate(zip(E.t[i:j].tolist(), E.z[i:j].tolist())):
        dt = t - last
        if dt > REPEAT and abs(x - z - slope * dt) <= SAME + 0.02 * min(dt, 10):
            z, last = 0.5 * (x + z + slope * dt), t
            got.append(k + i)
    return np.array(got, int)


def cases(E, move=0.0, back=False, plant=None):
    """One row per listener: number of the coda, loudness index before, index after. back: the 15 s end where the coda
    starts, so nothing after it counts. plant: (share of listeners, dB, either way, generator)."""
    out = []
    for n, (t0, t1, way) in enumerate(E.codas):
        shift = move - ((t1 - t0) + WAIT + AFTER if back else 0.0)
        a, b = t0 + shift, t1 + shift
        if a - BEFORE < E.t[0] or max(b + WAIT + AFTER, t1 + move) > E.t[-1]:
            continue
        for g, pace, now, slope in listeners(E, a, way):
            k = follow(E, E.t[g[-1]], now, slope, a, b)
            v = E.v[k[E.t[k] >= b + WAIT]]
            if plant and plant[3].random() < plant[0]:
                v = np.maximum(v + (plant[1] if plant[2] and plant[3].random() < 0.5 else -plant[1]), 0)
                v = v[v > 0]
            out.append((n, E.v[g].sum() / max(BEFORE / pace, len(g)), v.sum() / max(AFTER / pace, len(v))))
    return np.array(out).reshape(-1, 3)


_E = []


def world(job):
    """All encounters with their codas moved together by 1 to 10 minutes; k = -1 is the real recording."""
    k, back, plant = job
    rng = np.random.default_rng((SEED, max(k, 0)))
    if plant:
        plant = (*plant, np.random.default_rng((SEED, 1, k)))
    return [cases(E, 0.0 if k < 0 else rng.uniform(*MOVE) * rng.choice((-1, 1)), back, plant) for E in _E]


class Score:
    """The forecast from the listener's own loudness is fitted on moved codas, one line per encounter."""

    def __init__(self, null):
        self.fit = []
        for e in range(len(_E)):
            q = np.concatenate([w[e] for w in null])
            line = np.polyfit(q[:, 1], q[:, 2], 1)
            self.fit.append((line, np.abs(q[:, 2] - np.polyval(line, q[:, 1])).mean()))
        self.null = np.array([self.mean(w) for w in null])
        self.base = self.null.mean(0)

    def per_coda(self, e, q):
        rest = q[:, 2] - np.polyval(self.fit[e][0], q[:, 1])
        z = np.column_stack([rest, np.abs(rest) - self.fit[e][1]])
        return np.array([z[q[:, 0] == n].mean(0) for n in np.unique(q[:, 0])]).reshape(-1, 2)

    def mean(self, w, leave=None):
        return np.concatenate([self.per_coda(e, q) for e, q in enumerate(w) if e != leave]).mean(0)

    def verdict(self, w):
        x = self.mean(w) - self.base
        chance = np.abs(self.null - self.base)
        p = (1 + (chance >= np.abs(x) - 1e-12).sum(0)) / (len(chance) + 1)
        left = np.array([self.mean(w, e) - self.base for e in range(len(_E))])
        half = np.quantile(chance, 1 - ALPHA, axis=0)
        return x, p, half, left


def reading(now, before):
    """The frozen rule for each of the two outcomes."""
    out = []
    for i in range(2):
        x, p, _, left = (q[..., i] if q.ndim > 1 else q[i] for q in now)
        same = before[1][i] <= 0.05 and before[0][i] * np.sign(x) >= abs(x) / 2
        found = p <= ALPHA and (np.sign(left) == np.sign(x)).all()
        out.append("already under way" if found and same else "changes after a coda" if found else "not shown")
    return out


def load(folder):
    ac = detector()
    for path in sorted(Path(folder).glob("20*.npy")):
        x = np.load(path, allow_pickle=False)
        known = dict(reversed(q.split()) for q in (HERE / "tables.sha256").read_text().splitlines())
        if hashlib.sha256(path.read_bytes()).hexdigest() != known[path.name]:
            print(f"note: {path.name} differs from tables.sha256")
        _E.append(Encounter(path.stem, x[:, 0] / 1e5, x[:, 1] / 1e4, x[:, 2]).find_codas(ac))


def main():
    planted = "--power" in sys.argv
    if "--selftest" in sys.argv:
        return selftest()
    load(sys.argv[1])
    with multiprocessing.get_context("fork").Pool() as pool:
        run = lambda ks, back=False, plant=None: pool.map(world, [(k, back, plant) for k in ks], chunksize=8)
        moves = 299 if planted else MOVES
        S, B = Score(run(range(moves))), Score(run(range(moves), True))
        if planted:
            for e, E in enumerate(_E):
                q = [w[e] for w in run(range(100))]
                print(f"{E.name}: {E.t[-1] / 60:.0f} min, {len(E.codas)} codas; moved: {np.mean([len(np.unique(x[:, 0])) for x in q]):.0f} "
                      f"with a listener, {np.mean([len(x) for x in q]):.0f} listeners")
            print("SD of moved worlds, dB:", S.null.std(0).round(3))
            for share, size, either in ((0, 0, 0), (0.1, 10, 0), (0.2, 10, 0), (0.3, 10, 0), (0.3, 5, 0), (0.5, 3, 0), (0.2, 10, 1), (0.3, 10, 1), (0.5, 5, 1)):
                some, ks = np.zeros(2), range(1000, 1160)
                worlds, backs, shift = run(ks, False, (share, size, either)), run(ks, True), []
                for w, b in zip(worlds, backs):
                    v = S.verdict(w)
                    shift.append(v[0])
                    some += [r == "changes after a coda" for r in reading(v, B.verdict(b))]
                print(f"{share:.0%} of listeners {size} dB {'either way' if either else 'fainter'}: mean {np.mean(shift, 0).round(2)}, "
                      f"found signed {some[0] / len(ks):.0%}, size {some[1] / len(ks):.0%}", flush=True)
            return
        real, back = run([-1])[0], run([-1], True)[0]
    now, before = S.verdict(real), B.verdict(back)
    lost = [np.mean([(q[:, 2] == 0).mean() for q in real])]
    print("codas with a listener", [len(np.unique(q[:, 0])) for q in real], "listeners", [len(q) for q in real], f"silent after {lost[0]:.1%}")
    for label, v in (("after the coda", now), ("before the coda", before)):
        for i, name in enumerate(NAMES):
            print(f"{label}, {name}: {v[0][i]:+.2f} dB ({v[0][i] - v[2][i]:+.2f} to {v[0][i] + v[2][i]:+.2f}), p {v[1][i]:.3f}; "
                  f"without each encounter {v[3][:, i].round(2).tolist()}")
    for e, q in enumerate(real):
        print(_E[e].name, "alone", (S.per_coda(e, q).mean(0) - S.base).round(2).tolist())
    print("READING:", dict(zip(NAMES, reading(now, before))))
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(["encounter", "coda_start_s", "index_before", "index_after"])
            for E, q in zip(_E, real):
                out.writerows([E.name, f"{E.codas[int(n)][0]:.2f}", f"{a:.3f}", f"{b:.3f}"] for n, a, b in q)


def herd(rng, drop, seconds=6000, whales=4, calls=100):
    """Whales with wandering loudness and slowly turning directions, fainter by drop for 20 s after a coda from elsewhere."""
    at, rows = np.sort(rng.uniform(100, seconds - 100, calls)), [(1.0, 20.0, 9.0)]
    for w in range(whales):
        t = wander = 0.0
        while t < seconds:
            wander = 0.97 * wander + rng.normal(0, 0.5)
            v = 14 + wander - drop * ((at + 1.5 < t) & (t < at + 20)).any()
            if v > FLOOR:
                rows.append((t, -10 + 4 * w + 0.8 * np.sin(t / 600 + w) + rng.normal(0, 0.01), v))
            t += 0.6 * np.exp(rng.normal(0, 0.04))
    rows += [(a + 0.2 * k, 12.0, 12.0) for a in at for k in range(5)]
    return np.array(sorted(rows)).T


def selftest():
    ac = detector()
    for drop, want in ((0.0, "not shown"), (2.0, "changes after a coda")):
        _E[:] = [Encounter(str(s), *herd(np.random.default_rng((s, 5)), drop)).find_codas(ac) for s in range(3)]
        w = [world((k, False, None)) for k in range(-1, 99)]
        b = [world((k, True, None)) for k in range(-1, 99)]
        S, B = Score(w[1:]), Score(b[1:])
        now = S.verdict(w[0])
        got = reading(now, B.verdict(b[0]))
        print(f"planted {-drop:+.0f} dB: seen {now[0][0]:+.2f}, {got[0]}")
        assert got[0] == want
    print("self-test passed")


if __name__ == "__main__":
    main()
