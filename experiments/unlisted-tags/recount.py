"""The tags of S429C that are not in its own list of tags used: who they are, and T-1862 and T-1842 with and without them.

Usage: python3 -I recount.py clall.txt ListOfTagsUsed.txt --list | --rest | --weber      (NumPy, pandas)
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

E = pathlib.Path(__file__).resolve().parents[1]
want, C = sys.argv[3], sys.argv[1:3]


def load(path):
    sys.argv = ["score", *C, "--none"]
    spec = importlib.util.spec_from_file_location("score", E / path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


listed = set(pd.read_csv(C[1], sep=None, engine="python").tag)
if want == "--list":
    d = pd.read_csv(C[0], sep=" ")
    n = d.groupby("tag").size()
    out = [t for t in n.index if t not in listed]
    day = lambda t: re.sub(r"[a-z]+$", "", t)
    print(f"{len(n)} tags in the click table, {len(n) - len(out)} of them in the list; not listed {len(out)} tags with {n[out].sum():,} of {n.sum():,} clicks")
    print("   " + ", ".join(out))
    print("   sharing a date with a listed tag: " + ", ".join(t for t in out if any(day(t) == day(u) for u in listed)))
if want == "--rest":
    s = load("breath-ahead/score.py")
    clicks = {t: q.sort_values("sss")[["sss", "z"]].values for t, q in pd.read_csv(C[0], sep=" ").groupby("tag")}
    for word, use in (("all tags", lambda t: True), ("listed tags", lambda t: t in listed), ("tags not listed", lambda t: t not in listed)):
        for end in (4, 6, 8, 9):
            rows = []
            for tag, c in clicks.items():
                if not use(tag):
                    continue
                t, z = c.T
                k = np.flatnonzero(np.diff(t) > 60 * end)
                h = [(t[i], t[j], np.nanmax(z[i:j + 1]), np.nanmedian(z[max(i, j - 4):j + 1]), np.nanmedian(z[i:i + 5])) for i, j in zip(np.r_[0, k + 1], np.r_[k, len(t) - 1]) if j - i > 300]
                rows += [(tag, n, np.log((b[0] - a[1]) / 60), np.log((b[1] - b[0]) / 60), np.log((a[1] - a[0]) / 60), a[2] / 1000, a[3] / 1000, b[4] / 1000, b[2] / 1000) for n, (a, b) in enumerate(zip(h, h[1:])) if n + 1 < len(h) - 1 and 60 * max(8, end) < b[0] - a[1] < 1800]
            d = pd.DataFrame(rows, columns=["tag", "n", "rest", "next", "last", "deep", "up", "down", "nextdeep"])
            d = d[d.groupby("tag").tag.transform("size") >= 4].dropna().reset_index(drop=True)
            d["date"] = [re.sub(r"[a-z]+$", "", t) for t in d.tag]
            v = s.test(d, d.next, 1000)
            print(f"T-1862, {word}, a hunt ends after {end} min of silence: {d.tag.nunique()} tags, {len(d)} rests, slope {v[0]:+.2f} (95% {v[1]:+.2f} to {v[2]:+.2f}), one-sided p {v[3]:.4f}", flush=True)
if want == "--weber":
    s = load("hunt-weber/score.py")
    D = s.load()
    for word, use in (("all tags", lambda t: True), ("listed tags", lambda t: t in listed), ("tags not listed", lambda t: t not in listed)):
        v, a, b, n = s.mean(np.array([s.beta(*r)[0] for t, _, *r in D if use(t)]))
        print(f"T-1842, {word}: slope {v:.2f} (95% {a:.2f} to {b:.2f}), {n} tags", flush=True)
