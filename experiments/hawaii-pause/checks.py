"""Looks after the score, none planned. checks.py INPUTS [--part 1|2]"""
import math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

N = 200


def to_the_end_of_the_spell(series, listener=None):
    """T-465's rule: a silence without an own start counts until the last call of the spell (30 s gaps), at most 60 s."""
    cases = []
    for name, (a, e, d, g) in series.items():
        reach, spell = np.maximum.accumulate(e), np.zeros(len(a), int)
        spell[1:] = np.cumsum(a[1:] - reach[:-1] > 30)
        for i in range(len(a)):
            later = np.flatnonzero((np.abs(d - d[i]) < s.APART) & (g == g[i]) & (np.arange(len(a)) > i))
            if (listener is not None and d[i] != listener) or len(later) and a[later[0]] <= e[i]:
                continue
            ends = len(later) and spell[later[0]] == spell[i] and a[later[0]] - e[i] <= 60
            length = a[later[0]] - e[i] if ends else min(60, e[spell == spell[i]].max() - e[i])
            if length > 0:
                cases.append((name, i, e[i], length if ends else -length))
    return cases


def old_rule(series, **kw):
    """Raw hazard ratio when silences that never ended are compared too, as T-465 does."""
    cases = to_the_end_of_the_spell(series, 0.0 if kw else None)
    ended = {k for k, c in enumerate(cases) if c[3] > 0}
    event, member, X = s.table(series, [c[:3] + (abs(c[3]),) for c in cases], **kw)
    keep = np.isin(event, list(ended))
    return math.exp(s.fit(event[keep], member[keep], X[keep])[0][0])


def old_world(job):
    series, k, mix, kw = job
    return old_rule(mix(series, np.random.default_rng((s.SEED, 3, k))), **kw)


def busy(series, need=2):
    """Keep a listener's silence only if at least `need` near codas of others ended in the minute before it began."""
    def chosen(world, listener=None, plain=s.silences):
        out = []
        for c in plain(world, listener):
            a, e, d, g = world[c[0]]
            near = (np.abs(d - d[c[1]]) >= s.APART) & (g == g[c[1]])
            if ((e[near] > c[2] - 60) & (e[near] <= c[2])).sum() >= need:
                out.append(c)
        return out
    return chosen


def main():
    folder = sys.argv[1]
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "12"
    series, _ = s.hawaii(folder)
    if "1" in part:
        with ProcessPoolExecutor(8) as pool:
            wearers = s.tags(folder)
            for where, calls, mix, kw in (("off Hawaii", series, s.scramble, {}), ("on the tags", wearers, s.together, dict(stratum=str))):
                worlds = np.array(list(pool.map(old_world, [(calls, k, mix, kw) for k in range(N)], chunksize=8)))
                now = old_rule(calls, **kw)
                print(f"T-465's follow-up rule {where}: raw HR {now:.2f}, no-effect worlds {np.median(worlds):.2f}, "
                      f"{(worlds <= now).sum()} of {N} as low")
            r = s.summary(series, pool, nulls=N)
            s.show("as scored, 200 moved worlds", r)
            T, cases = r["table"], r["name"]
            print("   standard errors: 10-minute blocks %.3f, sandwich %.3f, 5-minute blocks %.3f, encounters %.3f" % (
                s.jackknife(T, s.units(cases))[0], s.spread(T, s.fit(*T)[0], s.units(cases)),
                s.jackknife(T, s.units(cases, 300))[0],
                s.jackknife(T, np.array([hash(c[0][:10]) for c in cases]))[0]))
            t = s.summary(wearers, pool, s.together, 0.0, N, stratum=str)
            gap, se = r["b"] - t["b"], math.hypot(r["se"], t["se"])
            print(f"Hawaii over tags: {math.exp(gap):.2f} ({math.exp(gap - 1.96 * se):.2f}-{math.exp(gap + 1.96 * se):.2f})")
    if "2" in part:
        for apart in (0.5, 1.5, 2.5):
            s.APART = apart
            with ProcessPoolExecutor(8) as pool:
                s.show(f"another caller from {apart} ms", s.summary(s.hawaii(folder)[0], pool, nulls=N))
        s.APART = 1.0
        plain = s.silences
        for need in (1, 3):
            s.silences = busy(series, need)
            with ProcessPoolExecutor(8) as pool:
                s.show(f"{need}+ near codas in the minute before", s.summary(series, pool, nulls=N))
        s.silences = plain


if __name__ == "__main__":
    main()
