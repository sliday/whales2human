"""Refine the hidden-opportunity cost of covering a winner."""

from pathlib import Path
import argparse
import itertools
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from budget import ordered, sweep, totals, prices
from cohorts import may, s19a, probabilities
from evaluate import classification


def extra_mass(cases, p, z, maxk):
    """Upper limit on jointly covered O mass, excluding the chosen option."""
    q = np.zeros((maxk + 1, len(cases.first)))
    for i, (start, n) in enumerate(zip(cases.first, cases.lens)):
        if z[start] == 2:
            continue
        ix = slice(start, start + n)
        other = (z[ix] == 0) * p[ix]
        other[0] = 1.0
        index = ordered(cases.idx[ix], cases.times[ix])
        q[1:, i] = np.maximum(0.0, np.array(list(sweep(index, other, maxk))) - 1.0)
    return q


def charges(f, p, z, t, extra):
    e = p * (z == 1)
    o = p * (z == 0)
    other = e + o
    other[f] = 0.0
    rem = np.add.reduceat(other, f)
    s = rem + (e + o)[f]
    denom = np.repeat(s, np.diff(np.r_[f, len(z)]))
    w = np.divide(o, denom, out=np.zeros_like(o), where=denom > 0) - t * o
    q = p[f]
    # Other O is the only mass that may confer an interaction benefit.
    o[f] = 0.0
    obs_o = np.add.reduceat(o, f)
    obs_e = np.add.reduceat(e, f)
    cross = np.divide(q, s * rem, out=np.zeros_like(q), where=(rem > 0) & (z[f] != 2))
    cap = np.minimum(extra, obs_o)
    w[f] = np.select(
        [(z[f] == 0), (z[f] == 1) & (rem > 0)],
        [t * (1 - q) + (obs_e + cap) * cross, 1 - (obs_o - cap) * cross],
        default=0.0,
    )
    assert np.min(w) >= -1e-9
    return np.maximum(0.0, w)


def study(cases, ref):
    p = probabilities(cases)
    f = cases.first
    z = classification(cases)
    index = ordered(cases.idx, cases.times)
    start, d = totals(p, z, f)
    maxk = min(q["trains"] for q in ref["zero"]["witnesses"].values() if q["trains"])
    extra = extra_mass(cases, p, z, maxk)
    result = {}
    for k, t in [("half", 0.5), ("zero", 0)]:
        margin = start - t * d
        base = prices(p, z, f, t)
        checked = {0: 0.0}

        def ok(n):
            if n not in checked:
                w = charges(f, p, z, t, extra[n])
                assert np.max(w - base) < 1e-9
                checked[n] = list(sweep(index, w, n))[-1]
            return checked[n] < margin - 1e-8

        lo = ref[k]["bound"]["guaranteed"]
        hi = min(q["trains"] for q in ref[k]["witnesses"].values() if q["trains"])
        witness = hi
        assert ok(lo) and not ok(hi)
        while hi - lo > 1:
            b = (lo + hi) // 2
            if ok(b):
                lo = b
            else:
                hi = b
        protected = min(lo, ref["positive_excess"]["guaranteed"])
        result[k] = dict(
            margin=margin,
            certified=protected,
            loss_bound=checked[protected] if protected in checked else None,
            next_bound=checked[hi],
            first_unprotected=protected + 1,
            witness=witness,
            tight=(protected + 1 == witness),
        )
    return result


def verify():
    # Compare the exact fixed-coverage loss with every admissible label change.
    ncases = 0
    for n in (1, 2, 3, 4):
        p = np.arange(1, n + 1, dtype=float)
        p /= p.sum()
        f = np.array([0])
        for z0 in itertools.product(range(3), repeat=n):
            z = np.array(z0)
            num, den = totals(p, z, f)
            for mask in itertools.product([0, 1], repeat=n):
                covered = np.array(mask, bool)
                options = [range(v, 3) if ok else [v] for ok, v in zip(mask, z0)]
                trial = [totals(p, np.array(m), f) for m in itertools.product(*options)]
                co = covered & (z == 0)
                co[0] = False
                for t in (0, 0.5, 1):
                    w = charges(f, p, z, t, np.array([float(p[co].sum())]))
                    actual = num - t * den - min(a - t * b for a, b in trial)
                    assert abs(actual - w[covered].sum()) < 1e-11
                    ncases += 1
    return ncases


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    opt = cli.parse_args()
    baseline = json.loads((opt.out / "budget.json").read_text())
    result = {"checks": verify()}
    for k, read in [("S04", may), ("S19A", s19a)]:
        result[k] = study(read(opt.root), baseline[k])
        print(k, result[k], flush=True)
    (opt.out / "sharp.json").write_text(
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
