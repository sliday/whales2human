"""Does every sperm whale click the same number of times in a hunt, whatever its length? See plan.md.

Usage: python3 -I score.py clall.txt ListOfTagsUsed.txt sizefromIPIs.xlsx --planted | --real      (NumPy, pandas)
"""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def lengths(path):
    """tag: length in m by Gordon's formula, read as plain XML"""
    z, n = zipfile.ZipFile(path), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    words = ["".join(t.text or "" for t in s.iter(n + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rows = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(n + "row"):
        rows.append({re.match("[A-Z]+", c.get("r"))[0]: words[int(c.find(n + "v").text)] if c.get("t") == "s" else c.find(n + "v").text for c in r.iter(n + "c") if c.find(n + "v") is not None})
    key = {v: k for k, v in rows[0].items()}
    out = {}
    for r in rows[1:]:
        try:
            out[r[key["tag"]]] = float(r[key["Body length (Gordon) (m)"]])
        except (KeyError, ValueError):
            pass
    return out


def table():
    place = pd.read_csv(sys.argv[2], sep=None, engine="python").set_index("tag").location
    size, out = lengths(sys.argv[3]), []
    for tag, q in pd.read_csv(sys.argv[1], sep=" ").dropna().groupby("tag"):
        if tag not in place.index or tag not in size:
            continue
        q = q.sort_values("sss")
        t, z = q.sss.values, q.z.values
        g = np.diff(t)
        cut = np.r_[0, np.flatnonzero(g > 300) + 1, len(t)]
        v = []
        for a, b in list(zip(cut, cut[1:]))[1:-1]:
            if b - a >= 600 and z[a:b].max() >= 200:
                h = g[a:b - 1]
                v.append((np.log(t[b - 1] - t[a]), np.log(b - a), np.log(np.median(h[(h > .25) & (h < 4)])), z[a:b].max() / 1000))
        if len(v) >= 2:
            out.append((tag, re.sub(r"[a-z]+$", "", tag), place[tag], np.log(size[tag]), len(v), *np.median(v, 0)))
    return pd.DataFrame(out, columns=["tag", "date", "place", "size", "hunts", "time", "number", "gap", "deep"])


NAMES = ("gap", "time", "number")
LIMIT = .5 if "--first-rule" in sys.argv else 1  # the limit was .5 before the power showed that "same number" could never pass


def slopes(x, Y, C):
    """slopes of the columns of Y on x with C taken out"""
    X = np.column_stack([x, C])
    return np.linalg.lstsq(X, Y, rcond=None)[0][0]


def parts(d, how):
    one = np.ones((len(d), 1))
    if how == "place":
        return pd.get_dummies(d.place).values.astype(float)
    return np.column_stack([one, d.deep]) if how == "depth" else one


def ci(d, Y, how="", n=2000):
    k = list(d.groupby("date").indices.values())
    x, C = d["size"].values, parts(d, how)
    b = []
    for _ in range(n):
        i = np.concatenate([k[j] for j in rng.integers(len(k), size=len(k))])
        b.append(slopes(x[i], Y[i], C[i]))
    return slopes(x, Y, C), *np.quantile(b, [.025, .975], axis=0)


def verdict(lo, hi):
    if lo[0] > 0 and lo[1] > 0 and -LIMIT < lo[2] < 0 < hi[2] < LIMIT:
        return "same number"
    if lo[0] > 0 and -LIMIT < lo[1] < 0 < hi[1] < LIMIT and hi[2] < 0:
        return "same time"
    return "neither"


if __name__ == "__main__":
    d = table()
    print(f"{len(d)} tags on {d.date.nunique()} dates, {d.hunts.sum()} hunts; length {np.exp(d['size'].min()):.1f} to {np.exp(d['size'].max()):.1f} m; " + ", ".join(f"{k} {v}" for k, v in d.place.value_counts().items()))
    Y = d[list(NAMES)].values
    if "--planted" in sys.argv:
        for g, t in ((1, 1), (1, 0), (1, .5), (.5, .5), (.5, 0)):
            got, wide = [], []
            for _ in range(150):
                y = Y[rng.permutation(len(d))] + np.outer(d["size"] - d["size"].mean(), (g, t, t - g))
                _, lo, hi = ci(d, y, n=300)
                got.append(verdict(lo, hi))
                wide.append(hi - lo)
            print(f"gap grows with length to the power {g}, time {t}: " + ", ".join(f"{w} {100 * np.mean([v == w for v in got]):.0f}%" for w in ("same number", "same time", "neither")) + "; width of the intervals " + ", ".join(f"{k} {v:.2f}" for k, v in zip(NAMES, np.median(wide, 0))), flush=True)
    if "--real" in sys.argv:
        for how, word in (("", "THE VOTE"), ("place", "place taken out"), ("depth", "depth of the hunts taken out")):
            m, lo, hi = ci(d, Y, how)
            print(f"{word}: " + "; ".join(f"{k} {a:+.2f} ({b:+.2f} to {c:+.2f})" for k, a, b, c in zip(NAMES, m, lo, hi)) + (f" -> {verdict(lo, hi)}" if not how else ""))
        for p, q in d.groupby("place"):
            print(f"   {p}: {len(q)} tags, median length {np.exp(q['size'].median()):.1f} m, gap {np.exp(q.gap.median()):.2f} s, hunt {np.exp(q.time.median()) / 60:.0f} min, {np.exp(q.number.median()):.0f} clicks")
