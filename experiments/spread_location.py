"""Retrospective fourth-receiver and geometry checks for T-736."""
import numpy as np
from scipy.optimize import least_squares

import close_lead as lead


def support(day, histories, check, bound):
    end = 120*lead.RATE
    paths = [b for t, b in histories.items() if t <= end-2500*lead.MS]
    counts = []
    for k in range(120):
        peaks = sorted((t+k*lead.RATE) % end for t in check)
        used, raw, separate = set(), 0, 0
        for b in paths:
            shift = lead.fourth(b, peaks, bound)
            if shift is None:
                continue
            raw += 1
            ids = {(j, u) for p in b for j, u in enumerate(p.times())}
            ids.update((3, lead.window(peaks, p.t+shift, lead.TOL)[0]) for p in b)
            if not ids & used:
                separate += 1
                used.update(ids)
                if not k:
                    print("support", day, *(p.t for p in b), shift)
        counts.append((raw, separate))
    null = np.array(counts[1:])
    print(day, "history check", len(paths), counts[0], "mean", null.mean(axis=0),
          "max", null.max(axis=0), "ties or better", (null >= counts[0]).sum(axis=0))


def fits(rec, pulse, shift, speed):
    obs = np.array([pulse.x, pulse.y, shift])*speed/lead.RATE
    center = rec[:, :2].mean(axis=0)
    points = []
    for depth in (20, 100, 250):
        def residual(xy):
            ranges = np.linalg.norm(rec-np.r_[xy, -depth], axis=1)
            return ranges[1:]-ranges[0]-obs
        for x in (-1000, 0, 1000):
            for y in (-1000, 0, 1000):
                fit = least_squares(residual, center+[x, y], bounds=(-4000, 4000))
                if max(abs(fit.fun)) <= .005*speed:
                    points.append(np.r_[fit.x, -depth])
    return np.array(points)


def geometry(day, pos, a, b, p, check, limit):
    w = lead.fourth(a, check, limit)
    v = lead.fourth(b, check, limit)
    offset = lead.window(check, p.t+v, lead.TOL)[0]-p.t
    receivers = pos[:, :, p.t//lead.RATE]
    for speed in (1450, 1500):
        u = fits(receivers, a[-1], w, speed)
        z = fits(receivers, p, offset, speed)
        margins = [(p.t-a[-1].t)/lead.RATE +
                   (np.linalg.norm(x)-np.linalg.norm(y)-np.linalg.norm(x-y))/speed
                   for x in u for y in z]
        print("margin", day, p.t, speed, len(u), len(z),
              (min(margins), max(margins)) if margins else "unresolved")
