"""Cover whole horizontal cells at fixed depths, including non-optimal fits."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrival_slack import A, B, DAY, lead, load


def cover(pos, pulse, shift, speed, levels=10):
    receivers = pos[:, :, pulse.t//lead.RATE]
    offsets = np.array([pulse.x, pulse.y, shift])*speed/lead.RATE
    points = np.array([[0., 0., -z] for z in (20, 100, 250)])
    half = 4000.
    for _ in range(levels):
        half /= 2
        points = np.concatenate([points+[i*half, j*half, 0]
                                 for i in (-1, 1) for j in (-1, 1)])
        dist = np.linalg.norm(points[:, None]-receivers, axis=2)
        error = abs(dist[:, 1:]-dist[:, :1]-offsets)
        # Each distance can change by at most the cell radius.
        # A tighter bound far from the array uses the gradient of
        # distance difference. Its norm is the distance between the
        # two unit directions, at most baseline / smaller range.
        radius = np.sqrt(2)*half
        lower = np.minimum(dist[:, 1:], dist[:, :1])-radius
        slope = np.minimum(2, np.linalg.norm(receivers[1:], axis=1)/np.maximum(lower, 1e-9))
        if levels == 9:  # original coarse triangle-only check
            slope = 2
        keep = (error <= .005*speed + slope*radius + 1e-8).all(axis=1)
        points = points[keep]
        error = error[keep]
    return points, (error <= .005*speed).all(axis=1), np.sqrt(2)*half


def check(pos, speed, levels):
    x, ok_x, radius = cover(pos, A[1], 13790, speed, levels)
    y, ok_y, _ = cover(pos, B[1], -9295, speed, levels)
    lead_ms = (B[1].t-A[1].t)/100
    print(speed, "cells", len(x), len(y), "feasible centers", sum(ok_x), sum(ok_y), flush=True)
    # The distance difference can rise by at most four cell radii.
    # Also test a stationary B compatible with the actual return.
    rx = pos[:, :, B[2].t//lead.RATE]
    ranges = np.linalg.norm(y[:, None]-rx, axis=2)
    observed = np.array([B[2].x, B[2].y, -9295+293])/100
    consistent = ok_y & (abs((ranges[:, 1:]-ranges[:, :1])*1000/speed-observed) <= 5).all(axis=1)
    best, feasible = -np.inf, -np.inf
    low, high = np.inf, -np.inf
    for i in range(0, len(x), 64):
        a = x[i:i+64]
        distance = np.linalg.norm(a[:, None]-y, axis=2)
        delta = np.linalg.norm(a, axis=1)[:, None]-np.linalg.norm(y, axis=1)-distance
        best = max(best, delta.max())
        if ok_x[i:i+64].any() and ok_y.any():
            feasible = max(feasible, delta[ok_x[i:i+64]][:, ok_y].max())
        if ok_x[i:i+64].any() and consistent.any():
            pair = delta[ok_x[i:i+64]][:, consistent]
            low, high = min(low, pair.min()), max(high, pair.max())
    later = (B[2].t-A[1].t)/100
    print("later feasible examples ms", later+1000*low/speed, later+1000*high/speed)
    print("attained and upper ms", lead_ms+1000*feasible/speed,
          lead_ms+1000*(best+4*radius)/speed)


if __name__ == "__main__":
    pos, _ = load(Path(sys.argv[1]), DAY)
    for speed in (1400, 1450, 1500):
        check(pos, speed, 9 if "--coarse" in sys.argv else 10)
