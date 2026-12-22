"""Forecast one more array click from earlier intervals on two directional tracks."""
import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

DIGEST = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
SEC = 100_000  # 10 microsecond ticks
BIN, MINUTE = 10*SEC, 60*SEC
SEED = 20261222


class Track(NamedTuple):
    name: int
    t: np.ndarray
    way: dict


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check beat-pace-trains.txt from 8f13f38fc")
    days = defaultdict(list)
    for line in path.read_text().splitlines():
        left, right = line.split(" | ")
        day, name, *ticks = left.split()
        first, *directions = right.split()
        way = {int(first)+i: int(d) for i, d in enumerate(directions) if d != "-"}
        days[day].append(Track(int(name), np.cumsum(np.array(ticks, dtype=np.int64)), way))
    return days


def certificate(t):
    """First click by which a retained pace bin is certain without future data."""
    d = np.diff(t)
    count = Counter()
    for i in range(len(d)-5):
        median = np.median(d[max(0, i-5):i+6])
        if 30_000 < median < 2*SEC and 4*abs(d[i]-median) < median:
            b = t[i]//BIN
            count[b] += 1
            if count[b] >= 5:
                return i+6
    return len(t)


class History(NamedTuple):
    t: np.ndarray
    track: np.ndarray
    median: np.ndarray
    past: np.ndarray
    direction: np.ndarray
    target: np.ndarray


def regular(past):
    last = past[:, -5:]
    med = np.sort(last, axis=1)[:, 2]
    ok = (med >= 30_000) & (med <= 2*SEC)
    ok &= (4*abs(last - med[:, None]) <= med[:, None]).all(axis=1)
    return med, ok


def histories(tracks, cutoffs):
    rows = []
    cuts = Counter()
    for tr in tracks:
        t = tr.t
        cuts["clicks"] += len(t)
        cuts["short"] += min(17, len(t))
        if len(t) < 18:
            continue
        past = sliding_window_view(np.diff(t), 12)
        i = np.arange(cutoffs[tr.name], len(t))
        cuts["uncertified"] += len(t)-17-len(i)
        median, ok = regular(past[i-12])
        cuts["irregular"] += int((~ok).sum())
        i = i[ok]
        way = np.array([tr.way.get(b-1, np.nan) for b in t[i]//BIN])
        cuts["no prior bearing"] += int(np.isnan(way).sum())
        good = np.isfinite(way)
        ix = i[good]
        rows.append(History(t[ix], np.full(len(ix), tr.name), median[ok][good], past[ix-12],
                            way[good], np.append(t, -1)[ix+1]))
    full = [np.concatenate(v) for v in zip(*rows)]
    order = np.argsort(full[0], kind="stable")
    return History(*(v[order] for v in full)), cuts


def phase_rows(a, b, move, strict, cutoff, cuts):
    """Look up only the latest A click at each B time."""
    offset = move*SEC
    lo, hi = np.searchsorted(b.t, [a.t[cutoff]+offset, a.t[-1]+offset+250_001])
    j = np.arange(lo, hi)
    j = j[b.track[j] != a.name]
    at = b.t[j] - offset
    i = np.searchsorted(a.t, at, side="right")-1
    past = sliding_window_view(np.diff(a.t), 12)[i-12]
    med, ok = regular(past)
    age = at-a.t[i]
    ok &= (age >= (10_000 if strict else 1500)) & (4*age <= 5*med)
    j, age, med, past = j[ok], age[ok], med[ok], past[ok]
    cuts["candidate pairs"] += len(j)
    # Directions in the text are array delays in 0.05 microseconds.
    direction = np.array([a.way.get(k-1, np.nan) for k in (b.t[j]-offset)//BIN])
    apart = abs(direction-b.direction[j]) >= (20_000 if strict else 10_000)
    copies = (abs(past-b.past[j]) <= 150).sum(axis=1) >= 10
    cuts["bearing reject"] += int((~apart).sum())
    cuts["copy"] += int((apart & copies).sum())
    keep = apart & ~copies
    return j[keep], 2*np.pi*age[keep]/med[keep]


def correct(train, residual, held):
    """Fit the correction and two unit responses for the artificial signal check."""
    x = np.column_stack((np.cos(train), np.sin(train)))
    z = np.column_stack((np.cos(held), np.sin(held)))
    centered = x-x.mean(axis=0)
    zc = z-x.mean(axis=0)
    rhs = centered.T @ np.column_stack((residual, x))
    w = np.linalg.solve(centered.T @ centered + 20*np.eye(2), rhs)
    return zc @ w, zc @ np.array([-w[1, 0], w[0, 0]]), z


def forecast(tracks, move=0, strict=False, certified=False):
    cutoffs = {a.name: max(17, certificate(a.t)) if certified else 17 for a in tracks}
    b, cuts = histories(tracks, cutoffs)
    baseline = (b.median+b.past[:, -1])/2
    raw = (b.target-b.t-baseline)/100
    y = np.clip(raw, -50, 50)
    output = []
    group = 0
    for a in tracks:
        if len(a.t) <= cutoffs[a.name]:
            continue
        j, phase = phase_rows(a, b, move, strict, cutoffs[a.name], cuts)
        if not len(j):
            continue
        keys = np.column_stack((b.track[j], b.t[j]//MINUTE))
        order = np.lexsort((keys[:, 1], keys[:, 0]))
        starts = np.flatnonzero(np.any(np.diff(keys[order], axis=0), axis=1))+1
        for indices in np.split(order, starts):
            k = j[indices]
            mid = b.t[k[0]]//MINUTE*MINUTE + MINUTE//2
            train = (b.t[k] < mid) & (b.target[k] >= 0) & (b.target[k] < mid)
            test = b.t[k] >= mid
            cuts["calibration"] += int(train.sum())
            cuts["incomplete at split"] += int((~train & ~test).sum())
            if train.sum() < 12:
                cuts["too few prior"] += int(test.sum())
                continue
            if not test.any():
                continue
            pred, quad, z = correct(phase[indices[train]], y[k[train]], phase[indices[test]])
            # Compute every eligible prediction before looking for a subsequent B mark.
            ix = k[test]
            output.append(np.column_stack((ix, np.full(len(ix), a.name), np.full(len(ix), group),
                                           pred, quad, z)))
            group += 1
    if not output:
        raise ValueError("No test decisions")
    matrix = np.concatenate(output)
    i = matrix[:, 0].astype(int)
    known = b.target[i] >= 0
    cuts["unknown pairs"] = int((~known).sum())
    cuts["unknown B"] = len(np.unique(i[~known]))
    return b, baseline, raw, y, matrix, cuts
