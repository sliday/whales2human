"""135 after-overlap: what if a call counts only once it has the three clicks that make it valid?
The published cases are built again from tables in which every call that is still short of three clicks at t + 1 s is
gone and every call still going on keeps its known clicks. Outcomes and the clocks learnt on other dates stay.
    python strict_135.py REPO DATA [draws]"""
import csv, importlib.util, io, os, sys
from collections import Counter
from pathlib import Path
os.environ["STRICT"] = "1"
p = Path(__file__).resolve().parent.parent / "adapters" / "135.py"
s = importlib.util.spec_from_file_location("a135", p); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
repo, data = sys.argv[1:3]; draws = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
T = A.load(repo, data); m, S = T["m"], T["S"]


def again(k, test):
    f = dict(test=test, line=k.line, date=k.date, tag=k.tag, rec=k.rec, t=k.t + 1); U = A.cut(T, f)
    g = [r for r in U["rows"] if r["Tag"].strip()[2:5] == k.date]
    b = io.StringIO(); w = csv.DictWriter(b, T["head"], extrasaction="ignore"); w.writeheader(); w.writerows(g)
    m.checked = lambda path, name: b.getvalue().encode()
    codas, _ = m.read_s19a(Path("."))
    for c in codas: c.line = g[c.line - 2]["_line"]
    m.mark_disputed(codas)
    rec = m.Recording([c for c in codas if c.tag == k.tag and c.rec == k.rec])
    return next((q for q in (m.anchors if test == 1 else m.who_joined)(rec, Counter()) if q.line == k.line), None)


def show(name, cases, pairs):
    S.cases, S.pairs = cases, pairs
    raw, beta, rho = S.raw(draws), S.beta(draws), S.rho(draws)
    print(name, "| cases", len(cases), "pairs", len(pairs), "| raw %+.3f | beta %+.3f (%+.3f to %+.3f) | rho %+.3f (%+.3f to %+.3f) |" % (raw["slope"], beta["slope"], beta["lo"], beta["hi"], rho["slope"], rho["lo"], rho["hi"]), m.verdict(raw, beta, rho), flush=True)
    m.table(cases, m.ARMS); m.table(pairs, m.SIDES)


old = S.cases, S.pairs; show("published", *old)
new, same = [], []
for test, ks in zip((1, 2), old):
    keep, untouched = [], []
    for k in ks:
        q = again(k, test)
        if q is None: continue
        q.y = k.y; q.p = S.clocks(k.date).race(q.run)
        if (q.cue, q.run) == (k.cue, k.run): untouched.append(k)
        keep.append(q)
    print("test", test, "published", len(ks), "still a case", len(keep), "unchanged", len(untouched)); new.append(keep); same.append(untouched)
show("strict", *new); show("only the untouched rows", *same)

# The published cases as they are, split by how much of the joining companion was out by the moment
S.cases, S.pairs = old


def heard(k):      # the most clicks that any companion joining within the second had made at t + 1 s
    now = k.pair[0].t + 1
    return max((sum(c <= now for c in o.clicks) for o in k.home.between(k.pair[0].t + m.MS10, now) if o.focal == 0 and not m.is_copy(o, k.pair[0], now)), default=0)


for name, keep in (("three clicks or more", lambda k: not k.cue or heard(k) >= 3), ("one or two clicks", lambda k: not k.cue or heard(k) < 3)):
    b = S.beta(draws, keep); mine = [k for k in old[0] if k.cue and keep(k)]
    print("joiner with", name, "against nobody joined | joined", len(mine), "other next %d, clocks expect %.1f" % (sum(k.y for k in mine), sum(k.p for k in mine)), "| beta %+.3f (%+.3f to %+.3f)" % (b["slope"], b["lo"], b["hi"]))
