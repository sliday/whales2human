"""Usage: python3 -I kept.py TRAINS OUT.json [--counts]

Section 5 of the plan: the share of a delayed push that the beat score keeps, over all 98 moves of every encounter. No
noise, no random numbers. Then the same with a made-up whale in place of every A, which clicks every 0.55 s, so nothing
can blur (section 8). --counts prints the counts of pair-minutes and clicks and no share.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt

DELAYS = np.array([0, 0.25, 0.5, 1, 1.5, 2, 3, 4])
MOVES = [m for m in range(-60, 61) if abs(m) >= 12]
VERSIONS = ("filled", "gaps", "complete")
COUNTS = {"filled": (193_453, 4_041_573), "gaps": (193_453, 4_041_573), "complete": (21_720, 446_992)}
N = len(DELAYS)


@njit(cache=True)
def wave(x, a, s, eps):
    """Cosine and sine of A's phase at time s, both 0 if it has none."""
    p = bt.phase(x, a, s, eps)
    return (0.0, 0.0) if np.isnan(p) else (np.cos(p), np.sin(p))


@njit(cache=True)
def push_kept(x, a, t, k, back, c, s, eps):
    """N of section 5 for every delay."""
    out = np.zeros(N)
    for i in range(N):
        cc = sc = cs = ss = 0.0
        for j in range(len(k)):
            now = wave(x, a, t[k[j]] - back - DELAYS[i], eps)
            before = wave(x, a, t[k[j] - 1] - back - DELAYS[i], eps)
            yc, ys = now[0] - before[0], now[1] - before[1]
            cc, sc, cs, ss = cc + c[j] * yc, sc + s[j] * yc, cs + c[j] * ys, ss + s[j] * ys
        out[i] = cc**2 + sc**2 + cs**2 + ss**2
    return out


@njit(cache=True)
def complete(x, a, t, k, back, eps):
    """Has the push a phase at click k and at the click before, at every delay?"""
    for late in DELAYS:
        for at in (k, k - 1):
            if np.isnan(bt.phase(x, a, t[at] - back - late, eps)):
                return False
    return True


@njit(cache=True)
def measure(clicks, filled, ways, t, minutes, hear, move, eps):
    """One row per version and pair-minute: version, clicks, I / u^4, N / u^4 for every delay."""
    out, back = [], bt.BIN * move
    for b in range(len(hear.off) - 1):
        for a in hear.who[hear.off[b] : hear.off[b + 1]]:
            for j in range(minutes.off[b], minutes.off[b + 1]):
                if bt.gap(ways, a, b, minutes.w[j], move) < bt.APART - eps:
                    continue
                k = minutes.k[bt.used(clicks, a, t, minutes, j, move, eps)]
                if len(k) < bt.ENOUGH:
                    continue
                whole = k[np.array([complete(clicks, a, t, i, back, eps) for i in k])]
                for version, x, at in ((0, filled, k), (1, clicks, k), (2, clicks, whole)):
                    if len(at) < bt.ENOUGH:
                        continue
                    c, s = bt.centred(np.array([bt.phase(clicks, a, t[i] - back, eps) for i in at]))
                    row = np.zeros(3 + N)
                    row[0], row[1], row[2] = version, len(at), bt.information(c, s)
                    row[3:] = push_kept(x, a, t, at, back, c, s, eps)
                    row[2:] /= minutes.u[j] ** 4
                    out.append(row)
    table = np.zeros((len(out), 3 + N))
    for i in range(len(out)):
        table[i] = out[i]
    return table


def steady(x):
    """The made-up whale: a click every 0.55 s from each track's first click on, never past its last."""
    t, off = [], [0]
    for lo, hi in zip(x.off[:-1], x.off[1:], strict=True):
        n = int((x.t[hi - 1] - x.t[lo] + bt.EPS) / 0.55) + 1
        t.append(x.t[lo] + 0.55 * np.arange(n))
        off.append(off[-1] + n)
    ok = np.ones(off[-1], bool)
    ok[np.array(off[1:]) - 1] = False
    return bt.Track(np.concatenate(t), np.array(off), ok)


def relative(rows):
    """Kept share at every delay, divided by that at no delay."""
    kept = rows[:, 3:].sum(0) / rows[:, 2].sum()
    return (kept / kept[0]).tolist()


def tables(encounters, made_up=False, moves=MOVES):
    """The rows of measure for each encounter, over all moves."""
    out = []
    for e in encounters:
        x, filled = (steady(e.clicks),) * 2 if made_up else (e.clicks, e.filled)
        rows = [measure(x, filled, e.ways, e.clicks.t, e.minutes, bt.heard(e, m), m, bt.EPS) for m in moves]
        out.append(np.concatenate(rows))
    return out


def summary(by_date):
    """For each version: counts, and the relative kept share pooled, by encounter, without each, without the heaviest 1%."""
    out = {}
    for v, version in enumerate(VERSIONS):
        x = [rows[rows[:, 0] == v] for rows in by_date]
        every = np.concatenate(x)
        light = np.argsort(every[:, 2], kind="stable")[: len(every) - len(every) // 100]
        out[version] = {
            "pair_minutes": len(every),
            "clicks": int(every[:, 1].sum()),
            "pooled": relative(every),
            "by_encounter": {d: relative(y) for d, y in zip(bt.DATES, x, strict=True)},
            "without": {d: relative(np.concatenate(x[:i] + x[i + 1 :])) for i, d in enumerate(bt.DATES)},
            "without_heaviest_1_percent": relative(every[light]),
        }
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trains", type=Path)
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--counts", action="store_true")
    args = ap.parse_args()
    encounters = bt.load(args.trains)
    found = summary(tables(encounters))
    for version, want in COUNTS.items():
        got = found[version]["pair_minutes"], found[version]["clicks"]
        print(f"{version}: {got[0]} pair-minutes, {got[1]} clicks, {'as' if got == want else 'NOT as'} the plan says")
    if args.counts:
        return
    out = {"delays": DELAYS.tolist(), "recorded": found, "made_up_whale": summary(tables(encounters, True))}
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    for name in ("recorded", "made_up_whale"):
        for version in VERSIONS:
            print(name, version, " ".join(f"{x:.3f}" for x in out[name][version]["pooled"]))


if __name__ == "__main__":
    main()
