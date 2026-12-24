"""Rebuild scored triples backwards, then compare a different optimizer to score.py output."""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit


def inputs(root):
    hashes = {
        line.split()[1]: line.split()[0]
        for line in Path(__file__)
        .parents[1]
        .joinpath("inputs.sha256")
        .read_text()
        .splitlines()
    }

    def verify(key):
        path = root / key
        assert sha256(path.read_bytes()).hexdigest() == hashes[key]
        return path

    table = verify("S19A/dswp-2014-2016-retagged-maor-2025.csv")
    segments = defaultdict(list)
    screening = defaultdict(list)
    with table.open() as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            t = r["Tag"][2:]
            start = round(Decimal(r["TsTo"]) * 10**6)
            span = round(Decimal(r["Duration"]) * 10**6)
            gaps = [
                round(Decimal(r[f"ICI{k}"]) * 10**6)
                for k in range(1, min(41, int(r["nClicks"])))
            ]
            valid = (
                len(gaps) == 4
                and min(gaps) > 0
                and span > 0
                and abs(sum(gaps) - span) <= 2000
            )
            mark = {
                "i": i,
                "t": start,
                "d": span,
                "end": start + span,
                "n": int(r["nClicks"]),
                "g": gaps,
                "v": valid,
                "c": valid and sum(gaps[:2]) >= 1.5 * sum(gaps[2:]),
                "role": r["Whale"],
            }
            if r["Focal"] != "0.0":
                screening[t].append(mark)
            segments[t, r["REC"]].append((r["Focal"] == "1.0", mark))
    for t, fold, stop in zip(
        [
            "106a",
            "114b",
            "119a",
            "061b",
            "078a",
            "085a",
            "090a",
            "091b",
            "097a",
            "100b",
            "103a",
            "115b",
            "133a",
        ],
        "abcdcccccbefb",
        [30625, 23360, 33440, 26800, 35570, 34230] + [float("inf")] * 7,
    ):
        year = (
            "14"
            if t in ["106a", "114b", "119a"]
            else "16"
            if t in ["103a", "115b", "133a"]
            else "15"
        )
        press = loadmat(
            verify(f"S06/sw{year}_{t}prh10.mat"), squeeze_me=True, variable_names=["p"]
        )["p"]
        limit = min(stop * 10**6, len(press) * 10**5)
        rivals = [
            m
            for tag, marks in screening.items()
            if tag != t and tag[:3] == t[:3]
            for m in marks
        ]
        for (tag, rec), items in segments.items():
            if tag != t:
                continue
            own = sorted([m for focal, m in items if focal], key=lambda m: m["t"])
            other = sorted(
                [m for focal, m in items if not focal], key=lambda m: m["end"]
            )
            for j in range(len(own) - 1, 0, -1):
                p, x = own[j - 1 : j + 1]
                if (
                    not p["v"]
                    or max(x["t"], x["end"]) >= limit
                    or not 2 <= x["n"] <= 41
                    or min(x["g"]) <= 0
                ):
                    continue
                if any(sum(m["t"] == w["t"] for m in own) > 1 for w in [p, x]):
                    continue
                opts = [m for m in other if m["t"] > p["t"] and m["end"] > p["end"]]
                if not opts:
                    continue
                a = opts[0]
                issue = a["end"] + 250000
                if (
                    not a["v"]
                    or a["end"] - p["end"] > 10**7
                    or not 0 < x["t"] - issue <= 10**7
                ):
                    continue
                if len(opts) > 1 and a["end"] == opts[1]["end"]:
                    continue
                if any(m != a and a["t"] <= m["t"] <= issue for m in other):
                    continue
                if any(
                    u["n"] == v["n"]
                    and max(map(lambda b, c: abs(b - c), u["g"], v["g"])) <= 2000
                    for u, v in [(p, a)] + [(m, s) for s in rivals for m in (p, x)]
                ):
                    continue
                vec = []
                for side in [own, other]:
                    past = [
                        m
                        for m in side
                        if m != p and m["t"] >= a["t"] - 60000000 and m["end"] < a["t"]
                    ]
                    n = sum(m["v"] for m in past)
                    vec.extend(
                        [
                            np.log1p(len(past)),
                            n / (len(past) or 1),
                            sum(m["c"] for m in past) / (n or 1),
                        ]
                    )
                    if side is own:
                        pace = min(
                            [(p["t"] - m["t"]) / 1e6 for m in past if m["t"] < p["t"]]
                            or [60]
                        )
                end = a["t"] // 100000
                w = press[end - 50 : end].astype(float)
                assert len(w) == 50 and np.isfinite(w).all()
                vec.extend(
                    [
                        len({m["role"] for m in past}),
                        np.log1p(pace),
                        np.log(sum(p["g"][:2]) / sum(p["g"][2:])),
                        p["c"],
                        np.log(p["d"] / 1e6),
                        np.log(a["d"] / 1e6),
                        np.log1p((a["end"] - p["end"]) / 1e6),
                        p["end"] >= a["t"],
                        w.mean(),
                        w[-1] - w[0],
                        a["c"],
                    ]
                )
                yield (
                    (p["i"], a["i"], x["i"]),
                    fold,
                    (t, rec, a["role"]),
                    vec,
                    x["n"],
                    (a["d"], sum(a["g"])),
                )


def verify_scores(root, log):
    ids, groups, keys, features, counts, spans = zip(*inputs(root))
    target = [int(n != 5) for n in counts]
    print("return counts", Counter(counts), "excerpts", len({key[:2] for key in keys}))
    y = np.array(target)
    folds = np.array(groups)
    design = np.array(features)
    printed = {}
    for line in log.read_text().splitlines():
        fields = line.split()
        if fields and fields[0].isnumeric():
            printed[tuple(map(int, fields[:3]))] = (
                fields[4] == "True",
                *map(float, fields[5:7]),
            )
    assert len(printed) == len(ids) and set(printed) == set(ids)
    expected = np.array([printed[i] for i in ids])
    assert np.array_equal(expected[:, 0], y)
    probs = np.zeros((len(y), 2))
    for f in set(groups):
        test = folds == f
        for j, cols in enumerate((design[:, :-1], design)):
            train = cols[~test]
            sd = train.std(0)
            z = (cols - train.mean(0)) / np.where(sd < 1e-12, np.inf, sd)
            z = np.column_stack((z, np.ones(len(y))))

            def objective(w, z=z, test=test):
                linear = z[~test] @ w
                shrink = 10 * w
                shrink[-1] = w[-1]
                value = (
                    np.logaddexp(0, linear).sum() - linear @ y[~test] + shrink @ w / 2
                )
                return value, z[~test].T @ (expit(linear) - y[~test]) + shrink

            res = minimize(
                objective,
                np.zeros(z.shape[1]),
                method="BFGS",
                jac=True,
                options={"gtol": 1e-8},
            )
            assert max(abs(res.jac)) < 1e-5
            probs[test, j] = expit(z[test] @ res.x)
    diff = np.max(abs(probs - expected[:, 1:]))
    assert diff < 1e-6
    losses = (probs - y[:, None]) ** 2
    print(len(ids), sum(target), "max probability discrepancy", diff)
    print(
        "Brier",
        np.mean([losses[folds == f].mean(0) for f in sorted(set(groups))], axis=0),
    )
    # Post hoc: where can rotation separate the cue from the local setting?
    shapes = defaultdict(set)
    for k, c in zip(keys, design[:, -1]):
        shapes[k].add(int(c))
    print("blocks", len(shapes), Counter(map(len, shapes.values())))
    for n in (1, 2):
        pick = np.array([len(shapes[k]) == n for k in keys])
        for c in [0, 1]:
            sel = pick & (design[:, -1] == c)
            print(
                "shapes",
                n,
                "compressed",
                c,
                "cases",
                sel.sum(),
                "switches",
                y[sel].sum(),
            )
        print("pooled errors", losses[pick].mean(0))

    # Post hoc comparison of duration ranges, repeated using gap sums.
    for key in sorted(shapes):
        if len(shapes[key]) < 2:
            continue
        fast = [i for i, k in enumerate(keys) if k == key and design[i, -1]]
        rest = [i for i, k in enumerate(keys) if k == key and not design[i, -1]]
        differences = [
            min(spans[i][j] for i in fast) - max(spans[i][j] for i in rest)
            for j in (0, 1)
        ]
        print(
            "shortest compressed minus longest other (us)",
            key[0],
            min(ids[i][1] for i in fast + rest),
            len(fast),
            len(rest),
            *differences,
        )


if __name__ == "__main__":
    verify_scores(Path(sys.argv[1]), Path(sys.argv[2]))
