"""Checks thought of after the score of moves.py, to break or to size its one lead: the belly-down share. None of them decides.

  after.py D     D as for moves.py

Every line gives the p of the belly-down share alone after the coda and before it, then the largest of the five measures.
Dates are weighted. Without tag sw133b, unless a line says otherwise.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("moves", Path(__file__).resolve().parent / "moves.py")
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)
sc, pl, BELLY = mv.sc, mv.pl, 2


def silent(data, lo, hi):
    """Codas after whose end the wearer starts no coda of its own between lo and hi seconds."""
    out = []
    for v in data.values():
        t = v["table"]
        own, end = np.sort(t["start"][t["own"]]), t["end"][v["row"]]
        out.append(np.searchsorted(own, end + hi) == np.searchsorted(own, end + lo))
    return np.concatenate(out)


def look(name, data, keep=None, without="", sizes=False, draws=2000):
    c = sc.stack(data)
    e = mv.steady_leftovers(sc.views(data), c)
    if keep is not None:
        c = sc.keep(c, keep)
        e = sc.steady(e[keep], c)
    cells, (_, m) = mv.reactions(e, c, mv.turned(c, draws, np.random.default_rng(1079)), without)
    v = mv.verdict(m)
    print(f"{name:52} {(c.date != without).sum():5} codas  after {v['p each'][BELLY]:.3f}  before {v['p each'][5 + BELLY]:.3f}  "
          f"largest {sc.MOVES[v['top']]} {v['p']:.3f}", flush=True)
    for q, (d, b, se) in cells.items() if sizes else ():
        mean, err = pl.pool(b[:, 0, BELLY], se[:, BELLY])[:2]
        lo, hi = pl.interval(mean, err, len(d))
        print(f"    {q:6} {mean:+.3f} ({lo:+.3f} to {hi:+.3f})  " + " ".join(f"{day[2:]} {x:+.3f}±{s:.3f}" for day, x, s in zip(d, b[:, 0, BELLY], se[:, BELLY])))


def main(root):
    first = sc.gather(root, skip=sc.UNLABELLED)
    look("as scored", first, sizes=True)
    for d in first:
        look("without " + d, first, without=d)
    look("wearer starts no coda in the same 5 s", first, silent(first, 0, 5), sizes=True)
    look("wearer starts no coda from 5 s before to 5 s after", first, silent(first, -5, 5), sizes=True)
    look("wearer starts a coda in the same 5 s", first, ~silent(first, 0, 5), sizes=True)
    for span in (10., 20., 30.):
        look(f"{span:.0f} s windows", sc.gather(root, span=span, skip=sc.UNLABELLED))
    second = {d + " second": v for d, v in sc.gather(root, rank=1, skip=sc.UNLABELLED).items()}
    mv.DAYS = 2
    look("only the second listener of a date", second, sizes=True)
    mv.DAYS = 3
    third = {d + " third": v for d, v in sc.gather(root, rank=2, skip=sc.UNLABELLED).items()}
    look(f"all {len(first) + len(second) + len(third)} labelled tags", {**first, **second, **third}, sizes=True)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] == "--help":
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    main(Path(sys.argv[1]))
