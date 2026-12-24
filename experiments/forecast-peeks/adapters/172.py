"""172 choice-of-ending/score.py: starts D of role 1; moment = click three of D.
S04, Remote and birth.csv are not held, so only the S19A panels (Early 787, Later 178 of 1,126 starts) are rebuilt.
core["inputs"] runs unchanged up to its S04 step, where a stub stops it and hands over the finished S19A table.
STRICT=1 also ends calls that are still going on at the moment with their last heard click."""
import contextlib, importlib.util, io, os, sys, types
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

class Stop(Exception): pass


def load(repo, data):
    if importlib.util.find_spec("xlrd") is None: sys.modules["xlrd"] = types.ModuleType("xlrd")
    s = importlib.util.spec_from_file_location("cases", f"{repo}/experiments/choice-of-ending/cases.py")
    m = importlib.util.module_from_spec(s); sys.modules["cases"] = m; s.loader.exec_module(m)
    lag = m.run_path(f"{repo}/experiments/intervening-call/run.py")
    core = lag["core"]; G = core["inputs"].__globals__; real = G["run_path"]

    def stop(root): raise Stop
    G["run_path"] = lambda p: {"load_s04": stop} if p.endswith("may_wearer_join.py") else real(p)
    try: core["inputs"](Path(data))
    except Stop as e:
        tb = e.__traceback__
        while "by" not in tb.tb_frame.f_locals: tb = tb.tb_next
        by = tb.tb_frame.f_locals["by"]
    core["inputs"] = lambda root: {"S19A": by["S19A"]}
    with contextlib.redirect_stdout(io.StringIO()): src = lag["sources"](Path(data))
    return dict(m=m, lag=lag, src=src)


def forecasts(T):
    rows, _ = T["m"].make(T["src"], T["lag"])
    by = {r[1]: (k, r) for k, v in T["src"][0]["S19A"].items() for r in v}
    out = []
    for r in rows:
        k, d = by[r.orig]
        out.append(dict(id=r.orig, key=k, panel=r.panel, t0=d[0], t=d[0] + d[2][0] + d[2][1]))
    return out


NAMES = ("log1 log2 logsum absratio sq1 sq2 prod P1_D1 P2_D2 P_ratio P_dur P_n P0 P2 P_share age_P n_own n_other run "
         "has_A age_A A_recent").split()


def inputs(T, f):
    rows, segs = T["m"].make(T["src"], T["lag"])
    for r in rows:
        if r.orig == f["id"]:
            out = dict(zip(NAMES, r.x)); out["P_class"] = r.p; out["A_class"] = segs[r.key][r.a][1] if r.a >= 0 else -1
            return out
    return None


def block(T, f, fn):
    rows = [q for r in T["src"][0]["S19A"][f["key"]] if (q := fn(r)) is not None]
    return dict(T, src=({"S19A": {f["key"]: rows}},) + tuple(T["src"][1:]))


def known(r, f, tail):
    """row r with the clicks after the moment gone; tail: later gaps put after a call that is still going on"""
    t, i, g, role, idn = r
    if t > f["t"]: return None
    end, k = t, 0
    while k < len(g) and end + g[k] <= f["t"]: end += g[k]; k += 1
    if k == len(g) or i == f["id"]: return (t, i, g[:k] + (tail if i == f["id"] else []), role, idn)
    if os.environ.get("STRICT"): return (t, i, g[:k], role, idn)
    # the page grants that this earlier call is valid and unfinished: one click right after the moment (and a third if needed)
    return (t, i, g[:k] + [f["t"] - end + D(".01")] + ([D(".2")] if k == 0 else []) + tail, role, idn)


def cut(T, f): return block(T, f, lambda r: known(r, f, []))


def back(T, f):   # without the latest call that began before D
    past = [r for r in T["src"][0]["S19A"][f["key"]] if (r[0], r[1]) < (f["t0"], f["id"])]
    last = max(past)[1]
    return block(T, f, lambda r: None if r[1] == last else known(r, f, []))


def plant(T, f):   # looks ahead: time to the next call of either role after click three, else what is left of D
    rows = T["src"][0]["S19A"][f["key"]]
    later = [r[0] - f["t"] for r in rows if r[0] > f["t"]]
    return float(min(later)) if later else -float(sum(next(r for r in rows if r[1] == f["id"])[2][2:]))
