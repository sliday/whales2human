"""Rebuild the #1810 and May #737 candidate sets. Units are exact ticks."""

from bisect import bisect_left
import csv
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from importlib.util import spec_from_file_location, module_from_spec
import math
from pathlib import Path

import numpy as np
from scipy.io import loadmat

P = Path(__file__).resolve().parents[1]
U = (10**22) * 2**65  # exact for the S19A decimals and S04 binary timestamps


def load(name):
    sp = spec_from_file_location("reader", P / (name + ".py"))
    f = module_from_spec(sp)
    sp.loader.exec_module(f)
    return f


def checked(path, h):
    if hashlib.sha256(path.read_bytes()).hexdigest() != h:
        raise ValueError(path.name)
    return path


def manifest(file):
    return {
        f: h
        for h, f in (
            line.split()
            for line in (P / file).read_text().splitlines()
            if line.strip() and not line.startswith("#")
        )
    }


def tick(s):
    q = Fraction(s) * U
    if q.denominator != 1:
        raise ValueError(str(s))
    return q.numerator


def prefix(clicks):
    if not clicks:
        return ()
    out = [tick(clicks[0])]
    for t in clicks[1:]:
        v = tick(t)
        if v <= out[-1]:
            break
        out.append(v)
    return tuple(out)


@dataclass
class Cases:
    dates: np.ndarray
    tags: np.ndarray
    target: np.ndarray
    first: np.ndarray
    idx: list
    origin: list
    times: list
    other: dict
    x: np.ndarray
    stats: dict
    fault: np.ndarray

    @property
    def lens(self):
        return np.diff(np.r_[self.first, len(self.x)])

    def select(self, keep):
        mask = np.repeat(keep, self.lens)

        def pick(v):
            return [v[i] for i in np.flatnonzero(mask)]

        return Cases(
            self.dates[keep],
            self.tags[keep],
            self.target[keep],
            np.cumsum(mask)[self.first[keep]] - 1,
            pick(self.idx),
            pick(self.origin),
            pick(self.times),
            self.other,
            self.x[mask],
            self.stats,
            self.fault[keep],
        )


def s19a(root):
    a, b = load("before-joining/score"), load("click-edge/score")
    x, first, dates, targets, orig, _, ok, _, _ = a.build(root)
    (z, g, other, tags, ds, valid, _, _), context = b.build(root)
    assert (
        np.array_equal(first, g)
        and np.array_equal(ds, dates)
        and np.array_equal(valid, ok)
    )
    assert np.array_equal(targets[ok[first]], other[ok[first]])
    assert np.array_equal(x[ok][:, a.OWN + [a.C]], z[ok, :9])
    sizes = np.diff(np.r_[first, len(x)])
    active = ok[first] & (np.add.reduceat(ok.astype(int), first) > 1)
    mask = ok & np.repeat(active, sizes)
    first = np.cumsum(mask)[first[active]] - 1
    dates, targets, orig, tags = (
        dates[active],
        targets[active],
        orig[mask],
        tags[active],
    )
    hist = x[mask][:, a.OWN]
    state = x[mask, 10:19]
    j = 9 + 9 * b.LAGS.index(30)
    accel = z[mask, j + 7 : j + 9]
    raw = x[mask, a.C]
    del z, x
    allrows = context[0]
    lookup = {r["line"]: r for c in allrows.values() for r in c["group"]}
    T = a.U
    span = [lookup[n]["start"] - lookup[o]["end"] for n, o in zip(targets, orig[first])]
    lens = np.diff(np.r_[first, len(hist)])
    assert (len(first), len(hist)) == (860, 98058)
    dt = [
        lookup[o]["end"] + t
        for o, t in zip(orig, np.repeat(np.array(span, dtype=object), lens))
    ]
    times = [int(v) * (U // T) for v in dt]
    idx = [lookup[o]["tag"] for o in orig]
    assert all(
        t == lookup[n]["start"] * (U // T)
        for t, n in zip(np.array(times, dtype=object)[first], targets)
    )
    calls = {}
    ph = np.empty((len(hist), 2))
    fault = np.zeros(len(hist), bool)
    sensors = manifest("translator/sensors.sha256")
    h = "0b0c6ab2e719f3957e5e0a24b25b65e72a3348939e396ac2d912b62111963585"
    with checked(root / "faults.csv", h).open() as f:
        bad = list(csv.DictReader(f))
    for tag in sorted(set(tags)):
        part = np.flatnonzero(np.array(idx) == tag)
        calls[tag] = sorted(
            (tuple(v * (U // T) for v in r["clicks"]), r["line"])
            for r in allrows[tag]["group"]
            if r["focal"] == 0
        )
        on = [c[0] for c, _ in calls[tag]]
        assert (
            max(
                abs(
                    math.log1p(
                        bisect_left(on, times[k]) - bisect_left(on, times[k] - U)
                    )
                    - raw[k]
                )
                for k in part
            )
            < 1e-12
        )
        (name,) = [s for s in sensors if tag[2:] + "prh" in s]
        m = loadmat(
            checked(root / "S06" / name, sensors[name]),
            squeeze_me=True,
            variable_names=["fs", "p"],
        )
        fs2 = int(2 * m["fs"])
        assert fs2 in (20, 25)

        def sample(k, offset):
            return (fs2 * (times[k] - offset) - 1) // (2 * U)

        p = m["p"]
        delta = np.array(
            [p[sample(k, 3 * U // 10)] - p[sample(k, 153 * U // 10)] for k in part]
        )
        ph[part] = np.column_stack([delta > 6, delta < -6])
        for row in bad:
            if row["tag"].endswith(tag[2:]):
                lo, hi = tick(row["start_s"]), tick(row["end_s"])
                fault[part] |= np.array(
                    [times[k] >= lo and times[k] - 16 * U <= hi for k in part]
                )
    return Cases(
        dates,
        tags,
        targets,
        first,
        idx,
        orig,
        times,
        calls,
        np.column_stack((hist, state, accel, ph)),
        dict(n=len(first), members=len(hist), hits=int(fault.sum())),
        np.maximum.reduceat(fault, first),
    )


def sheets(root, all30=False):
    reader = load("s04_biff")
    inventory = manifest("inputs.sha256")
    if all30:
        inventory.update(manifest("join-opening-match.sha256"))
    result = []
    for name, h in inventory.items():
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = checked(root / name, h)
        entries = reader.read_first_sheet(path)
        rows = []
        for j in range(1, 1 + max(r for r, _ in entries)):
            marks = [
                Fraction(v)
                for (r, c), v in sorted(entries.items())
                if r == j and c >= 4 and v is not None and v != ""
            ]
            rows.append(
                dict(
                    line=j + 1,
                    size=entries.get((j, 0), ""),
                    focal=entries.get((j, 1), ""),
                    times=marks,
                )
            )
        tag = path.stem.split("_")[0]
        result.append(
            dict(
                stem=path.stem,
                tag=tag,
                date="2018-05-" + ("20" if tag[2:5] == "140" else "23"),
                rows=rows,
            )
        )
    assert len(result) == (30 if all30 else 27)
    return result


def may(root, mode="primary"):
    src = load("may_wearer_join")
    src.check_date_convention(root)
    regular = {Path(n).stem for n in manifest("inputs.sha256") if n.startswith("S04/")}
    prep, flags = src.prepare(sheets(root, mode == "extra"))
    prep = [s for s in prep if s["stem"] in regular]
    if mode == "without_two":
        prep = [s for s in prep if s["stem"] not in ("sw140b_Coda_27", "sw143a_Coda_8")]
    waits, why, ctx = src.build(prep)
    sets = src.risk_sets(waits)
    if mode == "primary":
        assert (len(waits), len(sets)) == (258, 248), (len(waits), len(sets), why)
    calls = {
        s["stem"]: sorted((prefix(r["times"]), r["line"]) for r in src.other_rows(s))
        for s in prep
        if s["roles"]
    }
    streams = {s: src.lists_for(c) for s, c in ctx.items()}
    dates, tags, targets, first, keys, orig, times, x = [], [], [], [], [], [], [], []
    for k, J, e in sets:
        y = waits[k]
        first.append(len(x))
        dates.append(y["date"])
        tags.append(y["tag"])
        targets.append(y["target"])
        for j in [k] + [j for j in J if j != k]:
            w = waits[j]
            t = w["E"] + e
            keys.append(w["stem"])
            orig.append(w["line"])
            times.append(tick(t))
            x.append(src.covariates(t, *streams[w["stem"]])[1:])
    stats = dict(
        intervals=len(waits),
        n=len(sets),
        members=len(x),
        flags=flags["flagged_rows"],
        no_roles=flags["sheets_no_roles"],
    )
    return Cases(
        np.array(dates),
        np.array(tags),
        np.array(targets),
        np.array(first),
        keys,
        orig,
        times,
        calls,
        np.array(x, dtype=float),
        stats,
        np.zeros(len(sets), bool),
    )


def probabilities(cases, uniform=False):
    if uniform:
        return np.repeat(1 / cases.lens, cases.lens)
    cox = load("off-beat/score").Cox(cases.x, cases.first, cases.dates)
    out = np.zeros(len(cases.x))
    cols = list(range(cases.x.shape[1]))
    for d in sorted(set(cases.dates)):
        train = cases.dates != d
        assert train.any()
        b = cox.fit(cols, train)
        _, w, _, g, _ = cox.terms(cols, b)
        assert np.max(abs(g[train].sum(0) - b)) < 1e-6
        m = np.repeat(~train, cases.lens)
        out[m] = w[m]
    assert out.min() > 0 and np.max(abs(np.add.reduceat(out, cases.first) - 1)) < 1e-11
    return out
