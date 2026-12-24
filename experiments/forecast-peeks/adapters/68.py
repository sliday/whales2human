"""dialogue_unit.py (T-02). Moment: "At half a second after B starts" (dialogue-unit.md:26)."""
import importlib.util, sys
from decimal import Decimal as D
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("du", f"{repo}/experiments/dialogue_unit.py")
    m = importlib.util.module_from_spec(s); sys.modules["du"] = m; s.loader.exec_module(m)
    src = {m.S01: list(m.read(Path(data, "S01/sperm-whale-dialogues.csv"), m.S01)),
           m.S19: [(l, r) for l, r in m.read(Path(data, "retag.csv"), m.S19) if r["REC"][:6] == "sw103a"]}
    m.read = lambda table, digest: iter(table)     # same rows, from memory
    return dict(m=m, src=src)


def built(T, tag=None):
    m = T["m"]; src = T["src"]
    if tag:      # this recording day in full, one row of every other tag (the program asserts them)
        out = {}
        for k, rows in src.items():
            seen = set(); keep = []
            for l, r in rows:
                g = r["REC"][:6]
                if g[:5] == tag[:5] or g not in seen: keep.append((l, r)); seen.add(g)
            out[k] = keep
        src = out
    groups, bad, _ = m.records(src[m.S01], src[m.S19])
    return m.select(groups, bad)[0]


def where(T, tag): return T["m"].S19 if tag == "sw103a" else T["m"].S01


def forecasts(T):
    out = []
    for t in built(T):
        rows = {l: r for l, r in T["src"][where(T, t.tag)] if r["REC"] == t.rec}
        b = rows[t.lines[1]]; c = rows[t.lines[2]]
        out.append(dict(id=f"{t.tag}:{t.lines}", t=D(b["TsTo"])+T["m"].HALF, rec=t.rec, tag=t.tag, lines=t.lines, c=D(c["TsTo"]), crole=int(c["Whale"]),
                        roles=(int(rows[t.lines[0]]["Whale"]), int(b["Whale"]))))
    return out


def inputs(T, f):
    for t in built(T, f["tag"]):
        if t.rec == f["rec"] and t.lines[:2] == f["lines"][:2]:
            return {f"x{i}": float(v) for i, v in enumerate(T["m"].designs([t])["joint"][0])}
    return None


def shorten(r, t):   # the clicks of one row up to t
    r = dict(r); at = D(r["TsTo"]); n = 1
    for i in range(1, int(r["nClicks"])):
        at += D(r[f"ICI{i}"])
        if at > t: break
        n += 1
    r["nClicks"] = str(n); return r


def cut(T, f, strict=False):
    k = where(T, f["tag"])
    rows = [(l, shorten(r, f["t"]) if r["REC"] == f["rec"] else r) for l, r in T["src"][k]
            if r["REC"] != f["rec"] or D(r["TsTo"]) <= f["t"]]
    return dict(T, src={**T["src"], k: rows})


def with_next(T, f):   # some next start of the other of the two roles, elsewhere in the allowed gap
    k = where(T, f["tag"]); rows = T["src"][k]
    model = next(r for l, r in rows if r["REC"] == f["rec"])
    role = f["roles"][0] if f["crole"] == f["roles"][1] else f["roles"][1]
    new = {**model, "nClicks": "2", "ICI1": "0.0123", "TsTo": str(f["t"]+(f["c"]-f["t"])/2), "Whale": str(role)}
    if "Focal" in new: new["Focal"] = "1" if role == 1 else "0"
    return dict(T, src={**T["src"], k: rows+[(f["lines"][2], new)]})


def jolt(T, f): return with_next(cut(T, f), f)


def back(T, f):      # without the last click heard before the decision
    U = cut(T, f); k = where(T, f["tag"])
    last = None
    for l, r in U["src"][k]:
        if r["REC"] == f["rec"]:
            e = D(r["TsTo"])+sum((D(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))), D(0))
            if last is None or e > last[0]: last = (e, l)
    rows = []
    for l, r in U["src"][k]:
        if r["REC"] == f["rec"] and l == last[1]:
            if int(r["nClicks"]) == 1: continue
            r = {**r, "nClicks": str(int(r["nClicks"])-1)}
        rows.append((l, r))
    return with_next(dict(T, src={**U["src"], k: rows}), f)


def plant(T, f):     # both openings read over 1.0 s instead of 0.5 s, as one number (3 x A bin + B bin)
    call = T["m"].Call; real = call.bin
    call.bin = lambda self: sum(len(self.gaps) >= n and sum(self.gaps[:n]) <= D(1) for n in (2, 4))
    try: t = next((t for t in built(T, f["tag"]) if t.rec == f["rec"] and t.lines[:2] == f["lines"][:2]), None)
    finally: call.bin = real
    return -1 if t is None else 3*t.a+t.b
