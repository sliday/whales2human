"""Plan 20: change one rule of the published program at a time. Usage: t20.py EXPERIMENTS_FOLDER DATA
The far pair and its table are left out, they never decide."""
import sys
from pathlib import Path
import numpy as np
src = open(sys.argv[1] + "/towards-buzz/towards_buzz.py").read()
import re
src = re.sub(r'\n\s*"Manuscript_mtab_etab.Rd":[^\n]*', "", src)
src = src.replace("(NEAR | FAR)", "(NEAR)").replace('old = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]', "pass").replace('for k in ("sw17_186a", "sw17_186b"):', "for k in ():")
RULES = {
    "at m+60 no baseline minute asked": ("(b.hunt(g) == b.hunt(g + ahead))", "(b.free(g) == b.free(g + ahead))"),
    "sender's minute checked at m, not at m-5": ("np.isfinite(a.hunt(g - travel))", "np.isfinite(a.free(g - travel)) & a.calm(g)"),
    "minute before: direction of the case": ("self.early = (np.sign(a.depth(e + 60) - b.depth(e)) * before)[ok]", "self.early = (np.sign(gap) * before)[ok]"),
    "forecast learned from all hunts": ("age = np.log((when - self.hunt(when)) / 60)", "age = np.log((when - self.free(when)) / 60)"),
}
EXTRA = '''
    def free(self, when):
        i = np.searchsorted(self.start, when, "right") - 1
        ok = (i >= 0) & (when <= self.end[np.maximum(i, 0)])
        return np.where(ok, self.start[np.maximum(i, 0)], np.nan)

    def calm(self, when):
        if self.base is None:
            return np.ones(len(when), bool)
        m, good = self.base
        j = np.searchsorted(m, when, "right") - 1
        return (j >= 0) & good[np.maximum(j, 0)] & (when - m[np.maximum(j, 0)] < 60)

    def learn('''
src = src.replace("\n    def learn(", EXTRA, 1)


def run(label, names):
    s = src
    for n in names:
        assert RULES[n][0] in s, n
        s = s.replace(*RULES[n])
    g = {"__name__": "published"}; exec(compile(s, label, "exec"), g)
    if not hasattr(run, "data"):
        run.data = g["read"](Path(sys.argv[2]))
    pairs = g["group"](*run.data, g["NEAR"])
    out = []
    for sub in [pairs] + [[p for p in pairs if p.date == d] for d in g["NEAR"]]:
        # chance is worked out over every step and not drawn, so nothing here depends on a seed
        n = sum(len(p.at) for p in sub)
        seen = sum(p.s[p.at].sum() for p in sub) / n
        luck = sum(np.mean([p.s[p.turned(k)].sum() for k in range(g["NEAREST"], len(p.g) - g["NEAREST"])]) for p in sub) / n
        out.append(f"{n} {seen:+.4f} {luck:+.4f} {seen - luck:+.4f}")
    first = np.nanmean(np.concatenate([p.early[p.at] for p in pairs]))
    r = np.random.default_rng(1)
    draws = [g["mean"](pairs, g["deal"](pairs, r), "early") for _ in range(2000)]
    print(f"{label:40s} minute before {first:+.3f} {np.mean(draws):+.3f} {first - np.mean(draws):+.3f}")
    print(f"{label:40s} all {out[0]} | 2003 {out[1]} | 2018 {out[2]} | 2019 {out[3]} | 2021 {out[4]}")


run("published program", [])
for n in RULES: run(n, [n])
run("all four", list(RULES))
