"""unfamiliar_turns.py (T-785 follow-up). Moment: "Wait 400 ms after the last click on B's tag"
(unfamiliar.md:51). codamd.csv is not held: see stand178.py, which gives back all 60 published turns."""
import contextlib, io, sys
from collections import defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from stand178 import module

S = 10**9


def load(repo, data):
    m = module(repo); root = Path(data); R = m.R
    train, real = [], m.baseline
    def keep(a, b): train.append(a); return real(a, b)
    m.baseline = keep
    with contextlib.redirect_stdout(io.StringIO()):
        turns, _, _ = m.forecasts(root)
        m.baseline = real
        raw = dict(R["read"](root, R["CALLS"]))
        names = list(R["read"](root, "codamd.csv"))
        calls, flow = R["load"](root, True)
        credit = {d: R["pairs"](rows, flow[d])[0] for d, rows in calls.items()}
    days = list(dict.fromkeys(t.day for t in turns))
    traces = {t: m.pressure(root, t) for t in {t.tag for t in turns}}
    return dict(m=m, turns=turns, raw=raw, names=names, credit=credit, train=dict(zip(days, train)), traces=traces)


def one(T, f):
    """The loop of forecasts(), lines 171-203, for one cue row."""
    m, R, raw = T["m"], T["m"].R, T["raw"]; d = date.fromisoformat(f["day"])
    rows_d = {i: r for i, r in raw.items() if r["Tag"][2:5] == f["tag"][:3]}
    glob = R["load"].__globals__; old = glob["read"]
    glob["read"] = lambda root, name: iter(T["names"] if name == "codamd.csv" else list(rows_d.items()))
    try: rows = R["load"](None, True)[0][d]
    finally: glob["read"] = old
    library = R["enroll"](T["credit"], [q for q in T["credit"] if 1 <= (d-q).days <= 30])          # 171
    disputed = set()                                                                              # 173
    for a, b in combinations([c for c in rows if c.focal], 2):
        if a.tag != b.tag and len(a.gaps) == len(b.gaps) and R["distance"](a, b) <= m.TOL:
            disputed.update([a.row, b.row])
    seq = m.marks(raw if len(raw) < 1 else rows_d, f["tag"], disputed)                            # 178
    j = next((j for j, c in enumerate(seq) if c.row == f["row"]), None)
    if j is None: return None
    turn = m.opportunity(j, seq, T["traces"][f["tag"]])                                           # 183
    if isinstance(turn, str): return None
    q = next(c for c in rows if c.row == f["row"])
    pool = {k: v for k, v in library.items() if k != raw[f["row"]]["Name"]}                       # 193-194
    vote = 1 if min(abs(q.three-v) for v in pool.values()) <= 50000 else -1                       # 196
    strict = 1 if R["identify"](q.three, pool) != "-" else -1                                     # 197
    return turn, vote, strict


def forecasts(T):
    out = []
    for t in T["turns"]:
        r = T["raw"][t.row]
        end = round(float(r["TsTo"])*S)+sum(round(float(r[f"ICI{v}"] or 0)*S) for v in range(1, int(r["nClicks"])))
        out.append(dict(id=t.row, t=end+4*S//10, day=t.day, tag=t.tag, row=t.row, outcome=t.outcome, logit=float(t.logit), vote=t.vote))
    return out


def inputs(T, f):
    got = one(T, f)
    if got is None: return None
    turn, vote, strict = got
    logit = float(T["m"].baseline(T["train"][f["day"]], [turn])[0])
    d = {f"x{i}": float(v) for i, v in enumerate(turn[0])}
    return dict(d, vote=vote, strict=strict, logit=logit)


def shorten(r, t):
    at, n = round(float(r["TsTo"])*S), 1
    for v in range(1, int(r["nClicks"])):
        at += round(float(r[f"ICI{v}"] or 0)*S)
        if at > t: break
        n += 1
    return r if n == int(r["nClicks"]) else {**r, "nClicks": str(n)}


def cut(T, f):
    raw = {}
    for i, r in T["raw"].items():
        if r["Tag"][2:] == f["tag"]:
            if round(float(r["TsTo"])*S) > f["t"]: continue
            r = shorten(r, f["t"])
        raw[i] = r
    p = T["traces"][f["tag"]][:f["t"]//(S//10)+1]
    return dict(T, raw=raw, traces={**T["traces"], f["tag"]: p})


def with_next(T, f, U):
    r = T["raw"][f["outcome"]]; start = float(r["TsTo"]); t = f["t"]/S; wear = r["Focal"] == "1.0"
    new = {**r, "TsTo": repr(t+(start-t)/2), "nClicks": "2", "ICI1": "0.0123", "Focal": "0.0" if wear else "1.0", "Whale": "2" if wear else "1"}
    p = T["traces"][f["tag"]].astype(float).copy(); p[f["t"]//(S//10)+1:] += 50
    return dict(U, raw={**U["raw"], f["outcome"]: new}, traces={**U["traces"], f["tag"]: p})


def jolt(T, f): return with_next(T, f, cut(T, f))


def back(T, f):      # without the cue's last click
    U = jolt(T, f); r = U["raw"][f["row"]]
    return dict(U, raw={**U["raw"], f["row"]: {**r, "nClicks": str(int(r["nClicks"])-1)}})


def plant(T, f):     # the wearer's depth half a second (five samples) after the moment
    m = T["m"]; real = m.opportunity
    m.opportunity = lambda j, seq, trace: real(j, seq, trace[5:])
    try: got = one(T, f)
    finally: m.opportunity = real
    return float("nan") if got is None else float(got[0][0][12])
