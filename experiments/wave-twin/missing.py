"""Replace one counterpart, keeping timing slots and matching path delay and level."""

import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin as t
import verify as v


def options(events, levels, a, b, check):
    base = levels[events.index(a)]
    if base <= 0:
        return []
    if check:
        return [
            w
            for w, p in zip(events, levels, strict=True)
            if 10000 <= abs(a[0] - w[0]) <= 300000
            and abs(w[0] - b[0]) >= 10000
            and abs((a[2] - w[2]) - (a[0] - w[0])) <= 20
            and p > 0
            and max(p / base, base / p) <= 10**0.1
        ]
    ar = np.array(events)
    offset = ar[:, 0] - a[0]
    use = (
        (abs(offset) >= 10000)
        & (abs(offset) <= 300000)
        & (abs(ar[:, 0] - b[0]) >= 10000)
        & (abs(ar[:, 2] - a[2] - offset) <= 20)
    )
    p = np.array(levels)
    with np.errstate(divide="ignore"):
        use &= (p > 0) & (abs(10 * np.log10(p / base)) <= 1)
    return [events[i] for i in np.flatnonzero(use)]


def confidence(x, y, check):
    nx, ny = np.linalg.norm(x), np.linalg.norm(y)
    if not np.isfinite(nx * ny) or nx * ny == 0:
        return 0.0
    if check:
        return float(abs(1 - 0.5 * np.sum((x / nx - y / ny) ** 2)))
    return float(abs(x @ y) / (nx * ny))


def best(good, bad, check):
    # Accept all C >= t. Entire ties enter together.
    cap = F(1, 10)
    if check:
        # The first negative score that would breach the cap is forbidden.
        used = F(0)
        for edge, w in sorted(bad, reverse=True):
            used += w
            if used > cap:
                return sum(w for c, w in good if c > edge)
        return sum(w for c, w in good)
    positives = Counter()
    negatives = Counter()
    for c, w in good:
        positives[c] += w
    for c, w in bad:
        negatives[c] += w
    hits = errors = F(0)
    for edge in sorted(positives.keys() | negatives.keys(), reverse=True):
        errors += negatives[edge]
        if errors > cap:
            break
        hits += positives[edge]
    return hits


def summary(data, check):
    bydate = Counter(g for (_, g), pairs in data.items() if pairs)
    if not bydate:
        return np.nan, np.nan
    good = []
    bad = []
    rank = F(0)
    for (_, g), rows in data.items():
        for c, hit, arms in rows:
            wp = F(1, len(bydate) * bydate[g] * len(rows))
            good.append((c, wp * F(float(hit))))
            for values in arms:
                w = wp / (len(arms) * len(values))
                for val in values:
                    bad.append((val, w))
                    rank += w * (int(c > val) + F(int(c == val), 2))
    assert sum(w for _, w in bad) == 1
    return rank, best(good, bad, check)


def evaluate(s, events, pairs, check):
    def cut(x, k):
        return s[k, x[k] - 50 : x[k] + 50]

    if check:
        lev = [v.features([cut(x, 2)])[1][0] for x in events]
    else:
        lev = [t.powers(cut(x, 2)).sum() for x in events]

    def delta(a, b, k):
        waves = [cut(x, k) for x in [a, b]]
        if not check:
            return t.contrast(*waves)
        z, _ = v.features(waves)
        return z[1] - z[0] if z is not None else np.full(17, np.nan)

    witness = None
    rows = []
    locators = []
    for a, b in pairs:
        u = delta(a, b, 0)
        w = delta(a, b, 2)
        c = confidence(u, w, check)
        if check:
            hit = v.cost(*[v.features([cut(a, k), cut(b, k)]) for k in (0, 2)])
        else:
            hit = t.choice(u, w)
        arms = []
        for x, y in [(a, b), (b, a)]:
            values = []
            for z in options(events, lev, x, y, check):
                zc = confidence(u, delta(z, y, 2), check)
                values.append(zc)
                locators.append((a, b, x, z))
                if witness is None and hit == 1 and zc > c:
                    witness = (a[0], b[0], x[0], z[0], f"{c:.5f}", f"{zc:.5f}")
            if values:
                arms.append(values)
        if arms:
            rows.append((c, hit, arms))
    return rows, locators, witness


def audit(item, directory, check):
    _, _, channels, ratio, full, digest, name = item
    _, s = t.read_audio(directory / name, digest, channels)
    events, _ = t.links(*map(t.peaks, s), ratio, full)
    pairs = t.pairs(events)
    rows, keys, example = evaluate(s, events, pairs, False)
    if check:
        alt = list(map(v.marks, s))
        assert v.independent(alt, ratio, full, links_only=True) == events
        assert v.independent(alt, ratio, full)[1] == pairs
        other, ids, witness = evaluate(s, events, pairs, True)
        assert len(keys) == len(set(keys)) and keys == ids and witness == example
        for (c, h, arms), (d, k, arms2) in zip(rows, other, strict=True):
            assert h == k and abs(c - d) < 1e-9
            for x, y in zip(arms, arms2, strict=True):
                np.testing.assert_allclose(x, y, atol=1e-9, rtol=0)
        rows = other
    print(
        *item[:2],
        len(pairs),
        len(rows),
        sum(len(r[2]) for r in rows),
        len(keys),
        *(example or ["-"]),
        flush=True,
    )
    return rows


def forced(data):
    # Post-score descriptive baseline on exactly the replacement support.
    files = Counter(g for (_, g), rows in data.items() if rows)
    if not files:
        return float("nan")
    return sum(
        F(float(hit)) / (len(rows) * files[g] * len(files))
        for (_, g), rows in data.items()
        for _, hit, _ in rows
    )


def report(name, data, check):
    n = sum(len(rows) for rows in data.values())
    groups = len({g for (_, g), rows in data.items() if rows})
    endpoints = sum(len(arms) for rows in data.values() for _, _, arms in rows)
    swaps = sum(
        len(arm) for rows in data.values() for _, _, arms in rows for arm in arms
    )
    rank, ceiling = summary(data, check)
    decision = (
        "inconclusive"
        if n < 50 or groups < 4
        else ("reject" if ceiling < F(1, 2) else "unresolved")
    )
    print(
        name,
        n,
        groups,
        endpoints,
        swaps,
        f"{float(rank):.6f}",
        f"{float(ceiling):.6f}",
        f"{float(forced(data)):.6f}",
        decision,
    )


def main(directory, check):
    print(
        "rank date all supported endpoints substitutes first counterexample: qA qB qReplaced qDonor real decoy"
    )
    d = {}
    for item in t.sources((4, 5, 6, 7)):
        assert item[:2] not in d
        d[item[:2]] = audit(item, directory, check)
    print("label pairs groups endpoints substitutes order ceiling forced decision")
    for label, ranks in [
        ("combined", (4, 5, 6, 7)),
        ("first", (4, 5)),
        ("second", (6, 7)),
    ]:
        sub = {k: v for k, v in d.items() if k[0] in ranks}
        report(label, sub, check)
        for date in t.sizes(sub):
            report(date, {k: v for k, v in sub.items() if k[1] == date}, check)
            report("omit" + date, {k: v for k, v in sub.items() if k[1] != date}, check)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:] == ["--check"])
