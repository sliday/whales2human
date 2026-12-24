"""Separate check with Decimal clocks and a fixed curvature bound."""
import csv
import hashlib
import sys
from decimal import Decimal as D
from pathlib import Path
from statistics import median

import numpy as np


def reconstruct(path, rows):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = list(enumerate(csv.DictReader(f), 2))
    tags = {}
    for tag in {r["tag"] for r in rows}:
        focal, candidates = [], []
        for line, r in data:
            if r["Tag"] != tag:
                continue
            pulses = [D(r["IPI"+str(i)] or 0) for i in range(1, 41)]
            good = [v for v in pulses if 0 < v < 65535]
            if not good:
                continue
            p = median(good)
            if r["Focal"] == "1.0":
                focal.append(p)
            elif r["Focal"] == "0.0":
                gaps = [D(r["ICI"+str(i)] or 0) for i in range(1, 41)]
                n = int(D(r["nClicks"] or 0)) - 1
                pos = [g for g in gaps if g > 0][:n]
                if n < 1 or len(pos) != n:
                    continue
                length = sum(pos)
                if pos != gaps[:n] and abs(length-D(r["Duration"] or 0)) > D(".000001"):
                    continue
                start = D(r["TsTo"])
                candidates.append((start+length, start, line, length, p))
        center = median(focal)
        tags[tag] = sorted(c for c in candidates if abs(c[-1]-center) > D(".1"))
    for row in rows:
        seq = tags[row["tag"]]
        anchor = next(c for c in seq if c[2] == int(row["anchor_line"]))
        events = [c for c in seq if c <= anchor and anchor[0]-c[0] <= 300]
        n = len(events)
        assert n == int(row["n_nw"])
        # Rotate the end-time slots instead of the marks. Scan backwards
        # only as far as the candidate's start, checking each earlier pulse.
        bits = []
        for shift in range(n):
            pulses = {}
            hit = False
            for i, (end, *_) in enumerate(events):
                length, pulse = events[(i-shift) % n][-2:]
                for j in reversed(range(i)):
                    if events[j][0] <= end-length:
                        break
                    if abs(pulses[j]-pulse) > D(".1"):
                        hit = True
                pulses[i] = pulse
            bits.append(hit)
        assert bits[0] == bool(int(row["o_overlap"]))
        row["q"] = sum(bits) / n


def evaluate(rows):
    dates = np.array([r["date"] for r in rows])
    y = np.array([int(r["y_dive"]) for r in rows])
    lines = np.array([int(r["anchor_line"]) for r in rows])
    o = np.array([int(r["o_overlap"]) for r in rows])
    q = np.array([r["q"] for r in rows])
    for flag in (0, 1):
        m = (o == flag) & (o != q)
        print("variable O", flag, "positive / total", y[m].sum(), m.sum())
    fields = ("depth_m pitch_mean_10s v_speed_10s v_speed_60s min_since_deep "
              "roll_std_10s sin_roll_10s cos_roll_10s own_called_60s nw_rate_min").split()
    base = np.array([[float(r[k]) for k in fields] +
                     [np.log1p(int(r[k])) for k in ("n_own", "n_nw")] for r in rows])
    days = np.unique(dates)
    results, signs = [], []
    for day in days:
        train = dates != day
        t = dates[train]
        w = np.array([len(t)/((len(days)-1)*np.sum(t == d)) for d in t])
        probs = [np.full(sum(~train), np.average(y[train], weights=w))]
        for extra in ([], [o], [q], [q, o-q], [q, o]):
            a = np.column_stack([base] + extra)
            a -= w @ a[train] / len(t)
            scales = np.sqrt(w @ (a[train]**2) / len(t))
            a /= np.where(scales < 1e-12, 1., scales)
            a = np.column_stack((a, np.ones(len(rows))))
            z = a[train]
            reg = np.full(a.shape[1], 5.)
            reg[-1] = 0.
            bound = (z.T*w) @ z * .25 + np.diag(reg)
            b = np.zeros(len(reg))
            for _ in range(5000):
                p = 1/(1+np.exp(-(z@b)))
                step = np.linalg.solve(bound, z.T @ (w*(y[train]-p)) - reg*b)
                b += step
                if max(abs(step)) < 1e-12:
                    break
            else:
                raise RuntimeError("unconverged fit")
            if len(probs) == 4:
                signs.append(b[-2] < 0)
            probs.append(1/(1+np.exp(-(a[~train]@b))))
        p = np.clip(np.array(probs).T, 1e-6, 1-1e-6)
        loss = -np.log(np.where(y[~train, None], p, 1-p))
        results.append(loss.mean(axis=0))
        for v in loss[lines[~train] == 363]:
            print("363 contribution", "%.8f" % ((v[4]-v[3])/len(loss)/len(days)))
    print("n prevalence M MO MQ MQres MQO negative_slopes")
    print(len(rows), *("%.8f" % v for v in np.mean(results, axis=0)), sum(signs))


if __name__ == "__main__":
    table = Path(__file__).resolve().parents[1] / "quorum-descent-rows.tsv"
    raw = table.read_text().replace("\n", "\r\n").encode()
    assert hashlib.sha256(raw).hexdigest() == (
        "53ebfe58f73556e5646b26ba531dbc3ff8ae3fe59b3c501e184147392655a216")
    rows = [r for r in csv.DictReader(raw.decode().splitlines(), delimiter="\t")
            if float(r["depth_m"]) < 20]
    reconstruct(Path(sys.argv[1]), rows)
    spaced = []
    for r in sorted(rows, key=lambda a: D(a["t0"])):
        if all(r["tag"] != s["tag"] or D(r["t0"])-D(s["t0"]) >= 1200 for s in spaced):
            spaced.append(r)
    evaluate(rows)
    evaluate(spaced)
    evaluate([r for r in rows if r["anchor_line"] != "363"])
