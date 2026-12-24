"""Does a long silence in the click table mean that the tagged whale was at the surface? click_gaps.py CLALL.TXT S06

CLALL.TXT is S429C, S06 holds the prh files. For every gap between listed clicks the depth is read from the tag, once a second.
Prints counts only. Not planned in public, see README.md"""
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHORT, LONG, SHALLOW, AIR, DEEP, CLOCK = 120, 480, 20, 5, 250, 2      # seconds, seconds, then metres


def clicks(path, tags):
    out, h = {t: [] for t in tags}, hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            h.update(line)
            q = line.split()
            t = q[2].strip(b'"').decode() if len(q) > 3 else ""
            if t in out and q[3] != b"NA":
                out[t].append((float(q[1]), float(q[3])))
    assert h.hexdigest() == CLICKS, "another version of clall.txt"
    return {t: np.array(sorted(v)) for t, v in out.items() if v}


def runs(mask):
    return np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0])).reshape(-1, 2)


def main():
    files = {re.search(r"sw\d\d_\d{3}[a-z]", f.name)[0]: f for f in sorted(Path(sys.argv[2]).glob("*prh*.mat"))}
    pins = dict(reversed(x.split()) for x in Path(__file__).with_name("inputs.sha256").read_text().splitlines())
    C, n, speed, left, seen, before, after = clicks(sys.argv[1], files), Counter(), 0, [], [], [], []
    for tag, c in C.items():
        f = files[tag]
        assert hashlib.sha256(f.read_bytes()).hexdigest() == pins[f.name], f
        m = loadmat(f, variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        z = p[np.round(np.arange(int((len(p) - 1) / fs)) * fs).astype(int)]        # one depth a second
        c = c[c[:, 0] < len(z) - 1]
        apart = np.median(np.abs(z[c[:, 0].round().astype(int)] - c[:, 1]))
        if apart > CLOCK:                                                          # another clock, or another scale of depth
            left.append(f"{tag} ({apart:.0f} m)")
            continue
        seen.append(tag)
        t = c[:, 0]
        gap = [(int(a), int(np.ceil(b)), b - a) for a, b in zip(t, t[1:]) if b - a > SHORT]
        for a, b, d in gap:
            top, kind = z[a:b + 1].min(), "long" if d >= LONG else "short"
            n[kind] += 1
            n[kind, "surface"] += top < AIR
            if kind == "short":
                print(f"  {tag}: {d:.0f} s without a click, depth {z[a]:.0f} m before, {z[b]:.0f} m after, {top:.0f} m at the shallowest")
        # from the depth alone: every stay above 20 m between two dives below 250 m, short bobs joined
        dives = [(a, b) for a, b in runs(z >= SHALLOW) if z[a:b].max() > DEEP]
        for (_, a), (b, _) in zip(dives, dives[1:]):
            if a > t[0] and b < t[-1]:
                n["rest"] += 1
                n["rest", "long"] += any(d >= LONG and x < b and y > a for x, y, d in gap)
                n["rest", "clicks"] += ((t > a) & (t < b)).any()
                if not ((t > a) & (t < b)).any():
                    before.append((a - t[t <= a][-1]) / 60)
                    after.append((t[t >= b][0] - b) / 60)
        silent = [(a, b) for a, b in dives if a > t[0] and b < t[-1] and not ((t > a) & (t < b)).any()]
        n["dives"] += sum(a > t[0] and b < t[-1] for a, b in dives)
        n["silent"] += len(silent)
        for a, b in silent:
            print(f"  {tag}: a dive to {z[a:b].max():.0f} m of {(b - a) / 60:.0f} min without a listed click")
        q = median_filter(z, 15)                                                   # without the few seconds of false depth of #1927
        speed = max(speed, np.abs(q[60:] - q[:-60]).max() / 60)
    print(f"{len(seen)} tags on {len({x[:8] for x in seen})} dates. Left out, click depth and tag depth differ: {', '.join(left)}")
    print(f"gaps of {LONG} s or more: {n['long']}, whale above {AIR} m in {n['long', 'surface']}")
    print(f"gaps of {SHORT} to {LONG} s: {n['short']}, whale above {AIR} m in {n['short', 'surface']}")
    print(f"rests above {SHALLOW} m between two dives below {DEEP} m: {n['rest']}, with a gap of {LONG} s or more {n['rest', 'long']}, with a listed click during the rest {n['rest', 'clicks']}")
    print(f"whole dives below {DEEP} m: {n['dives']}, without any listed click {n['silent']}")
    for text, x in (("last click to the surface", before), ("leaving the surface to the first click", after)):
        print(f"{text}: median {np.median(x):.1f} min, middle 90% {np.percentile(x, 5):.1f} to {np.percentile(x, 95):.1f}")
    print(f"fastest climb or descent over a minute: {speed:.2f} m/s")


if __name__ == "__main__":
    main()
