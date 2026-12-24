"""The tag without a whale, and whales that glide. See plan-2.md.

Usage: python3 -I experiments/sleeping-heart/offwhale.py S06_DIR clall.txt --count | --real
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
SLEEP = {**s.SEEN, **s.HELD}


def runs(ok):
    e = np.diff(np.r_[0, ok.astype(int), 0])
    return list(zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1)))


def final_rise(p, A, fs):
    """Start and end in s of the last slow rise of 500 s or more, if the tag hangs still in it."""
    z = p[::int(fs)]
    v = (pd.Series(z).diff(60) / 60).values
    long = [(a, b) for a, b in runs((v > -.5) & (v < -.08) & (z > 5)) if b - a > 500]
    if not long:
        return None
    a, b = long[-1]
    return (a, b) if A[int((a + 60) * fs):int(b * fs)].std(0).max() < .03 else None


def glides(p, A, fs, clicks, stop):
    lo = sg.sosfiltfilt(sg.butter(2, [.08, .6], "band", fs=fs, output="sos"), A, axis=0)
    sway = np.sqrt(pd.Series((lo ** 2).sum(1)).rolling(int(10 * fs), center=True).mean().values)
    quiet = np.ones(len(p), bool)
    for t in clicks:
        quiet[max(0, int((t - 1) * fs)):int((t + 1) * fs)] = False
    out = []
    for a, b in runs((sway < .02) & (p > 5) & quiet):
        if b - a >= 120 * fs and b < stop * fs and np.median(p[a:b]) > 50 and abs(p[b - 1] - p[a]) / ((b - a) / fs) > .5:
            out.append((a, b))
    return out


def main():
    folder, rng = pathlib.Path(sys.argv[1]), np.random.default_rng(2)
    d = pd.read_csv(sys.argv[2], sep=" ", usecols=["sss", "tag"], index_col=None)
    off, glide, shapes, asleep, ask = [], [], {}, {}, "--real" in sys.argv
    for path in sorted(folder.glob("sw*prh*.mat")):
        tag = re.match(r"(sw\d\d_\d+[a-d])", path.name)[1]
        clicks = d.sss[d.tag == tag].values
        fs, A, p = s.load(folder, tag)
        if tag in SLEEP and ask:
            beats = []
            for a, n in SLEEP[tag]:
                hp = s.band(A[int((a + 60) * fs):int((a + n - 60) * fs)], fs)
                e = s.envelope(hp, fs)
                h, t = s.beat(e, fs)
                beats.append((h, 60 / t))
                w = s.shape(hp, e, fs, t)
                if w:
                    shapes.setdefault(tag, []).append(w[0])
            asleep[tag] = np.median(beats, 0)
        rise = final_rise(p, A, fs)
        found = glides(p, A, fs, clicks, rise[0] if rise else len(p) / fs) if len(clicks) else []
        if not ask:
            print(tag, "off the whale", f"{rise[1] - rise[0]} s" if rise else "no", "| glides", [round((b - a) / fs) for a, b in found])
            continue
        if rise:
            for a in np.arange(rise[0] + 120, rise[1] - 240, 240):
                e = s.envelope(s.band(A[int(a * fs):int((a + 240) * fs)], fs), fs)
                h, t = s.beat(e, fs)
                off.append((tag, h, 60 / t, h > np.sort([s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100)])[-1]))
        for a, b in found:
            hp = s.band(A[a:b], fs)
            e = s.envelope(hp, fs)
            h, t = s.beat(e, fs)
            w = s.shape(hp, e, fs, t)
            glide.append((tag, a / fs, (b - a) / fs, np.median(p[a:b]), (p[b - 1] - p[a]) / ((b - a) / fs), h, 60 / t, h > np.sort([s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100)])[-1], w[0] if w else None))
    if not ask:
        return
    o = pd.DataFrame(off, columns=["tag", "height", "rate", "beat"])
    print(f"A. off the whale: tags {o.tag.nunique()}, windows {len(o)}, with a beat {o.beat.sum()} ({100 * o.beat.mean():.0f}%), median height {o.height.median():.2f}")
    for tag, q in o.groupby("tag"):
        if tag in asleep:
            H, R = asleep[tag]
            print(f"   {tag}: asleep height {H:.2f} at {R:.1f} a minute; off the whale heights {' '.join(f'{x:.2f}' for x in q.height)}, at the rate asleep and half as high {((np.abs(q.rate / R - 1) < .1) & (q.height >= H / 2) & q.beat).sum()} of {len(q)}")
    b = o[o.beat]
    if len(b):
        print("   beats found off the whale, a minute:", ", ".join(f"{t[2:]} {r:.1f} ({h:.2f})" for t, r, h in zip(b.tag, b.rate, b.height)))
    g = pd.DataFrame(glide, columns=["tag", "at", "length", "depth", "speed", "height", "rate", "beat", "push"])
    print(f"B. glides {len(g)} on {g.tag.nunique()} tags, with a beat {g.beat.sum()} ({100 * g.beat.mean():.0f}%)")
    for r in g.itertuples():
        print(f"   {r.tag} at {r.at:6.0f} s, {r.length:4.0f} s, {r.depth:4.0f} m, {r.speed:+.1f} m/s: {r.rate:5.1f} a minute, height {r.height:.2f}{' beat' if r.beat else ''}" + (f", asleep {asleep[r.tag][1]:.1f}" if r.tag in asleep else ""))
    k = g[g.tag.isin(shapes) & g.beat & g.push.notna()]
    if len(k) and k.tag.nunique() > 1:
        tags = sorted(shapes)
        like = np.array([[np.mean([s.alike(x, y) for y in shapes[t]]) for t in tags] for x in k.push])
        own = np.array([tags.index(t) for t in k.tag])
        real = like[np.arange(len(k)), own].mean()
        used = sorted(set(own))
        null = []
        for _ in range(5000):
            to = dict(zip(used, rng.permutation(len(tags))[:len(used)]))
            null.append(like[np.arange(len(k)), [to[i] for i in own]].mean())
        print(f"   push in {len(k)} glides against the push of the same tag asleep r {real:.2f}, of other tags {np.mean(null):.2f}, one-sided p {(1 + np.sum(np.array(null) >= real)) / 5001:.4f}")


if __name__ == "__main__":
    main()
