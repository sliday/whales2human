"""73 buzz_recency.py, primary panel. Moment: B's first depth of the minute that starts at t. Known: that
depth, B's earlier minutes, and A's minutes that ended at least 60 s before t."""
import contextlib, importlib.util, io
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("br", f"{repo}/experiments/buzz_recency.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    with contextlib.redirect_stdout(io.StringIO()): rec = m.load(Path(data) / "Supplementary_data.Rdata")
    return dict(m=m, rec=rec)


def sample(m, rec):
    with contextlib.redirect_stdout(io.StringIO()): return m.sample(rec)


def forecasts(T):
    return [dict(id=f"{g}:{b}:{t}", t=t, g=g, b=b) for g, b, t, _ in sample(T["m"], T["rec"])[0]]


def inputs(T, f):
    m, old = T["m"], T["m"].PAIRS; pair = old[f["g"]]; rec = {}
    for n in pair:      # 30 minutes on both sides are enough; the first minute fixes A's clock origin
        r = T["rec"][n]; first = min(r)
        rec[n] = {u: v for u, v in r.items() if abs(u - f["t"]) <= 30 * m.M or u == first}
    m.PAIRS = {f["g"]: pair}
    try: keys, _, X, A, marks = sample(m, rec)
    except ValueError: return None                      # no row at all is built
    finally: m.PAIRS = old
    k = [i for i, q in enumerate(keys) if q[1] == f["b"] and q[2] == f["t"]]
    if not k: return None
    v = [*X[k[0]], *A[k[0]], *marks[k[0]]]
    return {f"x{i}": float(u) for i, u in enumerate(v)}


def edit(T, f, fn):
    """fn changes a minute that is not known yet; keep says which of its fields are."""
    m, t = T["m"], f["t"]; one, two = m.PAIRS[f["g"]]; a = two if f["b"] == one else one; nan = float("nan")
    B, A = {}, {}
    for u, v in T["rec"][f["b"]].items():
        w = v if u + m.M <= t else fn(v)
        if u == t and w: w = (w[0], v[1], *w[2:])       # the depth at the minute's start is known
        elif u == t: w = (nan, v[1], nan, nan, nan, nan)
        if w: B[u] = w
    for u, v in T["rec"][a].items():
        w = v if u + m.M <= t - m.M else fn(v)
        if w: A[u] = w
    return dict(T, rec=dict(T["rec"], **{f["b"]: B, a: A}))


def cut(T, f): return edit(T, f, lambda v: None)
def jolt(T, f): return edit(T, f, lambda v: (1 - v[0], 1.3 * v[1] + 40, v[2] + 5, 1 - v[3], 1 - v[4], 1 - v[5]))


def back(T, f):
    J = jolt(T, f); r = dict(J["rec"][f["b"]]); v = r[f["t"]]; r[f["t"]] = (v[0], v[1] + .5, *v[2:])
    return dict(J, rec=dict(J["rec"], **{f["b"]: r}))


def plant(T, f):
    """B's buzz flag of the minute that starts at the moment (the outcome), as the program reads it."""
    return float(T["rec"][f["b"]][f["t"]][0])
