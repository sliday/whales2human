"""Try to disqualify the 23 May slope counterexample on waveform or timing grounds."""

import argparse
import csv
from fractions import Fraction as F
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from continuous import S, source, weights
from independent import generate, readmod
from triage import inspect_roles
from influence import interaction


def sound(root, key, base, pool):
    old = readmod("missed-codas/find")
    waves = root / "S04" / (key + ".flac")
    t, _, ratio, _, _ = old.clicks(str(waves))

    def levels(marks, verify=False):
        indices = [np.argmin(abs(t - a / S)) for a in marks]
        if verify:
            assert all(t[i] == a / S for i, a in zip(indices, marks))
        return float(20 * np.log10(np.median(ratio[indices])))

    lows = [levels(m) for role, m, _ in base if role == 1]
    assert lows
    return [levels(m, True) - min(lows) for m in pool]


def local(root, key, duration, base, pool, labels, theta):
    levels = sound(root, key, base, pool) if pool else []

    def seq(ts, role, offset):
        vals = [F(t, S) + F(offset, 1000) for t in ts]
        return vals[0], role, vals

    raw = [seq(x, k, 0) for k, x, _ in base]
    options = [None] + list(itertools.product((0, 1), (-20, 0, 20)))
    rec = []
    for choices in itertools.product(options, repeat=len(pool)):
        existing = [(x[0], x[2][-1]) for x in raw if x[1] == 1]
        added = []
        clean = loud = True
        for x, choice, db in zip(pool, choices, levels):
            if choice is None:
                continue
            role, offset = choice
            new = seq(x, role, offset)
            added.append(new)
            if role == 1:
                loud &= db >= -6
                lo, hi = new[0], new[2][-1]
                clean &= not any(lo <= b and hi >= a for a, b in existing)
                existing.append((lo, hi))
        observations = generate(raw + added, 3, F(duration, S) - F(1, 5), F)
        x = np.array([p[1] for p in observations]).reshape(-1, theta.shape[1])
        y = np.array([p[2] for p in observations])
        before, after = expit(theta[:2] @ x.T)
        d = after - before

        # Derivative via differences of gains at +1 and -1.
        def gain(a):
            return float(np.sum((before - y) ** 2 - (before + a * d - y) ** 2))

        L = (gain(1) - gain(-1)) / 2
        Q = -(gain(1) + gain(-1)) / 2
        assert abs(L - 2 * d @ (y - before)) < 1e-10 and abs(Q - d @ d) < 1e-10
        rec.append(
            dict(
                n=len(y),
                code="".join(
                    "-" if c is None else "AB"[c[0]]
                    for c, label in zip(choices, labels)
                    if label in "yp"
                ),
                slope=L,
                square=Q,
                fixed=all(c is None or c[1] == 0 for c in choices),
                clean=clean,
                loud=loud,
                accepted=all(
                    label in "yp" or c is None for c, label in zip(choices, labels)
                ),
                complete=all(
                    (c is not None) == (label in "yp")
                    for c, label in zip(choices, labels)
                ),
                A=sum(c is not None and c[0] == 0 for c in choices),
                B=sum(c is not None and c[0] == 1 for c in choices),
            )
        )
    return rec, levels


def measure(group):
    slopes = [r["slope"] for r in group]
    stops = [r["slope"] / r["square"] for r in group]
    fail = [r for r in group if r["slope"] <= 0]
    result = dict(
        total=len(slopes),
        nonpositive=len(fail),
        min_slope=min(slopes),
        min_zero=min(stops),
        max_zero=max(stops),
    )
    if fail:
        r = min(fail, key=lambda item: (item["A"] + item["B"], item["slope"]))
        result["witness"] = dict(A=r["A"], B=r["B"], slope=r["slope"])
    return result


def main(root, out):
    labels = {}
    with (out / "candidates-private.csv").open() as f:
        for row in csv.DictReader(f):
            if row["review"] != "meta":
                labels.setdefault(row["record"], []).append(row["review"])
    beta = weights(out)
    data = {}
    db = []
    for name, duration, raw, pool in source(root, out):
        if not name.startswith("sw143a"):
            continue
        found, levels = local(
            root, name, duration, raw, pool, labels.get(name, []), beta
        )
        data[name] = found
        db.extend(v for v, j in zip(levels, labels.get(name, [])) if j in "yp")
    assert len(data) == 8 and len(db) == 3
    allrows = []
    for c in itertools.product(*data.values()):
        rows = {k: sum(r[k] for r in c) for k in ("n", "slope", "square", "A", "B")}
        rows.update(
            {
                k: all(r[k] for r in c)
                for k in ("fixed", "clean", "loud", "accepted", "complete")
            }
        )
        rows["code"] = "".join(r["code"] for r in c)
        allrows.append(rows)
    assert len(allrows) == 2401
    interaction(out, data)
    with (out / "readings.csv").open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["roles", "ticks", "linear_sum", "quadratic_sum"])
        for point in allrows:
            if point["accepted"] and point["fixed"]:
                writer.writerow(
                    [point["code"], point["n"], point["slope"], point["square"]]
                )
    outdata = {
        "accepted": len(db),
        "above_cut": sum(d >= -6 for d in db),
        "min_relative_db": min(db),
        "max_relative_db": max(db),
    }
    ref = json.loads((out / "omissions.json").read_text())["transfer"]
    for mode in ("fixed", "shift20"):
        full = [r for r in allrows if mode != "fixed" or r["fixed"]]
        approved = [r for r in full if r["accepted"]]
        sets = {
            "all": full,
            "accepted": approved,
            "all_present": [r for r in approved if r["complete"]],
            "A_optional": [r for r in approved if r["B"] == 0],
            "all_A": [r for r in approved if r["B"] == 0 and r["complete"]],
            "level_screen": [r for r in approved if r["loud"]],
            "overlap_screen": [r for r in approved if r["clean"]],
            "both_screens": [r for r in approved if r["clean"] and r["loud"]],
        }
        branch = {k: measure(v) for k, v in sets.items()}
        for name in ("all", "accepted"):
            check = ref[name][mode]["2018-05-23"]["shrink"]
            answer = branch[name]
            assert math.isclose(
                check["min_linear_sum"], answer["min_slope"], abs_tol=1e-6
            )
            assert math.isclose(check["min_zero"], answer["min_zero"], abs_tol=1e-6)
            if "witness" in check:
                assert check["witness"]["additions"] == sum(
                    answer["witness"][k] for k in ("A", "B")
                )
        outdata[mode] = branch
    outdata["triage"] = inspect_roles(
        root, out, beta, [r for r in allrows if r["accepted"]]
    )
    print(outdata, flush=True)
    (out / "roles.json").write_text(
        json.dumps(outdata, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    opt = cli.parse_args()
    main(opt.root, opt.out)
