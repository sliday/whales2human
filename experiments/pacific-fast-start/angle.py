#!/usr/bin/env python3
"""Is a caller with a late echo deep, or near the surface and heard by way of the seabed? Thought of after both counts.

The microphone hangs about 10 m above the seabed, so each click comes back from below at most 13.4 ms later, when the
whale is straight above, and sooner the lower it stands: delay = 13.4 ms x sine of the angle. A second pulse up to 9.5 ms
can also be the whale's own head (its length sets the spacing), a later one cannot. Angle and depth of the recorder say
when the second bounce (seabed, surface, microphone) of a whale at the surface would come. If the late echo comes at least
15% sooner, it is the first echo off the surface, and the whale is deep. The last column is the best sinking line that the
second reader (surface.py) finds 8 to 200 ms after the clicks, where a whale that dives from near the surface would show.

    python3 angle.py DIRECTORY_WITH_TABLES DIRECTORY_WITH_SAVED_SOUND angle.csv
"""
import csv, math, os, sys
import numpy as np
import scan as m
import score as count
import surface as near_surface
from cards import load

HANG, SOUND, LATE = 10.0, 1.5, 300.0           # m above the seabed, m per ms, ms
FIRST, LAST, STANDS = 9.5, 13.4, 8.0           # ms, ms, dB over the median level from 7 to 30 ms


def stack(e, noise, t, I):
    """Median level 0 to 30 ms after the clicks (0.1 ms steps, dB below the click)."""
    R = []
    for i in I:
        a = int(round(t[i] * m.FS)); a = a - 8 + int(np.argmax(e[a - 8:a + 9])) if a >= 8 else a; z = e[a:a + 300]
        if len(z) == 300 and e[a] > noise[a]: R.append((z - noise[a:a + 300]) / (e[a] - noise[a]))
    return 10 * np.log10(np.maximum(np.median(R, 0), 1e-3)) if len(R) >= 5 else None


def seabed(L):
    """The highest point between 9.5 and 13.4 ms, if it is a peak and stands out."""
    a, b = int(FIRST * 10), int(LAST * 10); i = a + int(np.argmax(L[a:b + 1])); ok = a < i < b and L[i] - np.median(L[70:300]) >= STANDS and L[i] >= L[i - 5:i + 6].max()
    return (i / 10, float(L[i])) if ok else None


def bounce(ms, deep):
    """When the second bounce of a whale at the surface comes, for a seabed echo after ms."""
    sine = min(1.0, ms * SOUND / (2 * HANG)); up = deep - HANG; way = up / sine; aside = math.sqrt(max(way * way - up * up, 0)); return (math.hypot(aside, 2 * deep + up) - way) / SOUND


def depth(ms, echo, deep):
    """Depth of the whale if the late echo is the first one off the surface."""
    sine = min(1.0, ms * SOUND / (2 * HANG)); D = deep - HANG; a = echo * SOUND; return (2 * D * a / sine + a * a) / (4 * D + 2 * a / sine)


def main(tables, sound, out):
    H = {r["recorder"]: max(float(x) for x in r["recorder_m"].split()) for r in csv.DictReader(open(os.path.join(tables, "effort.csv"))) if r["recorder_m"].split()}; W = []
    for r in csv.DictReader(open(os.path.join(tables, "calls.csv"))):
        if not count.readable(r) or int(r["near"]) < count.BOUT or float(r["after_delay_ms"]) <= LATE: continue
        x, c0 = load(r, sound); t, s, e, noise, near = near_surface.ears(m.sosfilt(m.BAND, x).astype("f4")); T = min((c for c, _ in m.codas(t, s)), key=lambda c: abs(c[0] - c0), default=np.array([1e9]))
        L = stack(e, noise, t, np.flatnonzero(near & (t > c0) & (t < c0 + 61))); f = seabed(L) if L is not None else None; deep = H.get(r["recorder"], "")
        q = dict(recorder=r["recorder"], file=r["file"], at_s=r["at_s"], opening_ms=r["opening_ms"], echo_ms=r["after_delay_ms"], v=r["after_v"], recorder_m=deep, sinking_z=near_surface.follow(t, s, e, noise, near, T, np.asarray).get("down_z", "") if abs(T[0] - c0) < .01 else "")
        if f and deep: q.update(seabed_ms=f[0], seabed_db=round(f[1], 1), second_bounce_ms=round(bounce(f[0], deep)), whale_m=round(depth(f[0], float(r["after_delay_ms"]), deep)))
        W.append(q)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, ["recorder", "file", "at_s", "opening_ms", "echo_ms", "v", "recorder_m", "seabed_ms", "seabed_db", "second_bounce_ms", "whale_m", "sinking_z"], restval="", lineterminator="\n"); w.writeheader(); w.writerows(W)
    print(len(W), "readable calls with an echo later than 300 ms,", sum("seabed_ms" in q for q in W), "with a seabed echo between 9.5 and 13.4 ms")


if __name__ == "__main__":
    main(*sys.argv[1:4])
