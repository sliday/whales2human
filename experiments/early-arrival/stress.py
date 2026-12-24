"""Post-score timing and selection sensitivities. No baseline refit."""

import argparse
import csv
import json
import sys
from pathlib import Path
from bisect import bisect_left
from dataclasses import replace

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, may, s19a, load, manifest, checked, probabilities
from evaluate import assess, classification
from geometry import root_tilt, aggregate


def interval_sets(cases, width):
    """Return possible categories at each candidate, relaxing timing errors independently."""
    e = width * U // 1000
    starts = {tag: [r[0][0] for r in rows] for tag, rows in cases.other.items()}
    flags = np.zeros((3, len(cases.x)), bool)
    for i, (q, t) in enumerate(zip(cases.idx, cases.times)):
        a = starts[q]
        any_certain = some_early = must_ready = can_ready = False
        low = bisect_left(a, t - U - e)
        high = bisect_left(a, t + e)
        for z, _ in cases.other[q][low:high]:
            certain = z[0] - e >= t - U and z[0] + e < t
            any_certain |= certain
            clear = len(z) >= 3 and z[2] + e < t
            some_early |= not clear
            must_ready |= certain and clear
            can_ready |= len(z) >= 3 and z[2] - e < t
        flags[:, i] = not any_certain, some_early and not must_ready, can_ready
    assert np.all(flags.any(0))
    return flags


def stress(cases, p, width):
    o, e, g = interval_sets(cases, width)
    if width == 0:
        assert np.all(o.astype(int) + e + g == 1)
        assert np.array_equal(classification(cases), e.astype(int) + 2 * g)
    f = cases.first
    forced_e = e & ~o & ~g
    forced_o = o & ~e & ~g

    def mass(flag):
        return np.add.reduceat(p * flag, f)

    E = mass(e)
    outside_mass = mass(forced_o)
    cap = np.divide(
        E, E + outside_mass, out=np.zeros_like(E), where=E + outside_mass > 0
    ).sum()
    min_early = forced_e[f].sum()
    min_c = (~o[f]).sum() - mass(e | g).sum()
    max_c = (e[f] | g[f]).sum() - mass(~o).sum()
    low = min_early - cap
    return dict(
        ms=width,
        forced_E=int(min_early),
        cap_E=cap,
        lower_gap=low,
        excess_interval=[min_c, max_c],
        share_floor=low / max_c if low > 0 and min_c > 0 else None,
    )


def deletion_cost(cases, p):
    z = classification(cases)
    f = cases.first
    g, e, o = aggregate(p, f, [z == 2, z == 1, z == 0])
    r = (z[f] == 1).astype(float) - np.divide(
        e, e + o, out=np.zeros_like(e), where=e + o > 0
    )
    c = (z[f] > 0).astype(float) - g - e

    def need(w):
        return int(np.argmax(w.sum() - np.r_[0, np.cumsum(np.sort(w)[::-1])] <= 1e-10))

    den = np.divide(e, e + o, out=np.zeros_like(e), where=e + o > 0)
    return dict(
        zero=need(r),
        half=need(r - 0.5 * c),
        odds_for_E=root_tilt(den, (z[f] == 1).sum()),
        odds_for_half=root_tilt(den, (z[f] == 1).sum() - 0.5 * c.sum()),
    )


def prior_sensor_check(root, cases):
    # Index only the windows of preceding motion. #1927 intervals are inclusive.
    with (root / "faults.csv").open() as f:
        entries = list(csv.DictReader(f))
    rows = load("off-beat/score").load(root)[0]
    by = {r["line"]: r for r in rows}
    origins = [by[k]["end"] for k in cases.origin]
    assert all(z is not None for z in origins)
    assert len(origins) == 98058
    clock = {r["tag"][-4:]: [] for r in entries}
    for r in entries:
        clock[r["tag"][-4:]].append((float(r["start_s"]), float(r["end_s"])))

    def hit(tag, t):
        return any(t >= lo and t - 16 <= hi for lo, hi in clock.get(tag, []))

    # Sensor flags at target, with velocity from the original deployment only.
    cache = manifest("translator/sensors.sha256")
    descend = np.zeros(len(cases.first), bool)
    for tag in sorted(set(cases.tags)):
        (fn,) = [f for f in cache if tag[2:] + "prh" in f]
        mat = loadmat(
            checked(root / "S06" / fn, cache[fn]),
            squeeze_me=True,
            variable_names=["fs", "p"],
        )
        scale = int(2 * mat["fs"])
        for i in np.flatnonzero(cases.tags == tag):
            t = cases.times[cases.first[i]]
            a, b = [(scale * (t - z * U // 10) - 1) // (2 * U) for z in (3, 153)]
            descend[i] = mat["p"][a] - mat["p"][b] > 6
    assert (
        sum(hit(tag[2:], t / U) for tag, t in zip(cases.idx, cases.times))
        == cases.stats["hits"]
    )
    return descend, by


def audit(cases, root, old):
    p = probabilities(cases)
    ans = dict(
        stress=[stress(cases, p, ms) for ms in [0, 2, 5, 10, 20, 50, 100]],
        deletion=deletion_cost(cases, p),
    )
    if old:
        descend, by = prior_sensor_check(root, cases)

        def fast(marks):
            return len(marks) >= 5 and marks[4] - marks[0] < U // 2

        free = {
            k: [(z, n) for z, n in seq if not fast(z)] for k, seq in cases.other.items()
        }
        x = replace(cases, other=free)
        ans["no_rapid_A"] = assess(x, p, classification(x))
        own = {}
        for r in by.values():
            if r["focal"] == 1:
                own.setdefault(r["tag"], []).append(
                    [k * (U // 10**22) for k in r["clicks"]]
                )

        def shared(k, m):
            for b in own.get(k, []):
                if any(abs(m[0] - t) <= U // 1000 for t in b):
                    return True
                if sum(any(abs(x - y) <= U // 1000 for y in b) for x in m) >= 2:
                    return True
            return False

        z = replace(
            cases,
            other={
                k: [(m, i) for m, i in seq if not shared(k, m)]
                for k, seq in cases.other.items()
            },
        )
        ans["screen"] = assess(z, p, classification(z))
        slow = np.array(
            [
                not fast([k * (U // 10**22) for k in by[n]["clicks"]])
                for n in cases.target
            ]
        )
        for k, sel in [
            ("non_rapid_B", slow),
            ("not_down", ~descend),
            ("down", descend),
        ]:
            zz = cases.select(sel)
            ans[k] = assess(zz, p[np.repeat(sel, cases.lens)], classification(zz))
    return ans


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    output = {}
    for name, reader in [("S19A", s19a), ("S04", may)]:
        a = audit(reader(args.data), args.data, name == "S19A")
        output[name] = a
        print(name, a["deletion"])
        print("uncertainty", [(x["ms"], x["share_floor"]) for x in a["stress"]])
        for k, v in a.items():
            if k not in ("deletion", "stress"):
                print(k, v["n"], v["joins"], v["early"], v["share"], v["log_gain"])
    (args.out / "stress.json").write_text(
        json.dumps(
            output,
            sort_keys=True,
            indent=2,
            default=lambda v: v.item(),
            allow_nan=False,
        )
        + "\n"
    )
