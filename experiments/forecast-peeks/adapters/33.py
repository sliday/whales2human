"""33 shared_pause.py. Moment: the start of the target coda ("the arrival is given"). Predicted: its role.
The program's own load() is called on a changed copy of the S19A file (only its checksum reader is replaced)."""
import csv, importlib.util, io
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("sp", f"{repo}/experiments/shared_pause.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    raw = m.verified(Path(data) / m.S19A[0], m.S19A[1]); m.raw = raw
    r = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    rows = [dict(q, _line=n) for n, q in enumerate(r, start=2)]
    return dict(m=m, rows=rows, head=r.fieldnames, data=Path(data))


def targets(T, rows):
    b = io.StringIO(); w = csv.DictWriter(b, T["head"], extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    m = T["m"]; m.verified = lambda path, digest: b.getvalue().encode()
    out = m.load(T["data"])[0]
    return [dict(t, line=rows[t["line"] - 2]["_line"]) for t in out]


def forecasts(T):   # rows of the primary: common support, scored dates
    m = T["m"]; full = targets(T, T["rows"]); at = {r["_line"]: float(r["TsTo"]) for r in T["rows"]}; out = []
    for date, train, test, lim in m.folds(full, .10, True):
        if m.scorable(test): out += [dict(id=t["line"], t=at[t["line"]], tag=t["tag"], rec=t["rec"]) for t in test]
    return out


def inputs(T, f):
    m = T["m"]; g = [r for r in T["rows"] if r["Tag"] == f["tag"] and r["REC"] == f["rec"]]
    hit = [t for t in targets(T, g) if t["line"] == f["id"]]
    return dict(zip(m.NAMES + ["ln1p_pause"], m.design(hit[0], True))) if hit else None


def cut(T, f):   # later rows go; of the target only its start stays: role, focal, length and clicks are blanked
    out = []
    for r in T["rows"]:
        if r["Tag"] != f["tag"]: out.append(r)
        elif r["_line"] == f["id"]: out.append(dict(r, Whale="unknown", Focal="0.0", Duration="9.9", nClicks="2.0"))
        elif float(r["TsTo"]) < f["t"]: out.append(r)
    return dict(T, rows=out)


def back(T, f):
    h = [r for r in T["rows"] if r["Tag"] == f["tag"] and r["REC"] == f["rec"] and float(r["TsTo"]) < f["t"]]
    last = max(h, key=lambda r: float(r["TsTo"]))
    return dict(T, rows=[r for r in T["rows"] if r is not last])


def plant(T, f):   # seconds from the target's start to the next coda of its series, rows kept as in load()
    after = [float(r["TsTo"]) for r in T["rows"] if r["Tag"] == f["tag"] and r["REC"] == f["rec"] and r["Whale"].strip() and r["Focal"] in ("1.0", "0.0") and float(r["TsTo"]) > f["t"]]
    return min(after) - f["t"] if after else float("nan")
