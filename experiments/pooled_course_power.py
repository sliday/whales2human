"""Could the pooled-course test of T-1522 have seen a whale attend to its neighbours? Plan: pooled-course-power-plan.md

    python3 -I experiments/pooled_course_power.py [--draws 1000]

Needs NumPy. Reads the two forecast tables of T-1522, no audio."""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent / "adeon"
TABLES = {"season-forecasts.csv": "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa", "later-forecasts.csv": "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b"}
PUBLISHED, SEED, BOOT = (0.2251, 0.0999, 0.0129), 20261223, 400


def clip(v):
    return np.clip(v, -2.5, 2.5)


def load():
    rows = []
    for name, digest in TABLES.items():
        data = (HERE / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"{name} is not the version checked here")
        rows += csv.DictReader(data.decode().splitlines())
    c = lambda k: np.array([float(r[k]) for r in rows])
    m = c("neighbours_x") * c("axis_x") + c("neighbours_y") * c("axis_y")
    return (np.unique([r["station_day"] for r in rows], return_inverse=True)[1], clip(np.c_[c("own_last"), c("own_mean")]),
            clip(c("older")), clip(m), clip(c("pooled")), clip(c("next")))


def res(v, x):
    return v - x @ np.linalg.lstsq(x, v, rcond=None)[0]


class Rows:
    """The three partial correlations of M with a next speed, with intervals from whole station-days."""
    def __init__(self, day, own, older, m, pooled):
        self.day, self.n = day, day.max() + 1
        self.q = [np.linalg.qr(x)[0] for x in (own, np.c_[own, older], np.c_[own, pooled])]
        self.m = [m - q @ (q.T @ m) for q in self.q]
        self.days = np.eye(self.n)[day]

    def r(self, y):
        """y: forecasts x draws"""
        out = []
        for q, m in zip(self.q, self.m):
            e = y - q @ (q.T @ y)
            out.append((m @ e) / (len(m) * m.std() * e.std(0)))               # spreads around the mean, as published
        return np.array(out)

    def low_high(self, y, i, reps, rng):
        """As published: the products are resampled, the two spreads stay fixed."""
        q, m = self.q[i], self.m[i]
        e = y - q @ (q.T @ y)
        num, count = self.days.T @ (m[:, None] * e), self.days.sum(0)
        k = rng.multinomial(self.n, np.full(self.n, 1 / self.n), size=reps)
        r = (k @ num) / (k @ count)[:, None] / (m.std() * e.std(0))
        return np.percentile(r, [2.5, 97.5], axis=0)


def strength(test, base, cue):
    """The coefficient at which this cue alone gives the published row 1."""
    lo, hi = 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if test.r(clip(base + mid * cue)[:, None])[0, 0] < PUBLISHED[0] else (lo, mid)
    return lo


def truth(own, older, m, rho):
    """Best estimate of the neighbours' real movement when a share rho of var(M | own) is real."""
    a, b = res(m, own), res(m, np.c_[own, older])
    return m - min(1.0, (1 - rho) * (a @ a) / (b @ b)) * b


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--draws", type=int, default=1000)
    draws = p.parse_args().draws
    day, own, older, m, pooled, y = load()
    test, rng = Rows(day, own, older, m, pooled), np.random.default_rng(SEED)
    real = test.r(y[:, None])[:, 0]
    print(f"{len(y)} forecasts, {test.n} station-days")
    for i, name in enumerate(("own movement", "+ older course", "+ pooled course")):
        lo, hi = test.low_high(y[:, None], i, 4000, rng)[:, 0]
        print(f"  row {i + 1}, given {name:16s} {real[i]:+.4f} ({lo:+.4f} to {hi:+.4f})")
    if not np.allclose(real, PUBLISHED, atol=6e-5):
        raise SystemExit("the published rows do not come back")

    v = [x @ x for x in test.m]
    print(f"share of the neighbours' variance (given own) left by the older course {v[1] / v[0]:.3f}, by the pooled course {v[2] / v[0]:.3f}")
    x = np.c_[own, older, m]
    for name, t in (("pooled course", pooled), ("next speed", y)):
        b = np.linalg.lstsq(x, t, rcond=None)[0]
        print(f"  weights in the {name:14s} older {b[2]:+.3f}, neighbours {b[3]:+.3f}, neighbours' part {b[3] / (b[2] + b[3]):.2f}")

    base, noise = y - res(y, own), res(y, np.c_[own, older, m, pooled])
    signs = rng.choice((-1.0, 1.0), size=(test.n, draws))[day]
    g = strength(test, base + noise, pooled)
    for rho in (1.0, 0.75, 0.5):
        cue = truth(own, older, m, rho)
        c = strength(test, base + noise, cue)
        print(f"rho {rho}: strength of the pooled course {g:.3f}, of attention {c:.3f}\n   f   row 1   row 2   row 3 (90% of draws)       detected   at or below {PUBLISHED[2]}")
        kept, seen = 0.0, {}
        for f in np.arange(11) / 10:
            z = clip((base + (1 - f) * g * pooled + f * c * cue)[:, None] + noise[:, None] * signs)
            r = test.r(z)
            seen[f] = (test.low_high(z, 2, BOOT, rng)[0] > 0).mean()
            below = (r[2] <= real[2]).mean()
            kept = f if below >= 0.05 else kept
            lo, hi = np.percentile(r[2], [5, 95])
            print(f"  {f:.1f} {r[0].mean():+.3f}  {r[1].mean():+.3f}  {r[2].mean():+.3f} ({lo:+.3f} to {hi:+.3f})   {seen[f]:6.1%}   {below:6.1%}")
        void = seen[0.0] > 0.10
        verdict = ("void" if void else "the page is right" if seen[0.5] >= 0.8 and kept <= 0.25 else "row 3 is blind" if seen[1.0] < 0.8 else "partly blind")
        print(f"  largest part not excluded {kept:.1f}: {verdict}" + (" (decides)" if rho == 1 else " (sensitivity)"))


if __name__ == "__main__":
    main()
