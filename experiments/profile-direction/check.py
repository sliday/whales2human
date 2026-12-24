"""Rebuild from the older known() filter and squared costs. Run without -O."""

import hashlib
import json
import sys
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from contact_signals import known


def catalogue(path):
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    ):
        raise ValueError("Wrong S01")
    rows = [
        (datetime.strptime(d, "%d/%m/%Y").date().isoformat(), u, i, n, g)
        for (kind, u, i), calls in known(path).items()
        if kind == "5R1"
        for d, n, g in calls
    ]
    df = pd.DataFrame(rows, columns=["day", "unit", "who", "id", "gaps"])
    df = df.sort_values("id").drop_duplicates(["day", "unit", "who", "gaps"])
    g = np.array(df.gaps.tolist())
    df[["a", "b", "c", "d"]] = np.log(g) - np.log(g.sum(1))[:, None]
    df["duration"] = np.log(g.sum(1) / 1e9)
    return df


def component_bound(flips):
    # Check sparse connected components independently by dense transitive closure.
    linked = ~flips
    n = connected_components(linked, directed=False, return_labels=False)
    for k in range(len(linked)):
        linked |= linked[:, k, None] & linked[None, k, :]
    assert len(np.unique(linked, axis=0)) == n
    return int(n - 1)


def votes(x, y, refs):
    def advantage(z):
        return ((z - refs[1]) ** 2 - (z - refs[0]) ** 2).sum(axis=1)

    change = (advantage(x)[:, None] - advantage(y)[None, :]) / 2
    return np.where(abs(change) <= 1e-12, 0, np.sign(change))


def run(path, report):
    df = catalogue(path)
    assert len(df) == report["audit"]["retained"]
    checks = {(r["day"], r["unit"], *r["pair"]): r for r in report["pairs"]}
    challenges = {(r["day"], r["unit"], *r["pair"], r["a"]): r for r in report["triples"]}
    results = []
    for (day, unit), group in df.groupby(["day", "unit"]):
        names = sorted(group.who.unique())
        for b, c in combinations(names, 2):
            key = (day, unit, b, c)
            history = df[(df.day < day) & (df.unit == unit) & df.who.isin([b, c])]

            def refs(h, b=b, c=c):
                if any((h.who == i).sum() < 3 for i in [b, c]):
                    return None
                return (
                    h.groupby("who").mean(numeric_only=True).loc[[b, c], "a":"duration"].to_numpy()
                )

            full = refs(history)
            if full is None:
                assert key not in checks
                continue
            r = checks.pop(key)
            earlier = {d: refs(history[history.day != d]) for d in sorted(history.day.unique())}
            assert earlier.keys() == r["deletions"].keys()

            def data(i, group=group):
                return group[group.who == i].loc[:, "a":"duration"].to_numpy()

            x, y = data(b), data(c)
            assert len(x) * len(y) == r["n"]
            duration = (votes(x[:, 4:], y[:, 4:], full[:, 4:]).mean() + 1) / 2
            assert np.isclose(duration, r["duration"])
            safe = True
            for day_out, v in {"full": full, **earlier}.items():
                expected = r["shape"] if day_out == "full" else r["deletions"][day_out]
                if v is None:
                    assert expected is None
                    safe = False
                    continue
                actual = (votes(x[:, :4], y[:, :4], v[:, :4]).mean() + 1) / 2
                assert np.isclose(actual, expected)
                if (full[0, :4] - full[1, :4]) @ (v[0, :4] - v[1, :4]) <= 1e-12:
                    safe = False
            row = {
                "day": day,
                "pair": [b, c],
                "keep": safe,
                "shape": r["shape"],
                "duration": r["duration"],
                "bounds": [],
            }
            results.append(row)
            for a in sorted(set(names) - {b, c}):
                z = data(a)[:, :4]
                if len(z) < 2:
                    continue
                test = challenges.pop((*key, a))
                base = votes(z, z, full[:, :4])
                any_flip = np.zeros_like(base, dtype=bool)
                ties = base == 0
                lost = False
                for d, v in earlier.items():
                    if v is None:
                        lost = True
                        continue
                    alt = votes(z, z, v[:, :4])
                    flip = alt * base < 0
                    any_flip |= flip
                    ties |= alt == 0
                    row["bounds"].append([a, d, int(flip.sum() // 2), component_bound(flip)])
                assert test["union_bound"] == component_bound(any_flip)
                assert test["flip"] == any_flip.sum() // 2
                assert test["total"] == len(z) * (len(z) - 1) // 2
                assert test["lost"] == test["total"] * lost
                assert test["tie"] == np.triu(ties, 1).sum()
                assert test["robust"] == (0 if lost else np.triu(~(any_flip | ties), 1).sum())
    assert not checks and not challenges
    table = pd.DataFrame(results)

    def means(t):
        return t.groupby("day")[["shape", "duration"]].mean().mean().to_dict()

    for k, v in means(table).items():
        assert np.isclose(v, report["overall"][k])
    return {"checked": results, "retained": means(table[table.keep])}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(run(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))))
