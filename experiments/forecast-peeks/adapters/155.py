"""155 late-click/score.py. Moment: a click with 21 usual gaps behind it; forecast: is the next gap a pause.
read() is run unchanged on the rows of one tag. The list of places (ListOfTagsUsed.txt, not held here) only
names folds, so an empty one is given. forecasts() hashes all 3.3 million rows as peek.py does and returns
only the first 400 of them in that order, to spare memory; `scored` of peek.py is therefore 400."""
import hashlib, heapq, importlib.util, io, sys, types
from pathlib import Path
import numpy as np, pandas as pd

KEEP = 400


def load(repo, data):
    s = importlib.util.spec_from_file_location("lc", f"{repo}/experiments/late-click/score.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    p = Path(data) / "clall.txt"
    with open(p, "rb") as f: assert hashlib.file_digest(f, "sha256").hexdigest() == m.WANT
    d = pd.read_csv(p, sep=" ", names=["n", "sss", "tag", "z"], header=0, usecols=["sss", "tag", "z"],
                    dtype={"tag": "category", "sss": float, "z": float})   # the first column is a row number
    tabs = {t: q[["sss", "z"]].to_numpy() for t, q in d.groupby("tag", observed=True)}
    T = dict(m=m, tabs=tabs, any=str(Path(m.__file__))); m.hashlib = types.SimpleNamespace(
        file_digest=lambda *a: types.SimpleNamespace(hexdigest=lambda: m.WANT))    # checked above
    return T


def read(T, tag, a):
    """The program's read() on one tag; its local variables are taken when it returns."""
    m = T["m"]; frame = pd.DataFrame(dict(sss=a[:, 0], tag=tag, z=a[:, 1])); got = {}
    m.pd = types.SimpleNamespace(read_csv=lambda f, **k: pd.DataFrame(dict(tag=[], location=[])) if f is None else frame)
    def spy(fr, what, arg):
        if what == "return" and fr.f_code is m.read.__code__: got.update(fr.f_locals)
    sys.setprofile(spy)
    try: out = m.read(T["any"], None)
    finally: sys.setprofile(None)
    return (out[0], got["at"], got["g"], got["t"]) if out else None


def forecasts(T):
    ids, n = [], 0
    for tag, a in T["tabs"].items():
        r = read(T, tag, a)
        if r is None: continue
        n += len(r[1])
        new = [(hashlib.sha256(f"{tag}:{i + 1}".encode()).hexdigest(), tag, int(i + 1), float(r[3][i + 1])) for i in r[1]]
        ids = heapq.nsmallest(KEEP, ids + new)
    print("rows of the primary score:", n, file=sys.stderr)
    return [dict(id=f"{tag}:{i}", t=t, tag=tag, i=i) for _, tag, i, t in ids]


def row(T, f):
    r = read(T, f["tag"], T["tabs"][f["tag"]])
    if r is None: return None
    k = np.flatnonzero(r[3][r[1] + 1] == f["t"])
    return None if not len(k) else (r, k[0])


def inputs(T, f):
    q = row(T, f)
    if q is None: return None
    (d, *_), k = q
    return {f"x{i}": float(v) for i, v in enumerate([*d["base"][k], *d["cue"][k]])}


def edit(T, f, a): return dict(T, tabs={f["tag"]: a})
def known(T, f): a = T["tabs"][f["tag"]]; a = a[np.argsort(a[:, 0], kind="stable")]; return a, a[:, 0] <= f["t"]


def cut(T, f):
    a, k = known(T, f); return edit(T, f, a[k])


def jolt(T, f):
    """The same later gaps in reverse order (turned on until the next one is another gap that the program
    keeps) and later depths changed."""
    a, k = known(T, f); g = np.diff(a[:, 0])[k.sum() - 1:]; new = g[::-1]; z = a[~k, 1][::-1] * 1.3 + 50
    fine = lambda v: v != g[0] and (v >= 3 or .2 <= v <= 2.5)
    j = next((j for j, v in enumerate(new) if fine(v)), None)
    new = np.roll(new, -j) if j is not None else np.r_[1.0 if g[0] >= 3 else 3.5, new[1:]]
    return edit(T, f, np.vstack([a[k], np.c_[f["t"] + np.cumsum(new), z]]))


def back(T, f):
    """Without the click just before the one of the moment."""
    J = jolt(T, f); a = J["tabs"][f["tag"]]; i = np.flatnonzero(a[:, 0] == f["t"])[0]
    return edit(T, f, np.delete(a, i - 1, 0))


def plant(T, f):
    """The next gap (`after` of the program)."""
    q = row(T, f)
    if q is None: return float("nan")
    (_, at, g, _), k = q; return float(g[at[k] + 1])
