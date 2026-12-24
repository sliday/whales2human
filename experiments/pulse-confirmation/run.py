"""Audit second-pulse availability on the fixed clock in #864. See plan.md."""

import sys
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.special import expit

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "audible-start"))
from audio import db, detector, features, logistic
from replay import Call
from run import clocks

FILES = {
    "140a": [2, 3, 15, 16],
    "140b": [11, 12, 13, 14, 25],
    "143a": [1, 2, 3, 4, 5, 6, 7, 9],
}
CUT = 0.01


def inputs(root):
    hashes = {}
    for manifest in ("inputs", "may-audio"):
        for line in (EXP / (manifest + ".sha256")).read_text().splitlines():
            if "S04/" in line:
                digest, name = line.split()
                hashes[Path(name).name] = digest
    names = sorted(f"sw{tag}_Coda_{i}" for tag, ids in FILES.items() for i in ids)
    for name in names:
        for ext in (".xls", ".flac"):
            path = root / (name + ext)
            if sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
                raise ValueError(path)
    data, sheets = {}, {}
    for name in names:
        table = xlrd.open_workbook(str(root / (name + ".xls"))).sheet_by_index(0)
        rows = []
        for i in range(1, table.nrows):
            r = table.row_values(i)
            times = tuple(sorted(Fraction(v) for v in r[4:] if v != ""))
            assert len(times) == r[0] and r[1] in (0, 1)
            rows.append(Call(name, i + 1, int(r[1]), times))
        sheets[name] = rows
        a, rate = sf.read(root / (name + ".flac"))
        assert a.ndim == 1 and rate == 60000
        x, levels = features(a)
        y = np.zeros(len(x))
        for r in rows:
            if not r.role:
                y[int(100 * r.a)] = 1
        data[name] = x, levels, y
        print(
            name,
            "samples, A, B, clicks",
            len(a),
            int(sum(y)),
            sum(r.role for r in rows),
            sum(len(r.clicks) for r in rows),
        )
    return data, sheets


def confirmations(levels):
    """First qualifying frame end in ticks. Infinity means none observed."""
    p, noise = levels[:, :2].T
    ends = np.full(len(p), np.inf)
    for gap in range(6, 46):
        pair = (p[gap:] > noise[gap:] + 12) & (abs(p[gap:] - p[:-gap]) <= 12)
        j = np.flatnonzero(pair & np.isinf(ends[:-gap]))
        ends[j] = j + gap + 1
    return ends


def available(score, ends, t, shift=0, delay=0):
    band = slice(t - 80 - shift, t - 20 - shift)
    return np.max(score[band], where=ends[band] + delay <= t, initial=0.0)


def mixture(samples, levels, j, at, donor):
    """Change one frame and update the subsequent running medians."""
    a = samples[600 * at : 600 * (at + 1)] + samples[600 * donor : 600 * (donor + 1)]
    peak = levels[j - 100 : j + 46, 0].copy()
    peak[100 + at - j] = db((np.diff(a.clip(-1, 1)) ** 2).max())
    for k in range(106, 146):
        if abs(peak[k] - peak[100]) <= 12 and peak[k] > 12 + np.median(
            peak[k - 100 : k]
        ):
            return True, bool((abs(a) > 1).any())
    return False, bool((abs(a) > 1).any())


def prefix_check(samples, rows, score, records, design):
    """Truncate a test file at its middle decision. Keep horizon length only."""
    t, base, raw, confirmed, delayed, older, *_ = records[len(records) // 2]
    x, levels = features(samples[: 600 * t])
    np.testing.assert_allclose(x, design[:t], rtol=0, atol=1e-10)
    past = [
        replace(r, clicks=tuple(c for c in r.clicks if 100 * c < t))
        for r in rows
        if r.role and 100 * r.a < t
    ]
    bounded = score[:t]
    tick, history, cue, *_ = list(
        clocks(past, np.pad(levels, ((0, 20), (0, 0))), bounded)
    )[-1]
    assert tick == t and history == base and cue == raw
    ends = confirmations(levels)
    assert available(bounded, ends, t) == confirmed
    assert available(bounded, ends, t, delay=10) == delayed
    assert available(bounded, ends, t, shift=100) == older


def diagnose(path, rows, levels, score, ends, records, counts, details, design):
    b = [v * 100 for r in rows if r.role for v in r.clicks]
    donors = sorted(int(r.a * 100) for r in rows if r.role)
    frames = {int(r.a * 100): r for r in rows if not r.role}
    seen = set()
    for t, _, raw, confirmed, _, _, marked, y, _ in records:
        band = range(t - 80, t - 20)
        alarms = [j for j in band if score[j] >= CUT]
        first = min((ends[j] for j in alarms), default=np.inf)
        state = (
            "ready"
            if first <= t
            else "late"
            if first < np.inf
            else "failed"
            if alarms
            else "none"
        )
        counts[state, marked, y] += 1
        counts["partial"] += int(any(j + 45 >= len(score) for j in alarms))
        if details:
            print("clock", path.stem, t, marked, y, state, first, raw, confirmed)
        if not marked:
            continue
        targets = [j for j in band if j in frames]
        seen.update(targets)
        for radius in (0, 1):
            js = [
                j
                for j in band
                if any(abs(j - k) <= radius for k in targets) and score[j] >= CUT
            ]
            when = min((ends[j] for j in js), default=np.inf)
            counts[
                "match",
                radius,
                "ready"
                if when <= t
                else "late"
                if when < np.inf
                else "failed"
                if js
                else "none",
            ] += 1
    samples, _ = sf.read(path)
    prefix_check(samples, rows, score, records, design)
    for j in sorted(seen):
        row = frames[j]
        second = int(row.clicks[1] * 100)
        conflict = any(abs(100 * v - w) <= 1 for v in row.clicks[:2] for w in b)
        counts["A openings", conflict] += 1
        if score[j] >= CUT:
            counts["raw", conflict] += 1
            if ends[j] < np.inf:
                counts["confirmed", conflict] += 1
                counts["latency ms"].append(10 * (ends[j] - float(100 * row.a)))
                counts["near second"] += int(abs(ends[j] - 1 - second) <= 1)
        donor = next((k for k in donors if abs(k - j) >= 200 and k < len(score)), None)
        if j + 45 >= len(score) or not j + 6 <= second <= j + 40 or donor is None:
            counts["skipped"] += 1
            continue
        original = score[j] >= CUT and ends[j] < np.inf
        for offset in (0, 5):
            pair, clipped = mixture(samples, levels, j, second + offset, donor)
            counts["mix", offset, int(original), int(pair and score[j] >= CUT)] += 1
            counts["clip", offset] += int(clipped)


def evaluate(root, data, sheets, full, details):
    for date in ("140", "143"):
        test = [f for f in data if f[2:5] == date]
        train = [f for f in data if f not in test]
        scores = detector(data, train, test)
        groups = {}
        counts = Counter()
        counts["latency ms"] = []
        for f, score in scores.items():
            levels = data[f][1]
            ends = confirmations(levels)
            records = []
            for t, base, raw, _, marked, _, y, recent, _ in clocks(
                sheets[f], levels, score
            ):
                ready = available(score, ends, t)
                records.append(
                    (
                        t,
                        base,
                        raw,
                        ready,
                        available(score, ends, t, delay=10),
                        available(score, ends, t, shift=100),
                        marked,
                        y,
                        recent,
                    )
                )
            groups[f] = records
            if full and f in test:
                if details:
                    for j in np.flatnonzero(score >= CUT):
                        print("frame", f, j, score[j])
                diagnose(
                    root / (f + ".flac"),
                    sheets[f],
                    levels,
                    score,
                    ends,
                    records,
                    counts,
                    details,
                    data[f][0],
                )

        def arrays(names, groups):
            rows = [r for f in names for r in groups[f]]
            return np.array([r[1] for r in rows]), np.array([r[2:] for r in rows]).T

        x, train_rows = arrays(train, groups)
        u, test_rows = arrays(test, groups)
        y, v = train_rows[5], test_rows[5]
        logits = [logistic(x, y, 10)(u)]
        for a, b in zip(train_rows[:5], test_rows[:5]):
            logits.append(
                logistic(np.column_stack([x, a]), y, 10)(np.column_stack([u, b]))
            )
        z = np.column_stack(logits)
        loss = np.logaddexp(0, z) - v[:, None] * z
        gain = 1000 * (loss[:, 0, None] - loss[:, 1:])
        print(
            date,
            "clocks, starts, baseline loss, gains raw/confirmed/delay/older/marked",
            len(v),
            int(sum(v)),
            round(1000 * loss[:, 0].mean(), 5),
            gain.mean(0).round(5),
        )
        if not full:
            continue
        print(
            "latency ms min/median/max",
            np.percentile(counts.pop("latency ms"), [0, 50, 100]),
        )
        for key, value in counts.items():
            print(key, value)
        ids = np.array([f for f in test for _ in groups[f]])
        ts = np.array([r[0] for f in test for r in groups[f]])
        for f in test:
            keep = ids != f
            print("drop", f, len(v[~keep]), int(sum(v[~keep])), gain[keep, 1].mean())
        for label, mask in [
            ("positive", v == 1),
            ("negative", v == 0),
            ("no recent", test_rows[6] == 0),
        ]:
            print(label, sum(mask), int(sum(v[mask])), gain[mask, :2].mean(0))
        for name, p in zip(
            ("base", "raw", "confirmed", "delay", "older", "marked"), expit(z).T
        ):
            alarm = p >= 0.10
            print(
                name,
                "hits extra misses",
                int(sum(v[alarm])),
                int(sum(1 - v[alarm])),
                int(sum(v[~alarm])),
            )
        for i in (gain[:, 1].argmin(), gain[:, 1].argmax()):
            print("example", ids[i], ts[i], v[i], expit(z[i, :3]))
        if details:
            for f, t, target, logits_i in zip(ids, ts, v, z):
                print("forecast", f, t, int(target), *logits_i[:3])


if __name__ == "__main__":
    root = Path(sys.argv[1]) / "S04"
    data, sheets = inputs(root)
    for drop in ((), ("sw140a_Coda_15", "sw140a_Coda_16"), ("sw140b",)):
        print("excluding", drop)
        evaluate(
            root,
            {k: v for k, v in data.items() if not k.startswith(drop)},
            sheets,
            not drop,
            "--details" in sys.argv,
        )
