"""Chosen after the score: why the new tags cannot answer. why.py S06 retag.csv"""
import json
import sys

import numpy as np

import again as g

sys.path.insert(0, str(g.HERE))                                       # this folder's checks.py, not that of next-move
import checks as c  # noqa: E402


def main():
    F = json.loads((g.HERE / "frozen.json").read_text())
    for name, d in (("twelve old tags", g.HERE.parent / "next-move"), ("new tags", g.HERE)):
        known = {k.split("/")[-1]: v for v, k in (line.split() for line in (d / "inputs.sha256").read_text().splitlines())}
        tags = g.OLD if name[0] == "t" else sorted(k[:9] for k in known if k.startswith("sw"))
        T = g.table({t: g.depth(sys.argv[1], t, known) for t in tags}, g.codas(sys.argv[2], tags))
        h, low, y = (np.concatenate([f(r) for r in T]) for f in (lambda r: g.cue(r, "any") == 1, lambda r: r["Z"][:, 1], lambda r: r["y"]))
        rests = sum(len(set(r["n"])) for r in T)
        some = sum(len(set(r["n"][g.cue(r, "any") == 1])) for r in T)
        print(f"{name}: {len(T)} tags, {rests} rests scored, a coda in {some} of them; {c.expected(T, F, lambda r: g.cue(r, 'any'))}")
        print(f"   share of the last minute spent below 2 m: {low[h].mean():.0%} right after a coda, {low[~h].mean():.0%} otherwise, {low[y == 1].mean():.0%} just before leaving")


if __name__ == "__main__":
    main()
