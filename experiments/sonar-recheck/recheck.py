"""Our accepted scores again without the tags whose whales were exposed to sonar.

recheck.py clall.txt good|memory|strangers --plan   who is left, and power on made-up worlds; prints no score
recheck.py clall.txt good|memory|strangers          the score as merged, then without the exposed tags

The scorers are those of #1387, #1376 and #1930, unchanged. Tags are chosen as there, then the exposed ones are dropped,
so no new tag comes in. Prints no click times. Rules: plan.md
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for name in ("companion-stop", "good-hunt", "dive-memory", "strangers"):
    sys.path.insert(0, str(HERE.parent / name))
if not hasattr(hashlib, "file_digest"):             # Python before 3.11
    def file_digest(f, kind):
        h = hashlib.new(kind)
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
        return h
    hashlib.file_digest = file_digest
import companion_stop as cs  # noqa: E402

EXPOSED = set((HERE / "exposed.txt").read_text().split())


def split(tags):
    """as merged; without the exposed; without all tags off Norway"""
    return {"as merged": tags, "without exposed tags": {t: v for t, v in tags.items() if t not in EXPOSED},
            "without all of Norway": {t: v for t, v in tags.items() if not t.startswith(cs.NORWAY)}}


def good(path, plan):
    import good_hunt as g
    for name, tags in split(g.load(path)).items():
        dates = {t[:8] for t in tags}
        print(f"  {name:22s} {len(tags)} tags, {len(dates)} dates, {sum(np.isfinite(r).sum() for r, _ in tags.values())} whole hunts, {sum(t.startswith(cs.NORWAY) for t in tags)} tags off Norway")
        rng = np.random.default_rng(20261222)
        if plan:
            for pull in (.25, .5):
                hit = 0
                for _ in range(200):
                    world = {}
                    for t, (rate, depth) in tags.items():
                        d, r = rng.permutation(depth), np.nan_to_num(rate, nan=np.nanmedian(rate))
                        r = np.argsort(np.argsort(r)) / (len(r) - 1)
                        for k in range(len(d) - 1):
                            d[k + 1] += pull * r[k] * (d[k] - d[k + 1])
                        world[t] = rate, d
                    hit += g.score(world, rng, n=299)[1] <= .05
                print(f"    covers {1 - pull:.0%} of the usual change after the best hunt: found in {hit / 200:.0%} of 200")
            continue
        for step, what in ((1, "next hunt"), (-1, "hunt before")):
            got, p, n = g.score(tags, rng, step)
            print(f"    {what:12s} {got:+.3f} over {n} dates, one-sided p {p:.4f}" + (f"  -> {g.verdict(p)}" if step == 1 else ""))


def memory(path, plan):
    import dive_memory as d
    for name, data in split(d.load(path)).items():
        print(f"  {name:22s} {len(data)} tags, {sum(len(v['length']) for v in data.values())} dives, {sum(t.startswith(cs.NORWAY) for t in data)} tags off Norway")
        rng = np.random.default_rng(20261222)
        if plan:
            for rho in (.2, .3):
                hit = 0
                for _ in range(200):
                    made = []
                    for v in data.values():
                        e = rng.standard_normal(len(v["length"]))
                        for k in range(1, len(e)):
                            e[k] = rho * e[k - 1] + np.sqrt(1 - rho ** 2) * e[k]
                        made.append(e)
                    hit += d.score(made, rng, 299)[2] <= .05 / 3
                print(f"    true likeness of neighbours {rho}: found in {hit / 200:.0%} of 200")
            continue
        for k in d.TARGETS:
            real, null, p = d.score([v[k] for v in data.values()], rng)
            print(f"    {k:7s} {real:+.3f}, random order {null:+.3f}, p {p:.4f}  -> {d.verdict(p)}")


def strangers(path, plan, apart=10):
    import strangers as s
    for name, tags in split(s.singles(path)).items():
        print(f"  {name:22s} {len(tags)} tags, {sum(len(t.x) for t in tags.values())} hunts, {sum(t.startswith(cs.NORWAY) for t in tags)} tags off Norway")
        if not plan and name == "without exposed tags":
            rng = np.random.default_rng(20261223)
            s.show(s.alarms(*s.make(tags, rng, s.POOL, apart), rng))


if __name__ == "__main__":
    plan = "--plan" in sys.argv
    kind = sys.argv[2]
    if kind == "strangers":
        strangers(sys.argv[1], plan, int(sys.argv[3]) if sys.argv[3:] and not plan else 10)
    else:
        {"good": good, "memory": memory}[kind](sys.argv[1], plan)
