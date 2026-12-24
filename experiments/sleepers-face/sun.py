"""Named in the plan without a vote: angle to the sun, turning. Usage: sun.py S06_DIR S19A.csv"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
on = pd.read_csv(sys.argv[2]).groupby("Tag").TagOnTime.first()
LAT, LON, DECLINATION = np.radians(15.3), -61.5, -15.  # Dominica, magnetic north lies about 15 degrees west of true north
sun, turn = [], []
for tag, rests in s.RESTS.items():
    z, key = s.back(sys.argv[1], tag), "sw" + tag[5:]
    h, m, sec = map(int, on[key].split(":"))
    day = int(tag[5:8])
    for a, d in rests:
        v = z[a + 60:a + d - 60]
        turn.append(abs(np.degrees(np.unwrap(np.angle(v[::10]))[-1] - np.unwrap(np.angle(v[::10]))[0])) / (len(v) / 600))
        clock = h + m / 60 + sec / 3600 + (a + d / 2) / 3600  # local time, UTC - 4
        b = 2 * np.pi * (day - 81) / 364
        solar = clock + (LON + 60) / 15 + (9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)) / 60
        dec, hour = np.radians(23.45) * np.sin(2 * np.pi * (284 + day) / 365), np.radians(15 * (solar - 12))
        high = np.arcsin(np.sin(LAT) * np.sin(dec) + np.cos(LAT) * np.cos(dec) * np.cos(hour))
        az = np.arctan2(-np.sin(hour) * np.cos(dec), np.cos(LAT) * np.sin(dec) - np.sin(LAT) * np.cos(dec) * np.cos(hour))
        if np.degrees(high) > 5:
            sun.append((tag, np.exp(1j * (np.angle(v.mean()) + np.radians(DECLINATION) - az)), clock))
one = np.array([s.unit(np.sum([x for t, x, _ in sun if t == tag])) for tag in s.RESTS if any(t == tag for t, _, _ in sun)])
print(f"rests by day {len(sun)} on {len(one)} tags: back against the sun, one way {abs(one.mean()):.2f} at {np.degrees(np.angle(one.mean())) % 360:.0f} degrees, one axis {abs((one ** 2).mean()):.2f}, p {np.mean(s.chance(len(one)) >= s.compass(one)):.3f}")
print(f"net turn: median {np.median(turn):.0f} degrees in 10 minutes, quartiles {np.quantile(turn, .25):.0f} and {np.quantile(turn, .75):.0f}; local times of rests {min(c for *_, c in sun):.1f} to {max(c for *_, c in sun):.1f} h")
