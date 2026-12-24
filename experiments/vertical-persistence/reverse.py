"""An audit of direction in time on every possible integer grid phase."""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import result, match, lm


def measures(group):
    # gap before, gap now, gap after, error looking back and forward
    rows = []
    for r in group:
        x, y = r["x"], r["y"]
        past = abs(x[5] - y[5])
        now = abs(x[0] - y[0])
        future = now + r["change"]
        rows.append(
            [
                past,
                now,
                future,
                abs(past - now),
                abs(r["change"]),
                abs(r["change"]) - abs(past - now),
            ]
        )
    return np.array(rows).reshape(-1, 6)


def check(rows):
    x = measures(rows)
    if len(x) == 0:
        return [0, 0, 0]
    return [len(x), sum(x[:, 0] >= 30), sum(r["out"]["near"] for r in rows)]


def view(rows):
    c = check(rows)
    if not rows:
        return c
    return [c, measures(rows).mean(axis=0).round(3).tolist()]


def panel(risk, detail):
    matches = []
    diffs = []
    for a in lm.clocks:
        day = [r for r in risk if r["a"] == a]
        if not day:
            continue
        m = match(day)
        matches.extend(m)
        if detail:
            print(
                a,
                "marked",
                view([r for r in day if r["mark"]]),
                "empty",
                view([r for r in day if not r["mark"]]),
            )
        if len(m):
            marked, empty, _ = zip(*m)
            diff = (measures(marked) - measures(empty)).mean(axis=0)
            diffs.append(diff)
            if detail:
                print("paired", view(marked), view(empty), "delta", diff.round(4))
    obs = check([r for r in risk if r["mark"]])
    empty = check([r for r in risk if not r["mark"]])
    if detail:
        print("total", obs, empty)
    if not matches:
        return obs + empty + [0, 0, 0, np.nan, np.nan]
    pairs, ctrl, _ = zip(*matches)
    if detail:
        print(
            "pooled",
            view(pairs),
            view(ctrl),
            "date-balanced differences",
            np.mean(diffs, axis=0),
        )
    return (
        obs
        + empty
        + [len(pairs), check(pairs)[2], check(ctrl)[2], *np.mean(diffs, axis=0)[4:6]]
    )


def inventory(rows):
    for a in lm.clocks:
        seq = sorted((r for r in rows if r["a"] == a), key=lambda x: x["t"])
        if not seq:
            continue
        groups = []
        for r in seq:
            if not groups or r["t"] - groups[-1][-1]["t"] > 60:
                groups.append([])
            groups[-1].append(r)
        hits = lambda g: sum(r["out"]["near"] for r in g)
        print(
            a,
            "eligible pivot seconds",
            len(seq),
            "runs",
            len(groups),
            "first and any hits",
            hits([g[0] for g in groups]),
            sum(hits(g) > 0 for g in groups),
            "total positive seconds",
            hits(seq),
        )
        for g in groups:
            if hits(g):
                print(
                    "counterexample",
                    a,
                    "pivot range",
                    g[0]["t"],
                    g[-1]["t"],
                    "positive",
                    hits(g),
                    "of",
                    len(g),
                )


def main(data, repo):
    panels = [[], []]
    runs = []
    for phase in range(60):
        rows, _ = result(data, repo, phase=phase)
        near = [r for r in rows if r["near"]]
        runs.extend([r for r in near if r["mark"]])
        for i, z in enumerate(panels):
            z.append(panel([r for r in near if r["primary"] == (i == 0)], phase == 0))
        if phase % 10 == 0:
            print("phase", phase, flush=True)
    for i, table in enumerate(panels):
        z = np.array(table)
        print(
            "primary" if i == 0 else "auxiliary",
            "n before after (mark then empty), pairs, marked and empty after, error difference, time contrast",
        )
        v = np.ma.masked_invalid(z)
        print("range by phase", v.min(axis=0).filled(np.nan), v.max(axis=0).filled(np.nan))
        for col in [0, 3]:
            yes = z[:, col] > 0
            rate = z[yes, col + 2] / z[yes, col]
            print(
                "usable phases",
                len(rate),
                "any separation",
                sum(rate > 0),
                "rates",
                rate.min(),
                rate.max(),
            )
        print(
            "phase counts with matched data",
            sum(z[:, 6] > 0),
            "one or more splits either side",
            sum(z[:, 7] + z[:, 8] > 0),
            "negative error and time contrast",
            sum(z[:, 9] < 0),
            sum(z[:, 10] < 0),
        )
    inventory(runs)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
