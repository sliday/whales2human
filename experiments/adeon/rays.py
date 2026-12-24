"""What do our straight rays make of a whale in water that bends them? Needs no data.

    python3 rays.py

Two water columns, 868 m deep: a mild one and a sharp one, as under the Gulf Stream. Each with its layers 40 m higher and 40 m lower, as an
inner tide would move them. Printed: the depth and range that scan.py would give, and how far the echo comes in above its foretold elevation."""
import numpy as np

import lander

H, CELL = 868.0, 2.0
Z = np.arange(0, H + 1, CELL)
COLUMN = dict(straight=((0, 900), (1500, 1500)),
              mild=((0, 60, 200, 500, 700, 900), (1530, 1526, 1516, 1503, 1494, 1491)),
              sharp=((0, 120, 300, 500, 700, 900), (1540, 1538, 1525, 1508, 1494, 1490)))
ANGLES = np.linspace(0.3, 80, 8000)


def cross(speed, top, bottom):
    """range and time of rays between two depths, by the angle at which they reach the floor"""
    s = speed[(Z >= top) & (Z < bottom)][None]
    c = np.cos(np.radians(ANGLES))[:, None] / speed[-1] * s
    c = np.where(c < 1, c, np.nan)
    up = np.sqrt(1 - c ** 2)
    return (CELL * c / up).sum(1), (CELL / s / up).sum(1)


def arrive(speed, depth, far):
    """angle and time of the direct sound and of the echo from the surface"""
    x, t = cross(speed, depth, H)
    y, u = cross(speed, 0, depth)
    out = []
    for r, w in ((x, t), (x + 2 * y, t + 2 * u)):
        ok = np.isfinite(r)
        if r[ok].max() < far:
            return None
        out.append((np.interp(far, r[ok][::-1], ANGLES[ok][::-1]), np.interp(far, r[ok][::-1], w[ok][::-1])))
    return out


if __name__ == "__main__":
    for name, (z, v) in COLUMN.items():
        for shift in (0,) if name == "straight" else (-40, 0, 40):
            speed = np.interp(Z, [z[0], *(q + shift for q in z[1:-1]), z[-1]], v)
            for far in (1000, 2000, 3000):
                say = []
                for depth in (400.0, 600.0):
                    a = arrive(speed, depth, far)
                    if a is None:
                        say.append(f"{depth:.0f} m: no direct sound")
                        continue
                    r, d = lander.locate(np.array([a[0][0]]), np.array([a[1][1] - a[0][1]]), H)
                    say.append(f"{depth:.0f} m deep, seen at {d[0]:.0f} m and {r[0]:.0f} m away, echo {a[1][0] - np.degrees(np.arctan2(H + d[0], r[0])):+.1f} deg")
                print(f"{name:8s} layers {shift:+3d} m, {far} m away | " + " | ".join(say))
