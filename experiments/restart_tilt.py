"""Forecast apparent tilt on paired tags. See restart-tilt-plan.md."""
import argparse
import csv
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pace_transfer import PAIRS, S, read, ridge, shared
from recipient_pitch import FLAGS

ORDERS = {"sw14_119": "ab", "sw15_061": "bc", "sw15_078": "ab",
          "sw15_090": "ab", "sw15_091": "ab"}


def sensors(root):
    manifest = (HERE / "after-tagging/inputs.sha256").read_text().splitlines()
    pins = {Path(name).name: h for h, name in map(str.split, manifest)}
    out = {}
    for day, pair in ORDERS.items():
        for tail in pair:
            tag = day + tail
            path = root / (tag + "prh10.mat")
            with path.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != pins[path.name]:
                    raise ValueError(f"Unexpected file {path.name}")
            mat = loadmat(path, variable_names=["A", "p", "fs"], squeeze_me=True)
            if mat["fs"] != 10 or mat["A"].shape != (len(mat["p"]), 3):
                raise ValueError(f"Unexpected sensor layout {tag}")
            out[tag] = mat["p"], mat["A"]
    return out


def patterns(t):
    """First instance per bin per pattern, indexed by its seventh click."""
    gaps = np.diff(t)
    regular = (gaps >= S//4) & (gaps <= 3*S//2)
    ok = np.logical_and.reduce([regular[i:i+len(t)-6] for i in (0, 1, 3, 4, 5)])
    middle = gaps[2:-3]
    restart = (middle >= 2*S) & (middle <= 30*S)
    for r, mask in enumerate((regular[2:-3], restart)):
        ids = np.flatnonzero(ok & mask) + 6
        bins = (t[ids] + S) // (10*S)
        yield r, len(ids), ids[np.r_[True, np.diff(bins) != 0]] if len(ids) else ids


def sensor_time(tag, local):
    if tag == "sw15_091a" and local > 6432*S:
        return local - 1123*(S//100)
    return local


def wear_bounds():
    path = HERE / "behaviour-labels/deployments.csv"
    checksum = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if checksum != "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee":
        raise ValueError("Unexpected S1821W release")
    with path.open(encoding="utf-8", newline="") as f:
        return {r["tag"]: (int(r["on_whale_s"])*S, int(r["off_whale_s"])*S)
                for r in csv.DictReader(f)}


def margins(bounds, tag, local):
    t = sensor_time(tag, local)
    start, end = bounds[tag]
    return t-40*S-start, end-t-4*S


def wear_audit(rows, bounds):
    """A margin below zero puts some of this window outside estimated wear."""
    counts, decisions, pairs = Counter(), set(), set()
    for i, (day, order, d) in enumerate(rows):
        pair = ORDERS[day]
        for letter in pair:
            tag = day+letter
            zero = 0 if letter == pair[0] else PAIRS[day][pair]*(S//100)
            left, right = margins(bounds, tag, d.time-zero)
            if min(left, right) < 30*S:
                print("wear", tag, order, "restart" if i%2 == 0 else "control",
                      d.row, "margins (s)", left/S, right/S)
            if min(left, right) < 0:
                counts[tag] += 1
                decisions.add(i)
                pairs.add(i//2)
    print("outside wear", dict(counts), "decisions", len(decisions), "pairs", len(pairs))


def state(tag, sensor, local, follow):
    if tag == "sw15_091a" and abs(local - 6432*S) <= 80*S:
        return "gap"
    i = sensor_time(tag, local) // (S//10)
    p, a = sensor
    end = min(len(p), 10*FLAGS.get("sw" + tag[5:], float("inf")))
    if i < 600 or i > end-600:
        return "edge"
    if not np.isfinite(p[[i-80, i]]).all() or p[i] < 100:
        return "depth"
    # Ten-sample means ending at t-16, t-15, ... t (through t+4 for B).
    v = a[i-169:i+1+40*follow].reshape(-1, 10, 3).mean(axis=1)
    norm = np.linalg.norm(v, axis=1)
    valid = (norm > 0) & np.isfinite(norm)
    if not valid.all():
        return "history" if not valid[:17].all() else "follow"
    u = v / norm[:, None]
    angle = np.degrees(np.arccos((u[:-1]*u[1:]).sum(axis=1).clip(-1, 1)))
    tilt = np.log1p(angle.reshape(-1, 4).mean(axis=1))  # L(-12), L(-8), ...
    return p[i], (p[i]-p[i-80])/8, tilt


@dataclass
class Decision:
    time: int
    row: int
    x: np.ndarray
    lead: float
    y: float


def eligible(clicks, data, a, b, a_zero, b_zero, limit, counts, bounds=None):
    t, _, loc = clicks[a]
    t = t + a_zero
    u = clicks[b][0] + b_zero
    picks = [[], []]
    for r, n, ids in patterns(t):
        c = counts[r]
        c["raw"] += n
        c["bins"] += len(ids)
        for k in ids:
            now = t[k]+S
            left, right = u.searchsorted([now-10*S, now], side="right")
            h = u[left:right]
            if len(h) < 5:
                c["few"] += 1
                continue
            left, right = t.searchsorted([now-10*S, now], side="right")
            if shared(t[left:right], h)[0] >= limit:
                c["copy"] += 1
                continue
            source = state(a, data[a], now-a_zero, False)
            if isinstance(source, str):
                c[source] += 1
                continue
            dest = state(b, data[b], now-b_zero, True)
            if isinstance(dest, str):
                c[dest] += 1
                continue
            if bounds is not None and min(*margins(bounds, a, now-a_zero),
                                          *margins(bounds, b, now-b_zero)) < 30*S:
                c["wear"] += 1
                continue
            da, va, la = source
            db, vb, lb = dest
            x = np.array([da, va, la[3], db, vb, lb[3], lb[2], len(h), (now-h[-1])/S,
                          np.median(np.diff(h))/S, np.median(np.diff(t[k-3:k+1]))/S])
            picks[r].append(Decision(now, int(loc[k]), x, lb[1], lb[4]))
            c["kept"] += 1
    return picks


def match(controls, restarts):
    scale = np.array([50, .5, .5, 50, .5, .5, .5, 5, 1])
    used = set()
    times = np.array([d.time for d in controls])
    for restart in restarts:
        delta = abs(times - restart.time)/S
        candidates = np.flatnonzero((delta >= 12) & (delta <= 300))

        def cost(i):
            diff = (restart.x[:9]-controls[i].x[:9])/scale
            return (delta[i]/180)**2 + diff@diff

        best = min((i for i in candidates if i not in used), key=cost, default=None)
        if best is not None:
            used.add(best)
            yield restart, controls[best]


def sample(clicks, data, shift, limit, bounds=None):
    for day, pair in ORDERS.items():
        offset = PAIRS[day][pair]*(S//100)
        counts = [Counter(), Counter()]
        for order, za, zb in ((pair, 0, offset), (pair[::-1], offset, 0)):
            a, b = (day+x for x in order)
            picks = eligible(clicks, data, a, b, za, zb+shift*S, limit, counts, bounds)
            for event, control in match(*picks):
                for decision in (event, control):
                    yield day, order, decision
        if not shift and limit == 4:
            print(day, "restart", dict(counts[1]), "control", dict(counts[0]))


def audit_prefix(clicks, data, rows):
    """Remove all later marks, keeping even a 30 s gap from the start of the bin."""
    for i, (day, order, d) in enumerate(rows):
        a, b = (day+letter for letter in order)
        pair = ORDERS[day]
        zero = {day+pair[0]: 0, day+pair[1]: PAIRS[day][pair]*(S//100)}
        history = {}
        for tag in (a, b):
            stop = d.time-zero[tag]
            lo, hi = clicks[tag][0].searchsorted([stop-50*S, stop], side="right")
            history[tag] = tuple(arr[lo:hi] for arr in clicks[tag])
        picks = eligible(history, data, a, b, zero[a], zero[b], 4, [Counter(), Counter()])
        selected = [p for p in picks[1-i%2] if p.row == d.row]
        if len(selected) != 1 or not np.array_equal(selected[0].x, d.x):
            raise ValueError(f"Decision depends on later marks at {a} row {d.row}")
    print("history-only checks", len(rows))


def score(rows, details):
    day, order, d = zip(*rows)
    day = np.array(day)
    x = np.stack([r.x for r in d])
    y = np.array([r.y for r in d])
    lead = np.array([r.lead for r in d])
    metrics, wins = [], {}
    for date in ORDERS:
        test = day == date
        if not test.any():
            raise RuntimeError(f"Inconclusive: no pairs on {date}")
        pred = ridge(x, y, ~test)
        loss = (pred - y[test])**2
        alt = (pred - .1 - y[test])**2
        gains = (loss-alt).reshape(-1, 2)
        for j, gain in zip(np.flatnonzero(test)[::2], gains[:, 0]):
            wins[d[j].row] = (d[j+1].row, gain > 0)
        deficit = np.diff(y[test].reshape(-1, 2), axis=1).mean()
        before = np.diff(lead[test].reshape(-1, 2), axis=1).mean()
        g, decoy = gains.mean(axis=0)
        record = (loss[::2].mean(), alt[::2].mean(), g, decoy, g-decoy, deficit, before)
        metrics.append(record)
        if details:
            print(date, "pairs", len(gains), "wins", sum(gains[:, 0] > 0),
                  "orders", dict(Counter(np.array(order)[test][::2].tolist())), np.round(record, 8))
            for i in [gains[:, 0].argmin(), gains[:, 0].argmax()]:
                j = np.flatnonzero(test)[2*i]
                print("  order, seventh row, pred, observed, control row, observed",
                      order[j], d[j].row, round(pred[2*i], 6), round(d[j].y, 6),
                      d[j+1].row, round(d[j+1].y, 6))
    m = np.array(metrics)
    print("date means: baseline, alternative, gain, decoy, advantage, deficit, lead")
    print(np.round(m.mean(axis=0), 8))
    if details:
        leave = (m.sum(axis=0)-m)/(len(m)-1)
        print("leave one date out, gain and advantage", np.round(leave[:, [2, 4]], 7))
        signs = np.array(list(product([-1, 1], repeat=len(m))))
        print("sign tail", np.mean((signs*m[:, 4]).mean(axis=1) >= m[:, 4].mean()))
        print("mean absolute match differences", np.round(abs(x[::2]-x[1::2]).mean(axis=0), 5))
    return wins


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clall", type=Path)
    parser.add_argument("s06", type=Path)
    args = parser.parse_args()
    clicks = read(args.clall)
    data = sensors(args.s06)
    for shift, limit in [(0, 4), (0, 3), (-1, 4), (1, 4)]:
        rows = list(sample(clicks, data, shift, limit))
        print("shift", shift, "limit", limit, "pairs", len(rows)//2)
        primary = shift == 0 and limit == 4
        wins = score(rows, primary)
        if primary:
            reference = wins
            original = rows
            audit_prefix(clicks, data, rows)
        else:
            same = reference.keys() & wins.keys()
            flips = sorted(k for k in same if wins[k][1] != reference[k][1])
            print("common restarts", len(same), "same controls",
                  sum(wins[k][0] == reference[k][0] for k in same),
                  "reversals", len(flips), "first three", flips[:3])
    print("Post hoc S1821W wear check")
    bounds = wear_bounds()
    wear_audit(original, bounds)
    rows = list(sample(clicks, data, 0, 4, bounds))
    print("wear pairs", len(rows)//2)
    score(rows, True)
