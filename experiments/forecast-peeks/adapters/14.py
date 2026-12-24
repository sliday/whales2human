"""14 gate_brier.py. PANEL picks one of its panels: 62 (default, the README's check number),
16-broad, 108, 156, 242, 204. The source table is the S01 CSV; it is cut click by click, written to a
file and read by the program's own readers. Rows of the other dates are blanked to save time
(they are training rows only); row numbers are kept."""
import contextlib, csv, hashlib, io, os, sys, tempfile, types
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

PANEL = os.environ.get("PANEL", "62")
NAME = "S01/sperm-whale-dialogues.csv"
KEEP = tempfile.TemporaryDirectory()
for n in ("soundfile", "xlrd"):          # not installed; used only by panels outside this program
    sys.modules.setdefault(n, types.ModuleType(n))
ns = lambda t: round(float(t) * 10**9)


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return f(*a, **k)


def load(repo, data):
    sys.path.insert(0, f"{repo}/experiments")
    import gate_brier as g, timing_risk as risk, next_click_mark as mark
    with open(Path(data) / NAME, encoding="utf-8-sig", newline="") as s:
        r = csv.DictReader(s); head = r.fieldnames; rows = list(r)
    tab = []
    for q in rows:
        t = [ns(q["TsTo"])]
        for k in range(1, int(q["nClicks"])): t.append(t[-1] + ns(q[f"ICI{k}"]))
        tab.append((q["REC"], q["Whale"], tuple(t)))
    T = dict(g=g, risk=risk, mark=mark, head=head, tab=tab, data=Path(data), tag=None)
    T["root"] = Path(KEEP.name)
    for d in ("S01", "S19A"): (T["root"] / d).mkdir(parents=True, exist_ok=True)
    for f in ("dswp-2014-2016-retagged-maor-2025.csv", "retag.csv"):
        p = T["root"] / "S19A" / f
        if not p.exists(): p.symlink_to((Path(data) / "S19A" / f).resolve())
    return T


def write(T, day):
    """The table as a CSV in the layout of S01; returns its hash. Rows of other dates are blanked."""
    out = io.StringIO(); w = csv.writer(out); w.writerow(T["head"])
    icis = [h for h in T["head"] if h.startswith("ICI")]
    for rec, who, t in T["tab"]:
        if day and rec[2:5] != day or not t: rec, t = "zz000z", (0, 1)
        g = {f"ICI{k+1}": repr((t[k+1] - t[k]) / 1e9) for k in range(len(t) - 1)}
        d = dict(REC=rec, nClicks=len(t), Duration=(t[-1] - t[0]) / 1e9, Whale=who, TsTo=repr(t[0] / 1e9))
        w.writerow([d[h] if h in d else g.get(h, 0) for h in T["head"]])
    b = out.getvalue().encode(); (T["root"] / NAME).write_bytes(b)
    return hashlib.sha256(b).hexdigest()


class Done(Exception): pass


def cases(T, day=None):
    """All rows of the panel, by target row: moment (ns), recording, inputs, and one later value the
    program reads as well (the outcome's own time or gap; for 242 its `coverage`)."""
    g, root = T["g"], T["root"]; h = write(T, day); out = {}
    if PANEL == "62":
        with patch.dict(g.opening.FILES, {NAME: h}):
            for p in g.opening_pairs(root):
                x = [*p.continuous, *p.indicators, p.a.gap <= g.opening.FAST, p.repeat]
                out[p.b.row] = (p.b.t, p.rec, x, p.b.gap)
    elif PANEL == "16-broad":
        with patch.object(g.split, "HASH", h):
            for c in g.splits(root, True):
                out[c.target.row] = (ns(c.cue.fifth), c.cue.rec, [*c.features, c.cue.split], c.target.start - c.cue.fifth)
    elif PANEL == "108":
        keep = []; real = g.entry.select
        def spy(*a):
            r = list(real(*a)); keep.extend(r); return iter(r)
        def stop(*a): raise Done
        with patch.object(g.split, "HASH", h), patch.object(g.entry, "select", spy), patch.object(g.entry, "fit", stop):
            try: list(g.entries(g.split.read_calls(root / NAME)))
            except Done: pass
        for c in keep:
            t = T["full"][c.anchor - 2][2][0]                      # B's later start, always in the past
            out[c.target] = (t + round(c.x[0] * 10**9) - 10**9, c.rec, list(c.x[:8]), T["tab"][c.target - 2][2][0])
    elif PANEL == "156":
        G = T["risk"].parent["read"].__globals__; old = G["SHA"]; G["SHA"] = h
        try: qs = quiet(T["risk"].parent["opportunities"], quiet(T["risk"].parent["read"], root / NAME))
        finally: G["SHA"] = old
        for q in qs:
            out[q.b.row] = ((q.b.start + q.b.gaps[0]) * 1000, q.b.rec, [*q.features(), q.a.gaps[1]], q.b.gaps[1])
    elif PANEL == "242":
        m = T["mark"]
        with patch.object(m, "PINS", {m.S01: h}):
            for c in quiet(lambda: list(m.collect(list(m.inputs(root))))):
                out[c.b.line] = (c.b.t[c.k - 1], c.b.rec, [*c.x, c.k, c.phase, c.pace], c.coverage)
    elif PANEL == "204":
        r = g.region
        with patch.dict(r.HASH, {NAME: h}):
            for c in g.regional_cases(root):
                out[c.target.row] = (c.cue.t[4], c.rec, [*c.x, r.flag(c.cue.g)], c.target.t[0])
    return out


def forecasts(T):
    T["full"] = T["tab"]
    return [dict(id=k, t=t, rec=rec) for k, (t, rec, *_) in cases(T).items()]


def inputs(T, f):
    c = cases(T, f["rec"][2:5]).get(f["id"])
    return None if c is None else {f"x{i}": float(v) for i, v in enumerate(c[2])}


SLACK = 1000    # ns: programs add floats, whole microseconds or nanoseconds


def change(T, f, fn):
    return dict(T, tab=[(r, w, fn(t)) if r[:6] == f["rec"][:6] else (r, w, t) for r, w, t in T["tab"]])


def cut(T, f):
    return change(T, f, lambda t: tuple(u for u in t if u <= f["t"] + SLACK))


WARPS = [lambda d: d * 1.37 + 7e6, lambda d: d * .71 + 4e6, lambda d: d * 1.09 + 3e6, lambda d: d * .93 + 3e6,
         lambda d: d * 1.013 + 1e5, lambda d: d * .987 + 1e5]


def jolt(T, f):
    """Every later click moves (order kept): the first warp with which the row is still built."""
    for w in WARPS:
        J = change(T, f, lambda t: tuple(u if u <= f["t"] + SLACK else f["t"] + round(w(u - f["t"])) for u in t))
        if f["id"] in cases(J, f["rec"][2:5]): return J
    return J


def back(T, f):
    """Without the last coda that began before the moment (not the row of the target itself), later
    clicks jolted. The last single click is no fair control here: most inputs are starts and openings."""
    J = jolt(T, f)
    known = [(t[0], i) for i, (r, w, t) in enumerate(J["tab"])
             if r[:6] == f["rec"][:6] and t and t[0] < f["t"] - SLACK and i != f["id"] - 2]
    last = max(known)[1]
    return dict(J, tab=[(r, w, ()) if i == last else (r, w, t) for i, (r, w, t) in enumerate(J["tab"])])


def plant(T, f):
    """The program's own reading of the time or gap that is being predicted."""
    c = cases(T, f["rec"][2:5]).get(f["id"]); return float("nan") if c is None else float(c[3])
