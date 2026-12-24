"""T-2482. A gap without a climb versus a climb without a gap."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import file_digest, sha256
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from next_click import EXACT, SKIP
from pace_transfer import SHA, S, shared
from repeated_buzz import load

M = 60 * S
LABELS = HERE / "behaviour-labels"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
DOM = {
    "sw14_119": "ab",
    "sw15_061": "bc",
    "sw15_078": "abc",
    "sw15_090": "ab",
    "sw15_091": "ab",
}
NOR = {
    "sw19_241": {"a": -66, "b": -1},
    "sw17_182": {"a": -2445, "b": -1141},
    "sw17_186": {"a": -7021, "b": -1921},
    "sw19_255": {"b": -1, "c": -46},
    "sw19_259": {"a": -1, "b": -1},
}
DAYS = list(DOM) + list(NOR)
GROUP = [0, 1, 2, 3, 3, 4, 5, 6, 7, 8]


@dataclass
class Track:
    t: np.ndarray
    z: np.ndarray
    marks: np.ndarray

    def __post_init__(self):
        assert np.all(np.diff(self.t) == M)
        below = self.z >= 100
        i = np.arange(len(below))
        self.age = i - np.maximum.accumulate(np.where(below, -1, i)) - 1
        self.bout = np.cumsum(self.age == 0)

    def counts(self, i, shift=0):
        return np.diff(
            self.marks.searchsorted(self.t[i] - shift - np.array([60, 30, 0]) * S)
        )

    def features(self, i):
        z = self.z
        return [
            z[i] / 200,
            (z[i - 1] - z[i]) / 30,
            (z[i - 2] - z[i]) / 60,
            (z[i - 5] - z[i]) / 150,
            self.age[i] / 30,
        ]

    def outcome(self, i):
        future = self.z[i + 1 : i + 11]
        if len(future) == 10 and np.isfinite(future).all():
            return int(future.min() < 100)
        return None


def dominica(folder):
    wear = LABELS / "deployments.csv"
    assert sha256(wear.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == WEAR
    pins = {
        f: h
        for h, f in map(str.split, (LABELS / "inputs.sha256").read_text().splitlines())
    }
    with wear.open(encoding="utf8") as f:
        limits = {
            r["tag"]: (int(r["on_whale_s"]) + 30, int(r["off_whale_s"]) - 30)
            for r in csv.DictReader(f)
        }
    for day, letters in DOM.items():
        for letter in letters:
            k = day + letter
            path = folder / (k + "prh10.mat")
            with path.open("rb") as f:
                assert file_digest(f, "sha256").hexdigest() == pins[path.name]
            d = loadmat(path, squeeze_me=True, variable_names=["fs", "p"])
            assert d["fs"] == 10
            on, stop = limits[k]
            april = k == "sw15_091a"
            last = (stop + 30) * 100 + 1123 * april
            sec = np.arange(0, last // 100 + 1, 60, dtype=np.int64)
            native = sec * 100 - 1123 * (april & (sec > 6432))
            ix = (native + 9) // 10
            good = (ix - 5 >= 10 * on) & (native <= 100 * stop) & (ix <= len(d["p"]))
            if april:
                good &= sec != 6480
            if k == "sw15_078c":
                good &= sec < SKIP
            z = np.full(len(sec), np.nan)
            x = d["p"][ix[good, None] + np.arange(-5, 0)]
            z[good] = np.where(np.isfinite(x).all(1), np.median(x, axis=1), np.nan)
            origin = (
                0 if letter == letters[0] else round(EXACT[day + letters[0], k] * S)
            )
            yield k, sec * S + origin, z, origin


def inputs(table, folder):
    records = {k: (t, z, o) for k, t, z, o in dominica(folder / "S06")}
    norway = load(folder, False) | load(folder, True)
    for day, group in NOR.items():
        for letter, c in group.items():
            k = day + letter
            v = norway[k[5:]]
            t = np.rint(v.time * 10).astype(np.int64) * (S // 10)
            records[k] = t, np.where(v.use, v.depth, np.nan), t[0] + c * S
    names = {f'"{k}"'.encode(): k for k in records}
    marks = defaultdict(set)
    with table.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("wrong S429C release")
    with table.open("rb") as f:
        next(f)
        for line in f:
            _, s, key, _ = line.split()
            if key in names:
                marks[names[key]].add(round(Decimal(s.decode()) * S))
    assert marks.keys() == records.keys()
    return {
        k: Track(t, z, np.array(sorted(marks[k])) + o)
        for k, (t, z, o) in records.items()
    }


@dataclass
class Row:
    day: int
    b: str
    a: str
    time: int
    bout: int
    kind: str
    band: bool
    x: list
    y: int | None = None


def opportunities(tracks, shift, strict):
    bank = []
    selected = []
    for d, day in enumerate(DAYS):
        rows = []
        loss = Counter()
        gap_audit = set()
        for a, b in permutations(sorted(k for k in tracks if k.startswith(day)), 2):
            A, B = tracks[a], tracks[b]
            X, Y = A.marks + shift * S, B.marks
            for i in np.flatnonzero(np.isfinite(B.z)):
                t = B.t[i]
                j = A.t.searchsorted(t - 10 * S, side="right") - 1
                if j < 0 or t - A.t[j] >= 70 * S or not np.isfinite(A.z[j]):
                    loss["uncovered"] += 1
                    continue
                u = A.t[j]
                a1, a2 = A.counts(j, shift * S)
                rise = A.z[j - 1] - A.z[j] if j else np.nan
                gap = a1 >= 10 and a2 == 0 and rise <= 5
                # Post-score audit. Trace gaps on A before B's eligibility filters.
                trace = gap and A.age[j] >= 5 and A.z[j] >= 150
                if trace:
                    gap_audit.add((a, j))
                if (
                    min(B.age[i], A.age[j]) < 5
                    or min(A.z[j], B.z[i]) < 150
                    or max(B.z[i - 1], B.z[i - 2]) - B.z[i] > 5
                ):
                    loss["state"] += 1
                    if trace:
                        print("excluded gap", a, b, "B state")
                    continue
                b1, b2 = B.counts(i)
                if min(a1, b1) < 10 or b2 < 5:
                    loss["counts"] += 1
                    if trace:
                        print("excluded gap", a, b, "B counts")
                    continue
                peak, n = shared(
                    X[X.searchsorted(u - M) : X.searchsorted(u)],
                    Y[Y.searchsorted(u - M) : Y.searchsorted(u)],
                )
                if (peak >= 4 and 5 * peak >= n) or (
                    strict and peak >= 3 and 10 * peak >= n
                ):
                    loss["copies"] += 1
                    if trace:
                        print("excluded gap", a, b, "copies")
                    continue
                if gap:
                    kind = "gap"
                elif rise >= 30 and a2 >= 5:
                    kind = "climb"
                elif rise >= 30 and a2 == 0:
                    kind = "both"
                elif rise <= 5 and a2 >= 5:
                    kind = "neither"
                else:
                    kind = "middle"
                loss[kind] += 1
                x = [
                    *B.features(i),
                    b1 / 50,
                    b2 / 50,
                    *A.features(j),
                    a1 / 50,
                    (t - u) / M,
                ]
                lag = t - B.age[i] * M - (u - A.age[j] * M)
                rows.append(
                    (Row(d, b, a, t, B.bout[i], kind, 3 * M <= lag <= 15 * M, x), B, i)
                )
        # Choose on histories alone. A tied donor or missing outcome cannot earn a second try.
        seen = set()
        for r, B, i in sorted(
            rows, key=lambda item: (item[0].time, item[0].b, item[0].a)
        ):
            key = r.b, r.bout
            if r.kind in ("gap", "climb") and key not in seen:
                selected.append(r)
                seen.add(key)
        for r, B, i in rows:
            r.y = B.outcome(i)
            if r.y is None:
                loss["missing"] += 1
            elif GROUP[d] < 5:
                bank.append(r)
        print(day, dict(loss), "first", len(seen))
        print("distinct A gaps", day, len(gap_audit))
    return sorted(bank, key=lambda r: (r.day, r.b, r.time, r.a)), selected


def nearest(reference, rows):
    x = np.array([r.x for r in reference])
    y = np.array([r.y for r in reference])
    assert len(y) > 0 and x.shape[1] == 14 and np.isfinite(x).all()
    for r in rows:
        d = np.cumsum((x - r.x) ** 2, axis=1)
        yield [y[np.argsort(d[:, k], kind="stable")[:40]].mean() for k in [6, -1]]


def fmt(v):
    return " ".join(f"{x:.6f}" for x in v)


def score(label, tracks, shift, strict):
    print(label, "B context gap climb rotate")
    bank, selected = opportunities(tracks, shift, strict)
    dates = {}
    kinds = Counter()
    coverage = Counter()
    outcomes = set()
    for d, day in enumerate(DAYS):
        first = [r for r in selected if r.day == d]
        rows = [r for r in first if r.y is not None]
        train = [r for r in bank if GROUP[r.day] != GROUP[d]]
        print(
            day,
            "ref",
            sum(r.day == d for r in bank),
            "train",
            len(train),
            "first",
            len(first),
            "missing",
            len(first) - len(rows),
            "band",
            sum(r.band for r in first),
            sum(r.band for r in rows),
        )
        if not rows:
            continue
        assert len({(r.b, r.bout) for r in first}) == len(first)
        loss = []
        for i, (r, (own, p)) in enumerate(zip(rows, nearest(train, rows), strict=True)):
            gap = r.kind == "gap"
            prev = rows[i - 1].kind == "gap"
            pred = np.minimum(
                1, [own, p, p + 0.1 * gap, p + 0.1 * (not gap), p + 0.1 * prev]
            )
            loss.append((r.y - pred) ** 2)
            print(
                "case",
                day,
                r.b[-1],
                r.bout,
                r.a[-1],
                r.kind,
                int(r.band),
                r.y,
                fmt(pred),
            )
        counts = Counter(r.kind for r in rows)
        hits = Counter(r.kind for r in rows if r.y)
        value = np.mean(loss, axis=0)
        print(
            label,
            day,
            *(f"{k} {hits[k]}/{counts[k]}" for k in ["gap", "climb"]),
            fmt(value),
        )
        if d < 6:
            dates[d] = value
            kinds.update(counts)
            coverage.update(counts.keys())
            outcomes.update(r.y for r in rows)
    if not dates:
        print(label, "no primary cases")
        return False
    v = np.mean(list(dates.values()), axis=0)
    print(label, "loss", fmt(v), "bouts", dict(kinds), "dates", dict(coverage))
    support = (
        all(
            kinds[k] >= 10
            and coverage[k] >= 3
            and any(r.day == 5 and r.kind == k and r.y is not None for r in selected)
            for k in ["gap", "climb"]
        )
        and len(outcomes) == 2
    )
    gains = []
    for g in sorted({GROUP[d] for d in dates}):
        kept = [lss for d, lss in dates.items() if GROUP[d] != g]
        if kept:
            w = np.mean(kept, axis=0)
            gains.append(w[1] - w[2])
            print("without", g, fmt(w))
    print(label, "support", support, "gain", round(v[1] - v[2], 6))
    if label == "main":
        return (
            support
            and min(v[0], v[1], v[3]) - v[2] >= 0.005
            and v[2] < v[4]
            and min(gains) > 0
        )
    return support and v[2] < v[1]


if __name__ == "__main__":
    sample = Track(
        np.arange(14) * M,
        np.array([300, 300, np.nan] + [210] * 10 + [99]),
        np.array([0, 30 * S, 60 * S]),
    )
    assert sample.age[:5].tolist() == [0, 1, -1, 0, 1] and sample.counts(
        1
    ).tolist() == [1, 1]
    assert (
        sample.outcome(0) is None
        and sample.outcome(3) == 1
        and sample.outcome(4) is None
    )
    tracks = inputs(Path(sys.argv[1]), Path(sys.argv[2]))
    runs = [
        ("main", 0, False),
        ("early", -2, False),
        ("late", 2, False),
        ("strict", 0, True),
    ]
    checks = [score(name, tracks, offset, tight) for name, offset, tight in runs]
    print("passes all", all(checks))
