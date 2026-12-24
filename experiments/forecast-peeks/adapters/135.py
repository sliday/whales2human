"""135 after-overlap/score.py. Moment: one second after the opener's start ("Prediction time t + 1 s").
Predicted: who starts next. Rows: test 1 (cases) and test 2 (pairs); both decide. Clocks come from the other dates.
STRICT=1 also drops a coda that has fewer than three clicks by the moment (the program calls it valid only from three)."""
import csv, importlib.util, io, os
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path


def load(repo, data):
    s = importlib.util.spec_from_file_location("ao", f"{repo}/experiments/after-overlap/score.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    raw = m.checked(Path(data) / "retagged.csv", "retagged.csv")
    codas, _ = m.read_s19a(Path(data)); m.mark_disputed(codas)
    S = m.Study([c for c in codas if c.tag in m.FIRST])
    r = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    rows = [dict(q, _line=n) for n, q in enumerate(r, 2)]
    return dict(m=m, S=S, rows=rows, head=r.fieldnames)


def forecasts(T):
    out = []
    for test, ks in ((1, T["S"].cases), (2, T["S"].pairs)):
        out += [dict(id=f"{test}:{k.line}", test=test, line=k.line, date=k.date, tag=k.tag, rec=k.rec, t=k.t + 1) for k in ks]
    return out


def inputs(T, f):
    m = T["m"]; g = [r for r in T["rows"] if r["Tag"].strip()[2:5] == f["date"]]
    b = io.StringIO(); w = csv.DictWriter(b, T["head"], extrasaction="ignore"); w.writeheader(); w.writerows(g)
    m.checked = lambda path, name: b.getvalue().encode()
    codas, _ = m.read_s19a(Path("."))
    for c in codas: c.line = g[c.line - 2]["_line"]
    m.mark_disputed(codas)
    rec = m.Recording([c for c in codas if c.tag == f["tag"] and c.rec == f["rec"]])
    for k in (m.anchors if f["test"] == 1 else m.who_joined)(rec, Counter()):
        if k.line == f["line"]:
            out = dict(cue=k.cue, p=T["S"].clocks(k.date).race(k.run), n=len(k.run))
            for i, (cls, age, prev, recent) in enumerate(k.run): out.update({f"cls{i}": cls, f"age{i}": age, f"prev{i}": prev, f"recent{i}": recent})
            return out
    return None


def trimmed(T, f, last, strict):
    out = []
    for r in T["rows"]:
        if r["Tag"].strip() != f["tag"]: out.append(r); continue
        t = D(r["TsTo"])
        if t > last: continue
        n = T["m"].number(r["nClicks"]); gaps = [T["m"].number(r[f"ICI{k}"]) for k in range(1, min(int(n or 0) - 1, 40) + 1)]
        if n is None or n < 3 or any(x is None or x <= 0 for x in gaps): out.append(r); continue
        seen, x = [], t
        for v in gaps:
            x += v
            if x > last: break
            seen.append(v)
        if len(seen) < len(gaps):     # a coda still going on: its later clicks go; its start stays a known cue
            pad = [] if strict else [last - t - sum(seen) + D("0.0777")] + [D("0.0777")] * max(0, 1 - len(seen))
            now = [str(v) for v in seen + pad]
            r = dict(r, nClicks=str(len(now) + 1), Duration="", **{f"ICI{k}": (now[k - 1] if k <= len(now) else "0") for k in range(1, 41)})
        out.append(r)
    return dict(T, rows=out)


def cut(T, f): return trimmed(T, f, f["t"], bool(os.environ.get("STRICT")))


def back(T, f):   # without the latest coda that started before the moment, other than the opener
    U = cut(T, f); g = [r for r in U["rows"] if r["Tag"].strip() == f["tag"] and r["REC"].strip() == f["rec"] and r["_line"] != f["line"]]
    last = max(g, key=lambda r: D(r["TsTo"])); return dict(U, rows=[r for r in U["rows"] if r is not last])


def plant(T, f):   # seconds to the next start, from the program's own Recording.outcome()
    m = T["m"]; g = [r for r in T["rows"] if r["Tag"].strip() == f["tag"] and r["REC"].strip() == f["rec"]]
    b = io.StringIO(); w = csv.DictWriter(b, T["head"], extrasaction="ignore"); w.writeheader(); w.writerows(g)
    m.checked = lambda path, name: b.getvalue().encode()
    nxt = m.Recording(m.read_s19a(Path("."))[0]).outcome(f["t"])
    return float(nxt.t - f["t"]) if nxt else float("nan")
