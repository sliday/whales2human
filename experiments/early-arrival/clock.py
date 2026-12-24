"""Fixed grid cross-date predictions. E and G are assumption-dependent labels."""

import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, manifest, load, checked, sheets, prefix
from acoustics import decode

STEP = U // 5
CONDITIONS = ["0", "20", "100", "300", "shift"]


# Last index j admitting the entire [j/5,(j+1)/5) target. This lets the
# label-only replay omit audio. The full replay checks every index on the FLAC.
LAST_TICK = {
    "sw140a_Coda_15": 844,
    "sw140a_Coda_16": 711,
    "sw140a_Coda_2": 689,
    "sw140a_Coda_3": 277,
    "sw140b_Coda_11": 639,
    "sw140b_Coda_12": 588,
    "sw140b_Coda_13": 341,
    "sw140b_Coda_14": 329,
    "sw140b_Coda_25": 800,
    "sw143a_Coda_1": 148,
    "sw143a_Coda_2": 1004,
    "sw143a_Coda_3": 605,
    "sw143a_Coda_4": 219,
    "sw143a_Coda_5": 352,
    "sw143a_Coda_6": 552,
    "sw143a_Coda_7": 1048,
    "sw143a_Coda_9": 811,
}


def due_flag(previous, latest, t, forward=False):
    period = latest - previous
    delta = latest + period - t
    inside = 0 <= delta < U // 2 if forward else abs(delta) <= U // 2
    return 3 * U // 2 <= period <= 8 * U and inside


def histories(b, t, forward=False):
    on, rows = b
    end = bisect_left(on, t)
    if not end or not U <= t - on[end - 1] <= 8 * U:
        return None
    age = (t - on[end - 1]) / U
    ts = rows[end - 1]
    k = bisect_left(ts, t)
    due = end >= 2 and due_flag(on[end - 2], on[end - 1], t, forward)
    return [
        1.0,
        math.log(age),
        age,
        age * age,
        *[int(age) == i for i in range(2, 8)],
        math.log1p(end - bisect_left(on, t - 12 * U)),
        end - bisect_left(on, t - 3 * U),
        math.log1p(k),
        min(3.0, (t - ts[k - 1]) / U),
        float(due),
    ]


def marks(a, t, d):
    on, rows = a
    latest = t - d * U // 1000
    active = rows[bisect_left(on, t - 4 * STEP) : bisect_left(on, latest)]
    full = any(len(r) >= 3 and r[2] < latest for r in active)
    return [float(full), float(bool(active) and not full)]


def stream(x, fs):
    # One forward pass. Frame maxima use no audio beyond the end of that frame.
    s = sosfilt(butter(4, [2000, 20000], fs=fs, btype="bandpass", output="sos"), x)
    m = fs // 1000
    assert fs == 1000 * m
    return abs(s[: len(s) // m * m]).reshape(-1, m).max(1)


def raw_cue(raw, bt, t):
    k = t // (U // 1000)
    cutoff = max(1e-12, 12 * np.median(raw[k - 3000 : k - 1000]))
    active = np.flatnonzero(raw[k - 1600 : k] > cutoff) - 1600
    old = int((active < -800).sum())
    candidates = active[
        (active >= -800) & (active < -20) & (np.diff(np.r_[-2000, active]) > 250)
    ]
    alarm = 0
    for f in candidates:
        v = t + (int(f) * U // 1000)
        if bisect_left(bt, v - 4 * U // 1000) == bisect_right(bt, v + 4 * U // 1000):
            alarm = 1
    return [math.log1p(len(active) - old), math.log1p(old), math.log(cutoff), alarm]


def one_record(b, a, lo, hi, date, name, raw=None, *, forward=False):
    b = sorted(b, key=lambda x: x[0])
    a = sorted(a, key=lambda x: x[0])
    bon = [r[0] for r in b]
    aon = [r[0] for r in a]
    bt = sorted(c for r in b for c in r)
    times = set()
    for u in bon:
        times.update(
            range((max(u + U, lo) + STEP - 1) // STEP, min(u + 8 * U, hi) // STEP + 1)
        )
    out = []
    for idx in sorted(times):
        t = idx * STEP
        h = histories((bon, b), t, forward)
        if h is None:
            continue
        cues = [marks((aon, a), t, d) for d in [0, 20, 100, 300]]
        cues.append(marks((aon, a), t - 8 * U, 20))
        outcome = int(bisect_left(bon, t + STEP) > bisect_left(bon, t))
        audio = raw_cue(raw, bt, t) if raw is not None else []
        out.append((idx, date, name, h, cues, outcome, audio))
    return out


def tag_state(root, tag, times):
    p = load("before-joining/score")
    edge = load("click-edge/score")
    ts = [int(i) * (p.U // 5) for i in times]
    # Only lagged features are returned. Avoid the parent builder's event selection.
    fs2, depth, acc, pitch = edge.sensor(root, tag)
    t = np.array([(2 * (u - 3 * p.U // 10) * fs2 - 1) // p.U for u in ts])
    delta = depth[t // 4] - depth[(t - 30 * fs2) // 4]
    vals = []
    for lag in (150, 30):
        base = np.array([(2 * (u - lag * p.U // 100) * fs2 - 1) // p.U for u in ts])
        ix = (base[:, None] - (fs2 // 5) * np.arange(21)) // 4
        z, back = ix[:, 0], ix[:, -1]
        diff = np.linalg.norm(np.diff(acc[ix], axis=1), axis=2)
        if lag == 150:
            vals.extend(
                [
                    np.log1p(np.maximum(0, depth[z])),
                    depth[z] < 1,
                    depth[z] > 10,
                    (depth[z] - depth[back]) / 2,
                    (depth[z] - depth[(base - 20 * fs2) // 4]) / 10,
                    pitch[z],
                    pitch[z] - pitch[back],
                ]
            )
        vals.extend(
            [np.log(1e-10 + diff[:, :10].mean(1)), np.log(1e-10 + diff[:, 10:].mean(1))]
        )
    vals.extend([delta > 6, delta < -6])
    return np.column_stack(vals)


def table(root, period, *, labels_only=False, forward=False):
    data = []
    state = []
    if period == "s19":
        helper = load("off-beat/score")
        rows, dates, _ = helper.load(root)
        cohorts = defaultdict(list)
        for r in rows:
            cohorts[r["tag"]].append(r)
        with checked(
            root / "deployments.csv", load("before-joining/score").WEAR
        ).open() as f:
            wear = {
                "sw" + r["tag"][-4:]: (
                    int(r["on_whale_s"]) + 90,
                    int(r["off_whale_s"]) - 30,
                )
                for r in csv.DictReader(f)
            }
        for tag in sorted(cohorts):
            if tag in ("sw078c", "sw091a", "sw133a"):
                continue
            b, a = [
                [
                    [v * (U // helper.wj.U) for v in r["clicks"]]
                    for r in cohorts[tag]
                    if r["focal"] == k
                ]
                for k in [1, 0]
            ]
            lo, hi = wear[tag]
            found = one_record(b, a, lo * U, hi * U, dates[tag], tag, forward=forward)
            if found:
                data.extend(found)
                if not labels_only:
                    state.extend(tag_state(root, tag, [r[0] for r in found]))
    else:
        meta = manifest("may-audio.sha256")
        for sheet in sorted(sheets(root), key=lambda s: s["stem"]):
            stem = sheet["stem"]
            if stem in ["sw140b_Coda_27", "sw143a_Coda_8"] or any(
                r["focal"] not in (0, 1) for r in sheet["rows"]
            ):
                continue
            sound = None
            stop = LAST_TICK[stem] * STEP
            if not labels_only:
                fs, x = decode(
                    checked(
                        root / "S04" / (stem + ".flac"), meta["S04/" + stem + ".flac"]
                    )
                )
                assert fs == 60000 and len(x) // 12000 - 1 == LAST_TICK[stem]
                stop = len(x) * U // fs - STEP
                sound = stream(x, fs)
            b, a = [
                [
                    prefix(sorted(r["times"]))
                    for r in sheet["rows"]
                    if r["focal"] == k and r["times"]
                ]
                for k in (1, 0)
            ]
            data.extend(
                one_record(
                    b,
                    a,
                    3 * U,
                    stop,
                    sheet["date"],
                    stem,
                    sound,
                    forward=forward,
                )
            )
    idx, day, name, h, c, y, r = map(np.asarray, zip(*data))
    if period != "s19":
        assert set(name) == set(LAST_TICK)
    return dict(idx=idx, day=day, name=name, h=h, c=c, y=y, r=r, m=np.asarray(state))


def fit(x, y):
    assert y.min() == 0 and y.max() == 1 and np.isfinite(x).all()
    b = np.zeros(x.shape[1])
    b[0] = math.log(y.mean() / (1 - y.mean()))
    reg = np.ones(len(b))
    reg[0] = 0

    def value(b):
        t = x @ b
        return np.logaddexp(0, t).sum() - y @ t + 0.5 * b[1:] @ b[1:]

    for _ in range(60):
        p = expit(x @ b)
        g = x.T @ (p - y) + b * reg
        if np.max(abs(g)) < 1e-6:
            return b
        step = np.linalg.solve((x.T * (p * (1 - p))) @ x + np.diag(reg), g)
        cost = value(b)
        for _ in range(40):
            if value(b - step) <= cost + 1e-9:
                b -= step
                break
            step *= 0.5
    raise ArithmeticError(("no convergence", max(abs(g))))


def groups(days):
    pairs = {
        "2015-04-01": "2015-03-31",
        "2015-04-10": "2015-04-07",
        "2016-05-13": "2016-05-12",
    }
    return np.array([pairs.get(d, d) for d in days])


def predict(x, y, folds):
    lp = np.zeros(len(y))
    for k in sorted(set(folds)):
        test = folds == k
        beta = fit(x[~test], y[~test])
        lp[test] = x[test] @ beta
    return lp


def paired(y, days, base, full, signal, label="E"):
    risk = expit(base)
    updated = expit(full)
    db = (risk - y) ** 2 - (updated - y) ** 2
    dl = np.logaddexp(0, base) - np.logaddexp(0, full) - y * (base - full)
    report = {}
    for d in sorted(set(days)):
        m = days == d
        report[d] = dict(
            n=int(m.sum()),
            events=int(sum(y[m])),
            **{label: int(sum(signal[m])), label + "_hits": int(sum(y[m] * signal[m]))},
            brier=db[m].mean(),
            nats=dl[m].mean(),
        )
    return dict(
        n=len(y),
        events=int(sum(y)),
        positive=int(sum(signal)),
        hits=int(signal @ y),
        base=float(((risk - y) ** 2).mean()),
        full=float(((updated - y) ** 2).mean()),
        brier=db.mean(),
        nats=dl.mean(),
        by_date=report,
        equal_brier=np.mean([v["brier"] for v in report.values()]),
        equal_nats=np.mean([v["nats"] for v in report.values()]),
    )


def contrasts(y, days, logits, cues):
    history, ready, full = logits
    result = paired(y, days, ready, full, cues[:, 1])
    result["all_vs_history"] = paired(y, days, history, full, cues[:, 1])
    result["ready_vs_history"] = paired(y, days, history, ready, cues[:, 0], "G")
    return result


def run(root, out):
    large = table(root, "s19")
    may = table(root, "may")
    d = large["day"]
    days = may["day"]
    y = large["y"]
    ym = may["y"]
    flags = groups(d)
    allset = np.ones(len(y), bool)
    keep = d != "2015-03-02"
    result = {}
    for i, k in enumerate(CONDITIONS):
        a = large["c"][:, i, :]
        ma = may["c"][:, i, :]
        section = {}
        for name, x, use in [
            ("common", large["h"], allset),
            ("motion", np.c_[large["h"], large["m"]], allset),
            ("drop", np.c_[large["h"], large["m"]], keep),
        ]:
            z = np.column_stack([x, a])[use]
            preds = [predict(z[:, :j], y[use], flags[use]) for j in [-2, -1, None]]
            section[name] = contrasts(y[use], d[use], preds, a[use])
        z1 = np.column_stack([large["h"], a])
        z2 = np.column_stack([may["h"], ma])
        held = [z2[:, :j] @ fit(z1[:, :j], y) for j in [-2, -1, None]]
        section["may"] = contrasts(ym, days, held, ma)
        if k == "20":
            np.savez(
                out / "clock-private.npz",
                train=z1,
                y=y,
                days=d,
                folds=flags,
                sensor=large["m"],
                test=z2,
                ym=ym,
                dates=days,
                raw=may["r"],
                may_before=held[1],
                may_after=held[2],
                record=may["name"],
                ticks=may["idx"],
                prior_ticks=large["idx"],
                prior_tags=large["name"],
            )
        print(
            k,
            [
                (p, round(v["brier"], 8), round(v["nats"], 6))
                for p, v in section.items()
            ],
            flush=True,
        )
        result[k] = section
    z = np.c_[may["h"], may["r"]]
    pred = predict(z[:, :-1], ym, days)
    full = predict(z, ym, days)
    w = may["r"][:, -1]
    result["waveform"] = paired(ym, days, pred, full, w)
    result["waveform"]["precision_E"] = (
        float(w @ may["c"][:, 1, 1] / w.sum()) if w.sum() > 0 else None
    )
    result["waveform"]["fraction_detected"] = float(
        w @ may["c"][:, 1, 1] / np.sum(may["c"][:, 1, 1])
    )
    print("waveform", result["waveform"])
    (out / "clock.json").write_text(
        json.dumps(
            result,
            sort_keys=True,
            indent=2,
            default=lambda v: v.item(),
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    run(args.root, args.out)
