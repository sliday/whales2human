"""123 subdivision/meter.py (T-1422): when does the fifth click come? Moment: click 4 of the call (subdivision/plan.md:14).

PANEL=timing (default, the primary score) S01 without the seed date, 927 fives on ten dates; the S28V half needs acoustic.xlsx, which we do not hold.
PANEL=role  third gap of the answer B from A, moment B's click 3 (plan.md:18, 78 rows); PANEL=fine  B's fourth gap, moment B's click 4 (fine-plan.md:5, 73 rows)."""
import importlib.util, os, sys, tempfile, types
from dataclasses import replace
from pathlib import Path

PANEL = os.environ.get("PANEL", "timing"); KEEP = tempfile.TemporaryDirectory()
FIT = (0.17085, 0.4795348660117824, 0.9971126814863596)     # results.txt:4, medians learned on S28V 2005-12


def load(repo, data):
    for name in ("openpyxl", "soundfile", "xlrd"):            # only for the workbook and the May audio, not installed
        try: __import__(name)
        except ImportError: sys.modules[name] = types.ModuleType(name)
    s = importlib.util.spec_from_file_location("meter", f"{repo}/experiments/subdivision/meter.py")
    m = importlib.util.module_from_spec(s); sys.modules["meter"] = m; s.loader.exec_module(m)
    root = Path(KEEP.name)
    if not (root / "dialogues.csv").exists(): (root / "dialogues.csv").symlink_to(Path(data, "S01/sperm-whale-dialogues.csv").resolve())
    rows = [c for c in m.dialogues(root)[0] if c.date != m.SEED]
    return dict(m=m, recs={k: v for k, v in m.by(rows, lambda c: c.rec).items()})


def built(T, rows):
    m = T["m"]
    if PANEL == "timing":
        out = {}
        for c in m.select(rows, 5):                            # report() lines 326 and 336
            if m.early(c.g):
                d0, k, mm = FIT; x, h = c.g[2], c.h            # errors() lines 216-219, the estimates only
                out[c.i] = dict(h=h, c=x, **{"h-c": h - x, "repeat": x, "fixed": d0, "k*h": k * h, "m*h-c": mm * h - x})
        return out
    if PANEL == "role":
        return {t["b"]: {k: t[k] for k in ("H", "X", "p", "q", "plus")} for t in m.turns(rows)}
    return {t["b"]: dict(zip(("z", "c", "own", "shared", "plus"), t["est"]), x=t["x"], offset=t["offset"], prior=-1. if t["prior"] is None else t["prior"]) for t in m.fine(rows, FIT[1])}


def forecasts(T):
    clicks = dict(timing=4, role=3, fine=4)[PANEL]; out = []
    for rec, rows in T["recs"].items():
        by = {c.i: c for c in rows}
        out += [dict(id=i, t=by[i].start + sum(by[i].g[:clicks - 1]), rec=rec, i=i, n=clicks) for i in built(T, rows)]
    return out


def inputs(T, f): return built(T, T["recs"][f["rec"]]).get(f["i"])


def known(T, f):
    out = []
    for c in T["recs"][f["rec"]]:
        if c.i == f["i"]: out.append(replace(c, g=c.g[:f["n"] - 1])); continue
        if c.start > f["t"]: continue
        t, k = c.start, 0
        while k < len(c.g) and t + c.g[k] <= f["t"]: t += c.g[k]; k += 1
        out.append(replace(c, g=c.g[:k]))
    return out


def cut(T, f): return dict(T, recs={**T["recs"], f["rec"]: known(T, f)})


def jolt(T, f):                                                # the next click is still there, at another time
    old = next(c for c in T["recs"][f["rec"]] if c.i == f["i"]); d = old.g[f["n"] - 1]
    return dict(T, recs={**T["recs"], f["rec"]: [replace(c, g=c.g + (.37 * d + .123,)) if c.i == f["i"] else c for c in known(T, f)]})


def back(T, f):                                                # the last known click comes 20 ms earlier (without it no row)
    U = jolt(T, f); j = f["n"] - 2
    if PANEL != "timing":                                      # or the last ended call before A is gone
        g = U["recs"][f["rec"]]; b = next(c for c in g if c.i == f["i"]); e = sorted((c for c in g if c.start < b.start), key=lambda c: c.start)
        return dict(U, recs={**U["recs"], f["rec"]: [c for c in g if c is not e[-2]]})
    return dict(U, recs={**U["recs"], f["rec"]: [replace(c, g=c.g[:j] + (c.g[j] - .02,) + c.g[j + 1:]) if c.i == f["i"] else c for c in U["recs"][f["rec"]]]})


def plant(T, f):                                               # looks ahead: the call's own next gap, as errors() line 217 and early() line 80 read g
    c = next(c for c in T["recs"][f["rec"]] if c.i == f["i"])
    return c.g[f["n"] - 1] if len(c.g) >= f["n"] else -1.
