"""Inputs are degrees and tag seconds. The score uses signed circular errors."""
from collections import Counter
from dataclasses import dataclass
import numpy as np
from scipy.io import loadmat
from signal_side import orientation, classify

TARGET = "sw061b"
DATES = ("sw14_106a", "sw14_119a", "sw15_078a", "sw15_085a", "sw15_090b",
         "sw15_097a", "sw15_100b", "sw16_103a", "sw16_115b", "sw16_133a")
FLAGS = {"sw106a": 30655, "sw119a": 33470, "sw078a": 35600, "sw085a": 34260,
         "sw090b": 32485, TARGET: 26830}


def load(root, stem):
    tag = "sw" + stem[5:]
    fields = ["p", "pitch", "roll", "head", "fs"]
    if tag == TARGET:
        fields += ["A", "M", "Aw", "Mw"]
    m = loadmat(root / "S06" / (stem + "prh10.mat"), variable_names=fields, squeeze_me=True)
    assert m["fs"] == 10
    n = min(len(m["p"]), FLAGS.get(tag, 10**8) * 10) - 300
    return {k: m[k][:n] for k in fields if k != "fs"}


def wrap(x):
    return (x + 180) % 360 - 180


def heading(m, i):
    if i < 9 or i >= len(m["head"]):
        return np.nan
    a = np.exp(1j*m["head"][i-9:i+1]).mean()
    return np.angle(a, deg=True) if abs(a) >= .90 else np.nan


def history(m, i):
    if i < 109 or i+10 >= len(m["p"]):
        return None
    pitch = np.degrees(m["pitch"][[i, i+10]])
    if np.max(abs(pitch)) >= 60:
        return None
    r = m["roll"][i+10]
    old, d = m["p"][[i-50, i+10]]
    v, w, x, y, z = (heading(m, i+j) for j in (-100, -50, -20, 0, 10))
    turns = wrap(np.array([w-v, y-w, y-x, z-y]))
    feat = np.r_[turns, abs(turns), pitch[1], pitch[1]-pitch[0], np.sin(r),
                 np.cos(r), np.log1p(max(0., d)), d-old, turns[1]*turns[3]]
    if not (np.all(np.isfinite(feat)) and np.isfinite(d)):
        return None
    return feat, z


@dataclass
class Trial:
    row: object
    x: np.ndarray
    y: float
    side: int
    clicks: int


def collect(rows, m, read=None, shift=0, body=False, guard=1.5,
            distinct=False, spacing=60):
    counts = Counter()
    trials = []
    last = -10**9
    wear = [a for a in rows if a.wearer]
    for a in sorted(rows, key=lambda a:(a.tick,a.line)):
        if a.wearer:
            continue
        counts["starts"] += 1
        i = a.tick + shift
        p = history(m, i)
        if p is None:
            counts["motion"] += 1
            continue
        s, n = 0, 0
        if read:
            issue = a.tick + 10
            reason, d, n = read(a, issue)
            if reason != "ok":
                counts[reason] += 1
                continue
            h, k = orientation(m, i)
            reason, s = classify(d, h, h[1] if body else k, guard)
            if not s:
                counts[reason] += 1
                continue
            if distinct and not any(
                    b.rec == a.rec and abs(b.time-a.time) <= 1.0 and b.time <= issue/10
                    and (dd := read(b, issue)[1]) is not None and abs(d-dd) > 4
                    for b in wear):
                counts["unverified_pair"] += 1
                continue
        if i-last < spacing:
            counts["spacing"] += 1
            continue
        last = i
        x, past = p
        y = wrap(heading(m, i+60) - past)
        if not np.isfinite(y):
            counts["later"] += 1
            continue
        trials.append(Trial(a, x, y, s, n))
        counts["retained"] += 1
    assert sum(counts.values()) == counts["starts"] * 2
    return trials, dict(counts)


def fit(train):
    x = np.stack([a.x for a in train])
    y = np.array([a.y for a in train])
    mean, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1.
    z = (x-mean)/sd
    w = np.linalg.solve(z.T @ z + 10*np.eye(z.shape[1]), z.T @ (y-y.mean()))
    return lambda other: np.clip((np.stack([a.x for a in other])-mean)/sd @ w
                                 + y.mean(), -45., 45.)


def correction(p, s):
    return 5. * s * (p*s <= -3.)


def reversal(p):
    return -2.5*np.sign(p)*(abs(p) >= 3.)


def loss(y, pred):
    return wrap(y-pred)**2


def forecasts(h, p, s, n, displaced):
    a = correction(p, s)
    return dict(straight=0*h, momentum=p, history=h, automatic=h+reversal(p),
                always=h+5*s, mirror=h+correction(p, -s),
                shifted=h+correction(p, displaced), conditional=h+a,
                dense=h+a*(n >= 5), sparse=h+a*(n < 5))
