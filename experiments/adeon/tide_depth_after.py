"""Checks of tide_depth.py made after its score. See theories/current/tide-depth.md.

    python3 tide_depth_after.py tide-depth-development.csv tide-depth-test.csv tide-depth-checked.csv
    python3 tide_depth_after.py table tide-depth-checked.csv NAME=tracks.pkl [...]     tracks of echo_check.py, with the range"""
import csv
import datetime as dt
import pickle
import re
import sys

import numpy as np

import tide_depth as T


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "hours", "depth", "range"])
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                m = re.search(r"\d{8}T\d{6}", k).group()
                h = dt.datetime.strptime(m, "%Y%m%dT%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp() / 3600
                for w in files[k][0]:
                    z = T.hunting(w)
                    if z is not None:
                        o.writerow([name, m, f"{h:.4f}", f"{z:.0f}", f"{np.median(w['r'][w['paired']]):.0f}"])


def near(path, lo, hi, keep=lambda s: True):
    g = {}
    for r in csv.DictReader(open(path)):
        if keep(r["deployment"]) and lo <= float(r["range"]) < hi:
            g.setdefault((r["deployment"], float(r["hours"])), []).append(float(r["depth"]))
    k = sorted(g)
    return np.array([q[1] for q in k]), np.array([np.mean(g[q]) for q in k]), np.array([len(g[q]) for q in k]), np.array([q[0] for q in k])


def strength(d, p, phase):
    b, V = T.fit(*d, period=p, phase=phase)
    return b[0] / np.sqrt(V[0, 0])


if __name__ == "__main__":
    if sys.argv[1] == "table":
        sys.exit(table(sys.argv[2], sys.argv[3:]))
    dev, test = T.load(sys.argv[1]), T.load(sys.argv[2])
    main = strength(test, T.M2, T.PHASE)
    other = []
    for p in np.linspace(9.5, 16, 261):                # every period treated as the tide was: phase from the development season, strength in the test
        if abs(p - T.M2) > 0.35 and abs(p - 12) > 0.2:
            b, _ = T.fit(*dev, period=p, phase=0.0)
            other.append(strength(test, p, np.arctan2(b[1], b[0]) / 2 / np.pi * p))
    print(f"strength {main:.2f}. {len(other)} other periods from 9.5 to 16 h with a phase from the development season: as strong in {np.mean(np.array(other) >= main):.1%}")
    t, z, n, name = test
    o, visit = np.lexsort((t, name)), np.zeros(len(t), int)
    for a, b in zip(o[:-1], o[1:]):                    # a visit: no gap of five days, one recorder
        visit[b] = visit[a] + (name[a] != name[b] or t[b] - t[a] > 120)
    rng, k = np.random.default_rng(0), visit.max() + 1
    draws = [strength((t + rng.uniform(0, T.M2, k)[visit], z, n, name), T.M2, T.PHASE) for _ in range(400)]
    print(f"{k} visits, each moved by a random part of a tide: as strong in {np.mean(np.array(draws) >= main):.1%}")
    left = []
    for q in range(k):
        m = visit != q
        b, V = T.fit(t[m], z[m], n[m], name[m])
        left.append((b[0], b[0] - 1.96 * np.sqrt(V[0, 0]), b[0] + 1.96 * np.sqrt(V[0, 0]), dt.datetime.fromtimestamp(t[~m].min() * 3600, dt.timezone.utc).strftime("%Y-%m-%d"), (~m).sum()))
    for q in sorted(left)[:3]:
        print(f"  without the visit from {q[3]}, {q[4]} recordings: {q[0]:+.0f} m ({q[1]:+.0f} to {q[2]:+.0f})")
    print("echoes checked")
    T.say("test seasons", *near(sys.argv[3], 0, 4000, lambda s: s != "ble384"))
    T.say("development season", *near(sys.argv[3], 0, 4000, lambda s: s == "ble384"))
    for lo, hi in ((0, 1500), (1500, 2500), (2500, 4000)):
        T.say(f"all four recorders, {lo} to {hi} m", *near(sys.argv[3], lo, hi))
