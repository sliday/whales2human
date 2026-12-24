"""Recompute the main contrasts from public aggregates, without audio or third-party packages."""

from pathlib import Path
from collections import Counter
from fractions import Fraction
from itertools import product, combinations_with_replacement
from math import prod, isclose, factorial, lcm
import csv
import json

HERE = Path(__file__).resolve().parent / "results"


def rows(root, name):
    with (root / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def total(data, key):
    return sum(float(r[key]) for r in data)


def compare(got, want):
    if not isclose(got, want, rel_tol=0, abs_tol=1e-7):
        raise ValueError((got, want))


def bounds(clips):
    # The denominators can change when inserting a wearer start.
    low, high = [total(clips, k) for k in ("lower_sum", "upper_sum")]
    n, m = [total(clips, k) for k in ("min_n", "max_n")]
    assert 0 < n <= m and low <= high
    return low / (n if low < 0 else m), high / (m if high < 0 else n)


def clip_bootstrap(clips, field="sum_gain", within_tag=False):
    """Exact distribution of the ratio on resampled clips, conditional on fixed predictions."""
    blocks = {}
    sizes = []
    gains = []
    for i, r in enumerate(clips):
        tag = r["record"].split("_")[0] if within_tag else "day"
        blocks.setdefault(tag, []).append(i)
        sizes.append(int(r["n"]))
        gains.append(Fraction(str(r[field])))
    if not sizes or min(sizes) <= 0:
        raise ValueError("Empty clip or day")
    # Convert each published decimal sum once. No rounding in CDF comparisons.
    unit = lcm(*(d.denominator for d in gains))
    numerators = [int(x * unit) for x in gains]

    def draws(block):
        for ids in combinations_with_replacement(block, len(block)):
            # Distinct ordered samples represented by this sorted draw.
            mass = factorial(len(block)) // prod(
                factorial(k) for k in Counter(ids).values()
            )
            yield sum(numerators[i] for i in ids), sum(sizes[i] for i in ids), mass

    values = []
    for pick in product(*(draws(group) for group in blocks.values())):
        x, n, w = zip(*pick)
        values.append((Fraction(sum(x), sum(n) * unit), prod(w)))
    values.sort()
    count = prod(len(g) ** len(g) for g in blocks.values())
    assert sum(w for value, w in values) == count
    tail = sum(w for value, w in values if value <= 0)

    def endpoint(r):
        cumulative = 0
        for value, w in values:
            cumulative += w
            if 40 * cumulative >= r * count:
                return float(value)
        raise AssertionError("Incomplete mass")

    return dict(
        low=endpoint(1),
        high=endpoint(39),
        nonpositive=tail,
        draws=count,
        fraction=tail / count,
        compositions=len(values),
    )


def bootstrap_panel(clips):
    return {
        label: clip_bootstrap(clips, field)
        for label, field in [("brier", "sum_gain"), ("nats", "sum_log_gain")]
    }


def check(root=HERE):
    if not __debug__:
        raise ValueError("Enable assertions")
    days = rows(root, "dates.csv")
    assert len(set(r["date"] for r in days)) == len(days) == 15
    for panel, sets, count, early in [("S19A", 860, 229, 167), ("S04", 248, 53, 39)]:
        group = [r for r in days if r["source"] == panel]
        assert (total(group, "sets"), total(group, "joins"), total(group, "early")) == (
            sets,
            count,
            early,
        )
        excess = count - total(group, "expected")
        residual = early - total(group, "cap_early")
        assert residual > excess / 2 > 0
        print(f"{panel}  {early}/{count} early   ratio {residual / excess:.4%}")
    data = rows(root, "influence.csv")
    assert len(set(r["record"] for r in data)) == len(data) == 17
    assert prod(int(r["local_checks"]) for r in data) == 7**16
    assert sum(int(r["local_checks"]) for r in data) == 2885
    fragile = []
    for date in ("2018-05-20", "2018-05-23"):
        clips = [r for r in data if r["date"] == date]
        all_n = total(clips, "n")
        all_gain = total(clips, "sum_gain")
        (day,) = [r for r in days if r["date"] == date]
        assert all_n == int(day["ticks"]) and total(clips, "starts") == int(
            day["starts"]
        )
        compare(all_gain / all_n, float(day["brier_gain"]))
        compare(total(clips, "sum_log_gain") / all_n, float(day["log_gain"]))
        intervals = bootstrap_panel(clips)
        for key, value in intervals.items():
            print(
                f"{date}  {key} clip percentiles [{value['low']:+.8f}, {value['high']:+.8f}], fraction <=0 {value['fraction']:.6f}"
            )
            if date.endswith("23"):
                assert value["low"] < 0 < value["high"]
            else:
                assert value["low"] > 0
        if len({r["record"].split("_")[0] for r in clips}) > 1:
            strat = clip_bootstrap(clips, within_tag=True)
            print(
                f"{date}  Brier within tags [{strat['low']:+.8f}, {strat['high']:+.8f}]"
            )
        lo, hi = bounds(clips)
        assert lo > 0 if date.endswith("20") else hi < 0
        cap = total(clips, "max_exposed_error") / total(clips, "min_n")
        print(
            f"{date}  gain {all_gain / all_n:+.7f}   outer [{lo:+.7f}, {hi:+.7f}]   E cap {cap:.7f}"
        )
        if date.endswith("23"):
            assert cap < 0.005
        for r in clips:
            compare(float(r["sum_gain"]), float(r["n"]) * float(r["gain"]))
            left = [s for s in clips if s["record"] != r["record"]]
            gain = total(left, "sum_gain") / total(left, "n")
            compare(gain, float(r["without"]))
            a, b = bounds(left)
            compare(a, float(r["continuous_lower"]))
            compare(b, float(r["continuous_upper"]))
            assert gain * all_gain > 0
            if a <= 0 <= b:
                fragile.append(r["record"])
    assert fragile == ["sw143a_Coda_7"]
    (clip,) = [r for r in data if r["record"] == fragile[0]]
    readings = rows(root, "readings.csv")
    assert len(readings) == 27 and {r["roles"] for r in readings} == {
        "".join(v) for v in product("-AB", repeat=3)
    }
    # Clip 7 has no extra candidate, so its error sum is fixed in all 27 readings.
    assert int(clip["local_checks"]) == 1
    changes, adverse = [], []
    for r in readings:
        linear, quad = float(r["linear_sum"]), float(r["quadratic_sum"])
        net = linear - quad
        assert net < 0 < quad
        if linear < 0:
            adverse.append(r["roles"])
        if net > float(clip["sum_gain"]):
            changes.append(r["roles"])
            without = (net - float(clip["sum_gain"])) / (
                int(r["ticks"]) - int(clip["n"])
            )
            print(
                f"{r['roles']}  gain {net / int(r['ticks']):+.7f}   without clip 7 {without:+.7f}"
            )
    assert changes == ["AB-"] and sorted(adverse) == ["-BA", "B-A", "BAA"]
    v = json.loads((root / "certificate.json").read_text())
    w = v["construction"]
    for i, key in enumerate(("original", "refit")):
        c = v[key]
        remaining = c["margin_floor"] - c["loss_ceiling"]
        assert (
            c["scale"] == w["scale"] == 10**12
            and c["window_budget"] == 4
            and w["trains"] == 5
        )
        assert c["excess_floor"] > 0 and w["excess_floors"][i] > 0 and w["inside_file"]
        assert (
            remaining == c["margin_remaining_floor"]
            and remaining > 0 > w["margin_ceilings"][i]
        )
    print("PASS 15 dates, 17 recordings, 27 role assignments, 4/5 margin signs")


if __name__ == "__main__":
    check()
