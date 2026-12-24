"""129 wearer_heard_type.py. Row: a wearer coda X after a wearer coda P with a heard coda H between; moment: the start of X."""
import importlib.util


def load(repo, data):
    s = importlib.util.spec_from_file_location("wht", f"{repo}/experiments/wearer_heard_type.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return dict(m=m, rows=m.load(f"{data}/S19A/dswp-2014-2016-retagged-maor-2025.csv"))


def forecasts(T):
    return [dict(id=f"{o['tag']}@{o['t']:.4f}", t=o["t"], tag=o["tag"]) for o in T["m"].opportunities(T["rows"])]


def inputs(T, f):   # the group of the tag only names its fold, so the row's own tag is enough
    got = [o for o in T["m"].opportunities([r for r in T["rows"] if r["tag"] == f["tag"]]) if o["t"] == f["t"]]
    return dict(P=got[0]["P"], H=got[0]["H"]) if got else None


def cut(T, f):      # X and every later start are gone, and so is a coda that is still going on at the start of X
    return dict(T, rows=[r for r in T["rows"] if r["tag"] != f["tag"] or (r["t0"] < f["t"] and r["t0"] + r["dur"] <= f["t"])])


def jolt(T, f):     # X is there with another type, length and rhythm; five heard codas of another type follow it
    m = T["m"]; x = next(r for r in T["rows"] if r["tag"] == f["tag"] and r["wear"] and r["t0"] == f["t"])
    other = lambda c: m.CLASSES[(m.CLASSES.index(c) + 1) % len(m.CLASSES)]
    new = dict(x, typ=other(x["typ"]), dur=x["dur"] + 3, n=3, ici=[1.0, 1.0])
    later = [dict(new, wear=False, typ=c, t0=f["t"] + .01 + i, dur=.5) for i, c in enumerate(m.CLASSES[:5])]
    return dict(T, rows=cut(T, f)["rows"] + [new] + later)


def back(T, f):     # also without the coda that ended last
    r = jolt(T, f)["rows"]; last = max((q for q in r if q["tag"] == f["tag"] and q["t0"] < f["t"]), key=lambda q: q["t0"] + q["dur"])
    return dict(T, rows=[q for q in r if q is not last])


def plant(T, f):    # looks ahead on purpose: seconds to the next heard coda after the start of X, as the program's placebo reads it (line 89)
    return min((r["t0"] - f["t"] for r in T["rows"] if r["tag"] == f["tag"] and not r["wear"] and r["t0"] > f["t"]), default=float("inf"))
