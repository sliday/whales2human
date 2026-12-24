"""Independent source selection, design checks, likelihood fits and robustness calculation."""

from bisect import bisect_left
from decimal import Decimal as D
from fractions import Fraction as F
from importlib.util import spec_from_file_location, module_from_spec
from math import ceil
from pathlib import Path
import argparse
import csv
import json
import math

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

P = Path(__file__).resolve().parents[1]


def readmod(name):
    s = spec_from_file_location("alt", P / (name + ".py"))
    mod = module_from_spec(s)
    s.loader.exec_module(mod)
    return mod


def bounds(root):
    with (root / "deployments.csv").open() as f:
        return {
            "sw" + r["tag"][-4:]: (
                int(r["on_whale_s"]) + 90,
                int(r["off_whale_s"]) - 30,
            )
            for r in csv.DictReader(f)
        }


def before(root):
    impl = readmod("before-joining/check")
    tags, _, bad = impl.rebuild(root)
    lim = bounds(root)
    # Reuse the independent #1810 checker, not the primary parser.
    baseline = {ix: x[:, :17] for d, ix, x, pair in impl.races(root)}
    for tag, rows in sorted(tags.items()):
        if tag in ("sw078c", "sw091a", "sw133a"):
            continue
        rows.sort(key=lambda r: (r.t, r.i))
        waits = list(impl.intervals(rows, bad))
        if not waits:
            continue
        lo, hi = lim[tag]
        (file,) = (root / "S06").glob("*_" + tag[2:] + "prh*.mat")
        s = loadmat(file, variable_names=["p", "A", "fs"], squeeze_me=True)
        fs = D(str(s["fs"]))
        donors = sorted(
            [
                (
                    r.t,
                    r.t + sum(r.gaps[:2])
                    if len(r.gaps) >= 2 and min(r.gaps[:2]) > 0
                    else D("Infinity"),
                )
                for r in rows
                if r.a
            ]
        )
        for w in waits:
            if not w.target or w.target not in baseline:
                continue
            risk = [
                u
                for u in waits
                if u.wait + D("1e-9") >= w.wait and lo <= u.end + w.wait <= hi
            ]
            risk.remove(w)
            risk.insert(0, w)
            t = [u.end + w.wait for u in risk]
            ix = np.array(
                [
                    [ceil(fs * (v - D(".3") - D(i) / 10)) - 1 for i in range(21)]
                    for v in t
                ]
            )
            old = np.array([ceil(fs * (v - D("15.3"))) - 1 for v in t])
            delta = s["p"][ix[:, 0]] - s["p"][old]
            scale = np.sqrt((np.diff(s["A"][ix], axis=1) ** 2).sum(2))
            x = np.column_stack(
                [
                    baseline[w.target],
                    np.log(1e-10 + scale[:, :10].mean(1)),
                    np.log(1e-10 + scale[:, 10:].mean(1)),
                    delta > 6,
                    delta < -6,
                ]
            )
            recent = []
            for v in t:
                begin = bisect_left(donors, (v - D("1.1"),))
                r = bisect_left(donors, (v + D(".1"),))
                recent.append(
                    [
                        (F(v - p), F(v - q) if q.is_finite() else F(-10))
                        for p, q in donors[begin:r]
                    ]
                )
            yield (tag, w.i), x, recent


def maybook(root):
    impl = readmod("may_wearer_join_check")
    names = impl.check_inputs(str(root))
    book = impl.read_sheets(str(root), names)
    impl.flag_duplicates(book)
    impl.clusters(book)
    return impl, book


def later(root):
    impl, book = maybook(root)
    cases = impl.build_cases(book)[0]
    arr = impl.sheet_arrays(book)
    for i, d, members in impl.risk_structure(cases):
        order = [i] + [j for j in members if j != i]
        x, cl = [], []
        for j in order:
            c = cases[j]
            t = c["E"] + d
            key = impl.cov_key(arr[c["stem"]], t, 1, 2, 60)[0]
            x.append(impl.key_to_x(key)[1:])
            cl.append(
                [
                    (t - r.first, t - r.times[2] if len(r.times) >= 3 else F(-10))
                    for r in book[c["stem"]]["rows"]
                    if r.focal == 0
                    and r.first is not None
                    and -F(1, 10) < t - r.first <= F(11, 10)
                ]
            )
        yield (cases[i]["stem"], cases[i]["line"]), np.array(x), cl


def masks(a, eps):
    # Encode E, G and O as independently possible values at a fixed alternative.
    no_cue = True
    might_early = False
    can_ready = False
    must_ready = False
    for lag, after in a:
        if lag + eps <= 0 or lag - eps > 1:
            continue
        required = lag - eps > 0 and lag + eps <= 1
        no_cue &= not required
        must_ready |= required and after > eps
        can_ready |= after + eps > 0
        might_early |= after <= eps
    return (no_cue, can_ready, might_early and not must_ready)


def adversary(alts, p, ms):
    """Alternative from the synthetic four-corner check: prefer G for the winner."""
    ep = F(ms, 1000)
    sets = [masks(a, ep) for a in alts]
    o, g, e = sets[0]
    win = [1] if g else [i for i, z in enumerate((o, g, e)) if z]
    choices = []
    for include_o in [True, False]:
        ee = math.fsum(w for w, (_, _, a) in zip(p[1:], sets[1:]) if a)
        out = math.fsum(
            w
            for w, (a, b, c) in zip(p[1:], sets[1:])
            if a and not c and (include_o or not b)
        )
        for selected in win:
            u = ee + float(p[0]) * (selected == 2)
            b = out + float(p[0]) * (selected == 0)
            choices.append(
                (int(selected == 2) - (u / (u + b) if u + b else 0))
                - 0.5 * (b - int(selected == 0))
            )
    return min(choices)


def refit(x, first, dates):
    size = np.diff(np.r_[first, len(x)])
    i = np.repeat(np.arange(len(first)), size)
    z = x - x[first[i]]
    result = np.zeros(len(x))
    for name in np.unique(dates):
        train = dates != name

        def f(b):
            t = z @ b
            peak = np.maximum.reduceat(t, first)
            h = np.exp(t - peak[i])
            s = np.bincount(i, weights=h)
            return (
                (np.log(s) + peak)[train].sum() + 0.5 * b @ b,
                z.T @ (h * (train / s)[i]) + b,
            )

        fit = minimize(
            f, np.zeros(x.shape[1]), method="BFGS", jac=True, options={"gtol": 1.0e-7}
        )
        keep = ~train[i]
        t = np.exp(z @ fit.x)
        result[keep] = (t / np.bincount(i, weights=t)[i])[keep]
    return result


def assess(root, loc, name):
    data = np.load(loc / (name + "-private.npz"))
    first = data["first"]
    counts = np.diff(np.r_[first, len(data["x"])])
    d = {}
    fov = json.loads((loc / "frontier.json").read_text())[name]["adjusted"]["third"]
    with (loc / (name + "-events.csv")).open() as f:
        for i, r in enumerate(csv.DictReader(f)):
            d[(r["record"], int(r["origin"]))] = i
    assert len(d) == len(first)
    p = refit(data["x"], first, data["dates"])
    error = float(max(abs(p - data["p"])))
    assert error < 5e-6
    seen = set()
    ecount = ccount = 0
    cap = expected = 0.0
    widths = [0, 20, 21] if name == "S19A" else [0, 53, 54]
    margins = {w: 0.0 for w in widths}
    for origin, x, times in before(root) if name == "S19A" else later(root):
        i = d[origin]
        k = first[i]
        n = counts[i]
        assert len(x) == n
        seen.add(i)
        pred = p[k : k + n]
        cells = np.array(
            [
                max([1 + int(age > 0) for lag, age in seq if 0 < lag <= 1] + [0])
                for seq in times
            ]
        )
        # Cross-check as multisets even if two equivalent readers order ties differently.
        a = np.column_stack([x, cells])
        b = np.column_stack([data["x"][k : k + n], data["z"][k : k + n]])
        assert np.allclose(a[0], b[0], atol=1e-7, rtol=0)
        if not np.allclose(a, b, atol=1e-7, rtol=0):

            def sort(M):
                return sorted(tuple(row) for row in np.round(M, 6))

            assert sort(a) == sort(b), (name, origin)
            # restore the independently reconstructed fitting probabilities to this order
            order = {tuple(np.round(row, 6)): w for row, w in zip(b, pred)}
            pred = np.array([order[tuple(np.round(row, 6))] for row in a])
        ccount += int(cells[0] > 0)
        ecount += int(cells[0] == 1)
        e = pred[cells == 1].sum()
        o = pred[cells == 0].sum()
        cap += e / (e + o) if e + o else 0.0
        expected += pred[cells > 0].sum()
        for w in widths:
            margins[w] += adversary(times, pred, w)
    assert len(seen) == len(first) and ccount == fov["joins"] and ecount == fov["early"]
    assert abs(cap - fov["cap_E"]) < 1.0e-5 and abs(expected - fov["expected"]) < 1.0e-5
    assert margins[widths[1]] > 0 > margins[widths[2]]
    return dict(
        events=len(first),
        positions=len(p),
        max_prob_error=error,
        early=ecount,
        cue=ccount,
        expected=float(expected),
        cap=float(cap),
        ratio=float((ecount - cap) / (ccount - expected)),
        margins=margins,
    )


def controls(rows, t, scale):
    """No later portion of any row can enter. Return None if no decision."""
    prior = [r for r in rows if r[0] < t]
    own = [r for r in prior if r[1] == 1]
    if not own or not 1 <= t - own[-1][0] <= 8:
        return None
    a = own[-1]
    vals = [z for z in a[2] if z < t]
    elapsed = float(t - a[0])
    due = False
    if len(own) >= 2:
        d = a[0] - own[-2][0]
        due = scale(3) / 2 <= d <= 8 and abs(a[0] + d - t) <= scale(1) / 2
    out = [
        1.0,
        math.log(elapsed),
        elapsed,
        elapsed**2,
        *[int(elapsed) == k for k in range(2, 8)],
        math.log1p(sum(t - p[0] <= 12 for p in own)),
        sum(t - p[0] <= 3 for p in own),
        math.log1p(len(vals)),
        min(3.0, float(t - vals[-1])),
        int(due),
    ]
    window = [
        r for r in prior if r[1] == 0 and scale(1) / 50 < t - r[0] <= scale(4) / 5
    ]
    ready = any(sum(j < t - scale(1) / 50 for j in rr[2]) >= 3 for rr in window)
    out.extend([int(ready), int(bool(window) and not ready)])
    return out


def generate(rows, lo, hi, kind):
    # Uniform grid of clock times independent of membership in a future exchange.
    q = sorted(rows, key=lambda r: r[0])
    on = [r[0] for r in q]
    b = [r[0] for r in q if r[1] == 1]
    step = kind(1) / 5
    ticks = []
    last = None
    for u in b:
        i = ceil(max(lo, u + 1) * 5)
        j = math.floor(min(hi, u + 8) * 5)
        if last is not None:
            i = max(i, last + 1)
        ticks.extend(range(i, j + 1))
        last = j
    records = []
    for x in ticks:
        t = kind(x) / 5
        # A ten-second gap in own starts is relevant for activity but not
        # the two-click due feature if the second start lies >17 s back.
        pos = bisect_left(on, t - 20)
        z = controls(q[pos : bisect_left(on, t)], t, kind)
        if z is None:
            continue
        cropped = [
            (r[0], r[1], [v for v in r[2] if v < t])
            for r in q[pos : bisect_left(on, t)]
        ]
        if z != controls(cropped, t, kind):
            raise ArithmeticError("Suffix leakage")
        y = any(t <= s < t + step for s in b[bisect_left(b, t) : bisect_left(b, t) + 1])
        records.append((x, z, int(y)))
    return records


def independent_resampling(names, truths, before, after):
    """Check fitted probabilities by counting ordered extensions, without factorial weights."""
    # Keep each clip's log and squared loss difference paired with its tick count.
    brier = (before - truths) ** 2 - (after - truths) ** 2
    log = np.log(
        np.where(truths == 1, after, 1 - after)
        / np.where(truths == 1, before, 1 - before)
    )
    clips = []
    for name in np.unique(names):
        use = names == name
        clips.append((int(use.sum()), math.fsum(brier[use]), math.fsum(log[use])))
    m = len(clips)
    counts = {(0,) * m: 1}
    for _ in range(m):
        extended = {}
        for draw, number in counts.items():
            for i in range(m):
                v = draw[:i] + (draw[i] + 1,) + draw[i + 1 :]
                extended[v] = extended.get(v, 0) + number
        counts = extended
    assert sum(counts.values()) == m**m
    sums = np.array(list(counts)) @ np.asarray(clips)
    weight = np.array(list(counts.values()), dtype=np.int64)
    result = {}
    for j, key in [(1, "brier"), (2, "nats")]:
        gains = sums[:, j] / sums[:, 0]
        order = np.argsort(gains)
        cdf = weight[order].cumsum()
        idx = np.searchsorted(40 * cdf, np.array([1, 39]) * m**m)
        lo, hi = gains[order[idx]]
        result[key] = dict(
            low=float(lo), high=float(hi), nonpositive=int(weight[gains <= 0].sum())
        )
    return result


def check_clock(root, out):
    import soundfile as sf

    raw = np.load(out / "clock-private.npz")
    check = readmod("before-joining/check")
    tags, _, _ = check.rebuild(root)
    wear = bounds(root)
    source = {}
    for tag, rows in sorted(tags.items()):
        if tag in ("sw078c", "sw091a", "sw133a"):
            continue
        data = []
        for r in rows:
            clicks = [r.t]
            for dt in r.gaps:
                if dt <= 0:
                    break
                clicks.append(clicks[-1] + dt)
            data.append((r.t, 1 if r.b else 0 if r.a else None, clicks))
        for k, v, y in generate(data, *wear[tag], D):
            source[tag, k] = (v, y)
    _, book = maybook(root)
    test = {}
    clips = 0
    for name, item in book.items():
        if not item["role"] or name in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        entries = [(r.first, r.focal, r.times) for r in item["rows"] if r.times]
        meta = sf.info(str(root / "S04" / (name + ".flac")))
        clips += 1
        for k, v, y in generate(
            entries, 3, F(meta.frames, meta.samplerate) - F(1, 5), F
        ):
            test[name, k] = (v, y)
    for val, kname, tname, mat, truth in [
        (source, "prior_tags", "prior_ticks", "train", "y"),
        (test, "record", "ticks", "test", "ym"),
    ]:
        keys = list(zip(raw[kname], raw[tname]))
        assert set(keys) == set(val) and len(keys) == len(val)
        assert np.array_equal(raw[truth], [val[k][1] for k in keys])
        assert np.allclose(raw[mat], [val[k][0] for k in keys], rtol=0, atol=1e-12)

    # Build both matrices again from this reader's features, preserving row order.
    def matrix(data, names, ticks):
        state = [data[k] for k in zip(raw[names], raw[ticks])]
        return np.asarray([v for v, _ in state]), np.asarray([y for _, y in state])

    X, Y = matrix(source, "prior_tags", "prior_ticks")
    Z, ym = matrix(test, "record", "ticks")
    latent = {}
    for model in ["may_before", "may_after"]:
        end = -1 if model == "may_before" else None
        x = X[:, :end]

        def loss(b):
            h = x @ b
            return (
                np.sum(np.logaddexp(0, h) - Y * h) + 0.5 * b[1:] @ b[1:],
                x.T @ (expit(h) - Y) + np.r_[0.0, b[1:]],
            )

        opt = minimize(
            loss, np.zeros(x.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-7}
        )
        latent[model] = expit(Z[:, :end] @ opt.x)
    err = max(np.max(abs(v - expit(raw[k]))) for k, v in latent.items())
    assert err < 1e-5
    gain = (latent["may_before"] - ym) ** 2 - (latent["may_after"] - ym) ** 2
    per = {d: float(gain[raw["dates"] == d].mean()) for d in np.unique(raw["dates"])}
    assert per["2018-05-20"] > 0 > per["2018-05-23"]
    boot = {}
    for day in per:
        ix = raw["dates"] == day
        boot[day] = independent_resampling(
            raw["record"][ix], ym[ix], latent["may_before"][ix], latent["may_after"][ix]
        )
    return dict(
        older=len(source),
        may=len(test),
        clips=clips,
        checked_cuts=len(source) + len(test),
        brier=per,
        bootstrap=boot,
        error=float(err),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    v = parser.parse_args()
    obj = {n: assess(v.root, v.out, n) for n in ("S19A", "S04")}
    obj["grid"] = check_clock(v.root, v.out)
    print(obj)
    (v.out / "independent.json").write_text(
        json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
