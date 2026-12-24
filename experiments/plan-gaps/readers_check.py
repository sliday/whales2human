"""Run three published programs with one rule changed at a time, to find which rule makes a reader's count.

    python3 -I experiments/plan-gaps/readers_check.py D

Changes nothing on disk. Each program checks the SHA-256 of its own inputs. D is laid out as in readers-inputs.sha256.
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

E, D = Path(__file__).resolve().parents[1], Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True


def load(path):
    """A program of this repository as a module, able to import its neighbours."""
    path = E / path
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


def reordering():
    path = E / "gap-reordering/score.py"
    source = path.read_text(encoding="utf-8")
    history, target = "for c in (a, *histories)):", " or conflict(b, calls, b.fifth):"
    assert source.count(history) == source.count(target) == 1
    print("#1354  2 ms screen on              issues  turns  context error  with cue")
    for name, a_only, no_target in (("A, history, target (program)", 0, 0), ("A and target (T-1509)", 1, 0),
                                    ("A only", 1, 1)):
        s = source.replace(history, "for c in (a,)):") if a_only else source
        s = s.replace(target, ":") if no_target else s
        out, old = io.StringIO(), sys.argv
        sys.argv = [str(path), str(D / "S01/sperm-whale-dialogues.csv")]
        with contextlib.redirect_stdout(out):
            exec(compile(s, str(path), "exec"), {"__name__": "__main__", "__file__": str(path)})
        sys.argv = old
        r = json.loads(out.getvalue())
        print(f"  {name:32s} {r['counts']['issued']:4d}  {r['counts']['scored']:4d}       "
              f"{r['mean']['context']:.4f}     {r['mean']['added']:.4f}")


def next_hunt():
    cd = load("companion-depth/companion_depth.py")
    S = cd.Cases(cd.read(str(D / "S429C/clall.txt"), {t for c in cd.CLOCK.values() for t in c}), cd.CLOCK)
    latest = S.true()

    def slope(m, cue):
        w = np.sqrt(cd.weights(S.date[m]))
        X = np.column_stack([cd.own(S.y[m], S.h1[m], S.m3[m]), cue[m]]) * w[:, None]
        return np.linalg.lstsq(X, S.y[m] * w, rcond=None)[0][-1]

    print("#1369  next hunt had not started                      dives  latest    next")
    for moment, at in (("left the surface", 5), ("first click", 0)):
        for every in (False, True):
            cue = np.full(len(S.y), np.nan)
            for i, links in enumerate(S.links):
                hunts = [(S.long[a][k + 1] if k + 1 < len(S.long[a]) else None, elapsed) for a, k, elapsed, _ in links]
                x = [cd.heard(h, elapsed) for h, elapsed in hunts if h is not None and h[at] > S.when[i]]
                if x and (len(x) == len(hunts) or not every):
                    cue[i] = np.mean(x)
            m = np.isfinite(latest) & np.isfinite(cue)
            who = "every companion" if every else "one companion is enough"
            note = {(5, False): " (program)", (0, False): " (T-1509)"}.get((at, every), "")
            print(f"  {moment + ', ' + who + note:52s} {m.sum():4d}  {slope(m, latest):+.3f}  {slope(m, cue):+.3f}")


def stay():
    food = load("stay-for-food/stay_for_food.py")
    with tempfile.TemporaryDirectory() as flat:
        for f in ("S429C/clall.txt", "S148M/Manuscript_mtab_etab.Rd", "S160W/Supplementary_data.Rdata"):
            (Path(flat) / Path(f).name).symlink_to(D / f)
        clicks, minutes = food.cs.read(Path(flat) / "clall.txt"), food.ss.baseline(Path(flat))
    plain = food.cs.Whale

    def altered(first_click, seen_only):
        class Whale(plain):
            def __init__(self, t, z):
                super().__init__(t, z)
                if first_click:
                    self.seen_start = np.r_[False, self.seen_start[1:]]
                    self.whole = self.stops & self.seen_start
                if seen_only:
                    self.hunt = self.hunt & self.seen_start
        return Whale

    print("#1445  record starts at   companion's hunts      hunts by date          all   slope")
    for start, which, a, b in (("second 0", "all (program)", 0, 0), ("second 0", "with a seen start", 0, 1),
                               ("first listed click", "all (T-1509)", 1, 0)):
        food.cs.Whale = altered(a, b)
        rows = food.stack(food.load(clicks, food.NEAR, minutes))
        food.cs.Whale = plain
        news, own, left = (food.centred(rows[:, k], rows[:, 1]) for k in (2, 3, 4))
        n = [int((rows[:, 0] == i).sum()) for i in range(len(food.NEAR))]
        print(f"  {start:22s} {which:20s} {str(n):22s} {len(rows):3d}  {float(food.slope(news, own, left)):+.3f}")


for part in (reordering, next_hunt, stay):
    part()
