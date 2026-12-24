"""Plan 11: give the published program the reader's forms of the pace and timing columns, one group at a time.
Usage: t11.py EXPERIMENTS_FOLDER FOLDER_WITH_retag.csv_AND_dialogues.csv"""
import sys, io, contextlib
from math import log, exp
from statistics import mean
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/second-gap-surprise")
import surprise as p
d = Path(sys.argv[2])
calls = p.read(d / "retag.csv")
with contextlib.redirect_stdout(io.StringIO()):
    cases = p.select(calls, p.read(d / "dialogues.csv"))
seq = p.group(calls, lambda c: c.rec)
L = lambda x: log(1 + x)
S = p.SEC
own = lambda f, end: sum(c.role == 1 and end - 10 * S <= c.start < end for c in seq[f.a.rec])
others = lambda f, same: sum(c.role > 1 and (c.role == f.a.role) == same and c.row != f.a.row
                             and f.a.start - 10 * S <= c.start <= f.a.start for c in seq[f.a.rec])
known = [c.f.pace[1] for c in cases if c.f.pace[2] == 0]
CHANGE = {
    "B's recent starts: a logarithm": ("pace", lambda v, f: (*v[:3], L(v[3]))),
    "B's recent starts: a logarithm, up to click three": ("pace", lambda v, f: (*v[:3], L(own(f, f.a.t)))),
    "A's duration: a logarithm": ("raw", lambda v, f: (*v[:3], log(v[3]), *v[4:])),
    "other calls: two logarithms, own role apart": ("raw", lambda v, f: (*v[:4], L(others(f, True)), L(others(f, False)), v[5])),
    "no last interval: the mean, not 1 s": ("pace", lambda v, f: (v[0], v[1] if v[2] == 0 else mean(known), *v[2:])),
}


def go(name, keys):
    def features(self, level):
        parts = dict(pace=self.pace, raw=self.raw, extra=self.extra, bits=(self.bits,))
        for k in keys:
            part, fn = CHANGE[k]; parts[part] = fn(parts[part], self)
        return sum(list(parts.values())[:level], ())
    p.Forecast.features = features
    out = [p.losses(p.score(cases, tags)) for tags in (p.DEV, p.TEST)]
    slope = p.fit([c for c in cases if c.tag in p.DEV], 4)[1]
    print(f"{name:52s} | " + " | ".join(f"pace {o[0]:.6f} marginal {o[2]:.6f} full {o[3]:.6f}" for o in out) + f" | slope {slope:+.6f}")


print(len(cases), "cases; first the seven earlier dates, then the seven later ones")
go("published program", [])
for k in CHANGE: go(k, [k])
go("all", list(CHANGE)[1:])
