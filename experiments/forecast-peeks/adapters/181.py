"""181 split_switch.py. Moment: the fifth click of the incoming cue. Predicted: is the wearer's next opening split.
WIDER=1 tests the 105 rows of the broadened sensitivity, which carry the page's only nonzero gain."""
import importlib.util, os, sys
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("ss", f"{repo}/experiments/split_switch.py"); m = importlib.util.module_from_spec(s); sys.modules["ss"] = m; s.loader.exec_module(m)
    return dict(m=m, calls=m.read_calls(Path(data) / "S01/sperm-whale-dialogues.csv"), wide=bool(os.environ.get("WIDER")))


def cases(T, tags):
    m = T["m"]; days = {m.DATES[t] for t in tags}; near = [c for c in T["calls"] if c.day in days]
    return m.select(near, m.ambiguity(near), tags, broaden=T["wide"])[0]


def forecasts(T):
    m = T["m"]; out = []
    for tags in m.TAGS.values():
        for c in cases(T, {tags[0]}):
            out.append(dict(id=f"{c.prior.row}/{c.cue.row}/{c.target.row}", tag=c.cue.tag, rec=c.cue.rec, cue=c.cue.row, target=c.target.row, start=c.cue.start, t=c.cue.fifth))
    return out


def inputs(T, f):
    names = ["prior_span", "lag", "n_wearer", "n_other", "split_wearer", "split_other", "cue_span", "prior_regular", "prior_split"]
    for c in cases(T, {f["tag"]}):
        if c.cue.row == f["cue"]: return dict(zip(names, c.features), cue_split=int(c.cue.split), prior=c.prior.row)
    return None


def known(T, f):
    m = T["m"]; out = []
    for c in T["calls"]:
        if c.tag != f["tag"]: out.append(c); continue
        if c.start > f["t"]: continue
        t, k = c.start, 0
        for g in c.gaps:
            t += g
            if t > f["t"] + 1e-9: break
            k += 1
        out.append(m.replace(c, gaps=c.gaps[:k]))
    return out


def cut(T, f): return dict(T, calls=known(T, f))


def jolt(T, f):   # a return still follows, at another time and with the other rhythm
    m = T["m"]; r = next(c for c in T["calls"] if c.row == f["target"])
    lag = 3.1 if abs(r.start - f["t"] - 3.1) > .5 else 5.3
    gaps = (.2, .2, .2, .2) if r.split else (.3, .3, .15, .15)
    return dict(T, calls=known(T, f) + [m.replace(r, start=f["t"] + lag, gaps=gaps)])


def back(T, f):   # without the latest coda that began before the cue
    U = jolt(T, f); h = [c for c in U["calls"] if c.rec == f["rec"] and c.start < f["start"]]
    last = max(h, key=lambda c: c.start); return dict(U, calls=[c for c in U["calls"] if c is not last])


def plant(T, f):   # seconds from the cue's fifth click to the wearer's next start in the file
    after = [c.start for c in T["calls"] if c.rec == f["rec"] and c.role == "1" and c.start > f["t"]]
    return min(after) - f["t"] if after else float("nan")
