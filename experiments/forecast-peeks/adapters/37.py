"""return_clock.py (T-02). One forecast per quarter-second tick. S04 (two of the three transfer
dates) is not held here: this covers the seven development dates and the transfer date 12 April 2016.
Moment: "At each tick while waiting" (return-clock.md:13), ties at the tick known (plan)."""
import contextlib, importlib.util, io, sys, tempfile, types
from collections import defaultdict
from pathlib import Path
import numpy as np

S = 1_000_000_000


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


def load(repo, data):
    sys.modules.setdefault("xlrd", types.ModuleType("xlrd"))     # it only opens the S04 sheets
    s = importlib.util.spec_from_file_location("rc", f"{repo}/experiments/return_clock.py")
    m = importlib.util.module_from_spec(s); sys.modules["rc"] = m; s.loader.exec_module(m)
    keep = tempfile.TemporaryDirectory(); root = Path(keep.name); table = "dswp-2014-2016-retagged-maor-2025.csv"
    (root/"S01").symlink_to(Path(data, "S01").resolve()); (root/table).symlink_to(Path(data, "S19A", table).resolve())
    dev, flagged = quiet(m.records, root, False, True, False)
    # the program's own reader for transfer, with the S04 names taken out of its list
    real = Path.read_text
    def trimmed(self, *a, **k):
        t = real(self, *a, **k)
        return "\n".join(l for l in t.splitlines() if "S04/" not in l) if self.name == "inputs.sha256" else t
    Path.read_text = trimmed
    try: tr, _ = quiet(m.records, root, True, False, False)
    finally: Path.read_text = real
    return dict(m=m, data={**dev, **tr}, flagged=flagged)


def build(T, keys):
    m = T["m"]; m.records = lambda *a: ({k: T["data"][k] for k in keys}, T["flagged"])
    ev, ticks, shifts = quiet(m.trials, None, False)
    return ev, ticks, (m.design(ticks, shifts) if len(ticks) else None)


def forecasts(T):
    out = []
    for key in sorted(T["data"]):
        ev, ticks, _ = build(T, [key])
        for r in ticks:
            e = ev[int(r[0])]
            out.append(dict(id=f"{key[1]}:{e.anchor}:{int(r[1])}", t=int(r[3]), key=key, anchor=e.anchor, k=int(r[1]), start=int(r[2])))
    return out


def inputs(T, f):
    ev, ticks, x = build(T, [f["key"]])
    for r, v in zip(ticks, x if x is not None else []):
        if ev[int(r[0])].anchor == f["anchor"] and int(r[1]) == f["k"]:
            return {f"x{i}": float(a) for i, a in enumerate(v)}
    return None


def known(T, f):
    out = []
    for t, j, focal, ts in T["data"][f["key"]]:
        ts = [c for c in ts if c <= f["t"]]
        if ts: out.append((t, j, focal, ts))
    return out


def with_calls(T, f, calls):
    return dict(T, data={**T["data"], f["key"]: calls})


def cut(T, f):
    return with_calls(T, f, known(T, f))


def target(f):       # the pending return, moved to the last allowed instant
    t = f["start"]+6*S
    return (t, 10**7, True, [t])


def jolt(T, f):
    return with_calls(T, f, known(T, f)+[target(f)])


def back(T, f):      # without the last known mark the clock reads: a B click or an A start
    calls = known(T, f)
    marks = [(c, i, n) for i, (t, j, focal, ts) in enumerate(calls) for n, c in enumerate(ts) if focal or n == 0]
    _, i, n = max(marks)
    t, j, focal, ts = calls[i]
    ts = ts[:n] if focal else []
    return with_calls(T, f, calls[:i]+([(t, j, focal, ts)] if ts else [])+calls[i+1:]+[target(f)])


def plant(T, f):     # seconds from the tick to A's next start, in the list of A starts design() reads
    m = T["m"]; m.records = lambda *a: ({f["key"]: T["data"][f["key"]]}, T["flagged"])
    for _, a, _, _ in quiet(m.trials, None, False)[2]:
        i = int(np.searchsorted(a, f["t"], side="right"))
        if i < len(a): return (int(a[i])-f["t"])/S
    return -1.0
