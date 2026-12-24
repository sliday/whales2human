"""Second count for one sample of score.py: own reader, own windows, own ridge and own pair sums.

  check.py ZIP [SAMPLE]

It takes from score.py only which calls each listener heard in the sample (start and end times, exchanges).
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.dom import minidom

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

path, s = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0
z = zipfile.ZipFile(path)
STEP = .01


def items(name, tag):
    return minidom.parseString(z.read(name)).getElementsByTagName(tag)


def grids(m, w):
    """Five measures on a grid of 0.01 s."""
    g = np.zeros((5, 800000), bool)
    for name, tag in ((f"headGesture/{m}.{w}.head.xml", "head"), (f"movement/{m}.{w}.movement.xml", "movement")):
        for e in items(name, tag):
            k, a, b = e.getAttribute("type"), e.getAttribute("starttime"), e.getAttribute("endtime")
            if not a or not b or k in ("off_camera", "sit"):
                continue
            row = (0 if k == "concord_signal" else 2 if k == "no_comm_head" else 1) if tag == "head" else 3 if k == "take_notes" else 4
            g[row, round(float(a) / STEP):round(float(b) / STEP)] = True
    return np.concatenate([np.zeros((5, 1)), np.cumsum(g, 1)], 1)


def speech(m, w):
    act = {}
    for d in items(f"dialogueActs/{m}.{w}.dialog-act.xml", "dact"):
        kind = [int(re.search(r"da_(\d+)", p.getAttribute("href"))[1]) for p in d.getElementsByTagName("nite:pointer") if "da-types" in p.getAttribute("href")]
        for c in d.getElementsByTagName("nite:child"):
            n = [int(v) for v in re.findall(r"words(\d+)", c.getAttribute("href"))]
            for i in range(n[0], n[-1] + 1):
                act[i] = score.ACTS[kind[0]] if kind else 1
    words = []
    for e in items(f"words/{m}.{w}.words.xml", "w"):
        text = "".join(c.data for c in e.childNodes)
        if e.getAttribute("punc") != "true" and e.getAttribute("starttime") and e.getAttribute("endtime") and re.search(r"\w", text):
            words.append((float(e.getAttribute("starttime")), float(e.getAttribute("endtime")), act.get(int(re.search(r"\d+$", e.getAttribute("nite:id"))[0]), 1)))
    words.sort()
    out = [[*words[0][:2], 1, words[0][2]]]
    for a, b, k in words[1:]:
        if a - out[-1][1] >= .5:
            out.append([a, b, 1, k])
        else:
            out[-1] = [out[-1][0], max(b, out[-1][1]), out[-1][2] + 1, k]
    return np.array(out)


score.load(path)
where = {id(q): k for k, q in score.P.items()}
sample = score.draw(np.random.default_rng([score.SEED, s, 0]))
rows = []
for d in sample:
    m, w = where[id(d["q"])]
    g, own = grids(m, w), speech(m, w)
    rest = np.concatenate([speech(m, o) for o in "ABCDE" if o != w and f"words/{m}.{o}.words.xml" in z.namelist()])
    for r in d["rows"]:
        t0 = d["heard"][r[0], 0]
        for start, end in d["heard"][r, :2]:
            call = rest[np.argmin(abs(rest[:, 0] - start) + abs(rest[:, 1] - end))]
            pair = []
            for u in (call[1], call[0] - 5):
                def part(a, b):
                    i, j = round((u + a) / STEP), round((u + b) / STEP)
                    return (g[:, j] - g[:, i]) / (j - i)
                n = [np.log1p(((v[:, 1] >= u - 60) & (v[:, 1] < u)).sum()) for v in (own, rest)]
                pair.append((part(0, 5) - part(-3, 0), np.r_[part(-3, 0), part(-5, 0), part(-10, -5), n, np.log1p(max(u - t0, 0)), np.log1p(max(u, 0))]))
            rows.append((d["who"], f"{m}{w}{t0}", *call, pair))
who, ex = (np.array([r[i] for r in rows]) for i in (0, 1))
call = np.array([r[2:6] for r in rows])
left = []
for v in (0, 1):
    y, x = np.array([r[6][v][0] for r in rows]), np.array([r[6][v][1] for r in rows])
    e = np.zeros_like(y)
    for q in set(who):
        tr = who != q
        w = 1 / np.array([(who == p).sum() for p in who[tr]])
        c = np.average(x[tr], axis=0, weights=w)
        sd = np.sqrt(np.average((x[tr] - c) ** 2, axis=0, weights=w))
        sd[sd < 1e-9] = np.inf                                                     # never varies: no part in the forecast
        X = np.column_stack([np.ones(tr.sum()), (x[tr] - c) / sd]) * np.sqrt(w)[:, None]
        X = np.vstack([X, np.eye(20)[1:]])                                         # ridge penalty of one as extra rows
        b = np.linalg.lstsq(X, np.vstack([y[tr] * np.sqrt(w)[:, None], np.zeros((19, 5))]), rcond=None)[0]
        off = y[tr] - np.column_stack([np.ones(tr.sum()), (x[tr] - c) / sd]) @ b
        e[~tr] = np.clip((y[~tr] - np.column_stack([np.ones((~tr).sum()), (x[~tr] - c) / sd]) @ b) / (np.sqrt(np.average(off ** 2, axis=0, weights=w)) + 1e-9), -4, 4)
    for q in set(ex):
        k = np.flatnonzero(ex == q)
        A = np.column_stack([np.ones(len(k)), call[k, 0] - call[k, 0].mean()])
        e[k] -= A @ np.linalg.lstsq(A, e[k], rcond=None)[0]
    left.append(e)
worst = 0
form = np.column_stack([np.log(np.maximum(call[:, 1] - call[:, 0], .05)), np.log(call[:, 2])])
for how in ("kind", "form"):
    L = (call[:, 3][:, None] == call[:, 3]).astype(float) if how == "kind" else np.exp(-((form[:, None] - form) ** 2).sum(2) / .125)
    for q in set(ex):
        L[ex == q] -= L[ex == q].mean(0)
    for q in set(ex):
        L[:, ex == q] -= L[:, ex == q].mean(1)[:, None]
    n = np.array([(who == p).sum() for p in who])
    L *= (who[:, None] != who) / np.sqrt(n[:, None] * n)
    mine = [(e * (L @ e)).sum(0) for e in left]
    t = score.table(sample)
    if how == "kind":
        marks, score.whale.SCALE = 100 * np.eye(6)[t["call"][:, 3].astype(int)], .1
    else:
        marks, score.whale.SCALE = np.log(np.column_stack([np.maximum(t["call"][:, 1] - t["call"][:, 0], .05), t["call"][:, 2]])), .25
    c = score.whale.Codas(t["date"], t["who"], t["ex"], marks, t["call"][:, 0], None)
    e = [score.whale.steady(score.left_over(t[v + "y"], t[v + "x"], c.whale), c) for v in ("after", "before")]
    theirs = [score.SLOW[1](score.SLOW[0](c), v, np.arange(len(v))[:, None])[0] for v in e]
    print(f"sample {s}, {how}, {len(rows)} calls: sum over pairs for the five measures")
    for name, a, b in zip(("after", "before"), mine, theirs):
        worst = max(worst, abs(a - b).max())
        print(f"  {name:7} check", *(f"{v:8.3f}" for v in a), "  score", *(f"{v:8.3f}" for v in b))
print(f"sample {s}: largest difference {worst:.4f}")
