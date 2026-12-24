"""T-135 type switch (experiments/type_switch.py), primary panel: 298 development cases, count type, 0.5 s margin.
Moment: the start of B's next coda X_B, only codas that ended at least 0.5 s earlier are used (type-switch-plan.md:19-20)."""
import copy, importlib.util
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("ts", Path(repo, "experiments/type_switch.py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    disputed, _ = m.disputed_rows(data)
    return dict(m=m, dis=disputed, recs=m.s01(data, {t: ("dev", d) for t, d in m.DEV.items()}))


def forecasts(T):
    ops, _ = T["m"].opportunities({k: list(v) for k, v in T["recs"].items()}, False, 0.5, T["dis"])
    st = {c.row: c.start for v in T["recs"].values() for c in v}
    return [dict(id=o["rows"][2], t=st[o["rows"][2]], key=(o["group"], o["date"], o["rec"])) for o in ops]


def inputs(T, f):
    ops, _ = T["m"].opportunities({f["key"]: list(T["recs"][f["key"]])}, False, 0.5, T["dis"])
    o = next((o for o in ops if o["rows"][2] == f["id"]), None)
    return None if o is None else dict(zip(T["m"].FEATURES, o["f"]), cue=o["cue"])


def known(T, f, limit, later, own):
    """Codas that ended by `limit` stay whole. A coda begun before the moment but not ended by `limit` keeps the
    clicks up to the moment and an open end. X_B becomes `own`, codas that start later go through `later`."""
    out = []
    for c in T["recs"][f["key"]]:
        if c.row == f["id"]: c = own(c)
        elif c.start >= f["t"]: c = later(c)
        elif c.end > limit:
            c = copy.copy(c); g, s = [], c.start
            for x in c.gaps:
                s += x
                if s > f["t"]: break
                g.append(x)
            c.gaps, c.n, c.end = g, len(g) + 1, float("inf"); c.ok = False
        if c is not None: out.append(c)
    return dict(T, recs={**T["recs"], f["key"]: out})


def shape(T, c, n):
    return T["m"].Coda(c.row, c.role, c.start, [0.3] * (n - 1))


def cut(T, f):      # X_B: its first click only, so the program finds it ineligible and the row vanishes
    return known(T, f, f["t"] - 0.5, lambda c: None, lambda c: shape(T, c, 1))


def jolt(T, f):     # X_B and every later coda stay but with another click count and other gaps
    other = lambda c: shape(T, c, c.n + 1 if c.n < 12 else 5)
    return known(T, f, f["t"] - 0.5, other, other)


def back(T, f):     # the last coda that ended by the margin (the cue C_A) goes as well
    J = jolt(T, f); L = J["recs"][f["key"]]
    last = max((c for c in L if c.end <= f["t"] - 0.5), key=lambda c: (c.end, c.row))
    return dict(J, recs={**J["recs"], f["key"]: [c for c in L if c is not last]})


def plant(T, f):    # the type of X_B, known only when it is over, by the program's ctype()
    return T["m"].ctype(next(c for c in T["recs"][f["key"]] if c.row == f["id"]), False)
