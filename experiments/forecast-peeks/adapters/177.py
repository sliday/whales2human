"""T-463, experiments/w01_listener_start.py. Moment: t0, the arrival of click k >= 9 of the caller's coda.
Known at t0 (plan lines 38-41): clicks and other-role endings at or before t0. So of a coda that is still going on
at t0 the later clicks go; that it has not ended yet is known (plan line 76, "still active at t0").
STRICT=1 takes that away too: a coda in progress then looks like one that ended with its latest click."""
import importlib.util, os
from pathlib import Path

STRICT = os.environ.get("STRICT") == "1"
KEYS = ("log_recency", "log_isi", "log_elapsed", "click", "pace", "trigger")


def load(repo, data):
    s = importlib.util.spec_from_file_location("ls", f"{repo}/experiments/w01_listener_start.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    rows = m.load_rows(Path(data, "S01", "sperm-whale-dialogues.csv")); m.load_rows = lambda p: p     # build(rows) from now on
    return dict(m=m, rows=[r for r in rows if any(r["tag"] in t for t in m.DAY_TAGS.values())])


def forecasts(T):
    return [dict(id=f"{x['line']}-{x['click']}", t=x["t0"], line=x["line"], click=x["click"], rec=x["rec"], tag=x["tag"], date=x["date"],
                 recip=x["recip"]) for x in T["m"].build(T["rows"])[0]]


def inputs(T, f):       # scored rows and rows whose outcome is unknown have the same features, build():300-324
    day = T["m"].DAY_TAGS[f["date"]]
    scored, unknown, _, _ = T["m"].build([r for r in T["rows"] if r["rec"] == f["rec"] or (r["tag"] in day and r["tag"] != f["tag"])])
    x = [x for x in scored + unknown if (x["line"], x["click"]) == (f["line"], f["click"])]
    return {k: x[0][k] for k in KEYS} if x else None


def cut(T, f):
    out = []
    for r in T["rows"]:
        if r["rec"] == f["rec"] and r["end"] > f["t"]:
            if r["start"] > f["t"]: continue
            u = [t for t in r["times"] if t <= f["t"]]; n = len(u)
            going = r["line"] != f["line"] and not STRICT
            r = dict(r, times=u, n=n, gaps=r["gaps"][:n - 1], end=f["t"] + 1e-6 if going else u[-1])
        out.append(r)
    return dict(T, rows=out)


def back(T, f):         # the recipient's last finished coda is taken away
    last = max((r for r in T["rows"] if r["rec"] == f["rec"] and r["role"] == f["recip"] and r["end"] <= f["t"]), key=lambda r: r["end"])
    return dict(T, rows=[r for r in T["rows"] if r is not last])


def plant(T, f):        # the waiting time to the recipient's next start, as build() finds it; unknown: infinite
    day = T["m"].DAY_TAGS[f["date"]]
    scored = T["m"].build([r for r in T["rows"] if r["rec"] == f["rec"] or (r["tag"] in day and r["tag"] != f["tag"])])[0]
    return next((x["latency"] for x in scored if (x["line"], x["click"]) == (f["line"], f["click"])), float("inf"))
