"""51 caller_acceleration.py: 204 development cue codas; moment e4 = last click of the cue coda."""
import csv, importlib.util


def load(repo, data):
    s = importlib.util.spec_from_file_location("ca", f"{repo}/experiments/caller_acceleration.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    p = f"{data}/S01/sperm-whale-dialogues.csv"; assert m.sha256(p) == m.S01_SHA
    ici = {}
    with open(p, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            n = int(float(r["nClicks"])); ici[i] = [float(r[f"ICI{k}"] or 0) for k in range(1, n)]
    return dict(m=m, recs=m.load(p, m.DEV), ici=ici)


def forecasts(T):
    out = []
    for tag in T["m"].DEV:
        end = {c["row"]: (c["s"], c["e"]) for cs in T["recs"][tag].values() for c in cs}
        for c in T["m"].cases_for(tag, T["recs"][tag])[0]:
            out.append(dict(id=c["rows"][3], tag=tag, rec=c["rec"], rows=c["rows"], role=c["role"], t=end[c["rows"][3]][1]))
    return out


def inputs(T, f):
    for c in T["m"].cases_for(f["tag"], {f["rec"]: T["recs"][f["tag"]].get(f["rec"], [])})[0]:
        if c["rows"][3] == f["id"]:
            r = dict(zip(("lnI3", "ln_tB", "n60", "ln_dur", "n"), c["base"])); r["cue"] = c["cue"]
            r["runrows"] = str(c["rows"]); r["role"] = c["role"]
            return r
    return None


def upto(T, c, t):
    """coda c with the clicks after t removed"""
    s, k = c["s"], 1; x = s
    for d in T["ici"][c["row"]]:
        if x + d > t + 1e-9: break
        x += d; k += 1
    return c if k == c["n"] else dict(c, n=k, dur=x - s, e=x)


def put(T, f, cs):
    return dict(T, recs={f["tag"]: {f["rec"]: sorted(cs, key=lambda c: (c["s"], c["row"]))}})


def past(T, f, t):
    return [upto(T, c, t) for c in T["recs"][f["tag"]][f["rec"]] if c["s"] <= t + 1e-9]


def cut(T, f):
    return put(T, f, past(T, f, f["t"]))


def later(T, f, t):   # later codas stay, 11 s later or more, other role, other length
    return [dict(c, s=c["s"] + 11 + 3 * j, e=c["e"] + 13 + 3 * j, dur=c["dur"] + 2, n=c["n"] + 3, role="x" + c["role"])
            for j, c in enumerate(T["recs"][f["tag"]][f["rec"]]) if c["s"] > t + 1e-9]


def jolt(T, f):
    return put(T, f, past(T, f, f["t"]) + later(T, f, f["t"]))


def back(T, f):   # without the last click of the cue coda
    d = T["ici"][f["id"]][-1]; t = f["t"] - d / 2
    return put(T, f, past(T, f, t) + later(T, f, f["t"]))


def plant(T, f):   # looks ahead: time from e4 to the next coda of any role in the segment
    return min((c["s"] - f["t"] for c in T["recs"][f["tag"]][f["rec"]] if c["s"] > f["t"] + 1e-9), default=-1.0)
