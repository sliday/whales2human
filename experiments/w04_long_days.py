"""Do sharp calls with a slow fifth click go on where long calls are common anyway? See w04-long-days-plan.md.

  python -I experiments/w04_long_days.py S01_DIR S28V_XLSX REMOTE_DIR [--blind]

Days: dates of Dominica 2014-2015, 2005-2012 and S28V outside W04's launch set, recording keys of S62R.
Long share: calls of seven or more clicks among the calls of that day WITHOUT W04's opening.
--blind prints the days and their long share and no outcome. Needs xlrd.
"""
import re
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w04_fifth_click as fifth
import w04_remote as remote


OPENING = fifth.gated                          # everything() loosens the module's own filter while it reads


def everything(s01, vachon, sheets):
    """Yield (source, day, gaps in ms) for every call with three clicks or more."""
    fifth.gated = lambda g: len(g) >= 2          # the published readers, without their opening filter
    try:
        for d, g in fifth.dialogues(s01 / "sperm-whale-dialogues.csv"):
            yield "2014-2015", d, g
        for d, g in fifth.older(s01 / "DominicaCodas.csv"):
            if min(g) > 0:
                yield "2005-2012", d, g
        for d, g in fifth.vachon(vachon):
            yield "S28V", d, g
    finally:
        fifth.gated = OPENING
    for r in remote.build(sheets)[0]:
        yield "S62R", remote.key_of(r["file"]), [1000 * g for g in r["gaps"]]


def collect(argv):
    share, slow, quick = defaultdict(lambda: [0, 0]), [], []
    for source, day, g in everything(Path(argv[1]), Path(argv[2]), argv[3]):
        if not OPENING(g):
            share[source, day][0] += len(g) >= 6
            share[source, day][1] += 1
        elif len(g) >= 4 and fifth.sharp(g):
            (quick if g[3] < fifth.CUT else slow).append(((source, day), len(g) >= 6))
    return {k: a / n for k, (a, n) in share.items() if n >= 10}, slow, quick


def score(cases, share):
    """Pairs of a call that goes on and one that stops, same source, other day: how often the first has the larger long share."""
    won = pairs = 0
    for k, a in cases:
        for h, b in cases:
            if a and not b and k[0] == h[0] and k != h:
                won += (share[k] > share[h]) + .5 * (share[k] == share[h])
                pairs += 1
    return (won / pairs if pairs else float("nan")), pairs


def chance(cases, share, reps=10000, seed=20261223):
    """The long shares are dealt again among the days of one source."""
    rng, real = random.Random(seed), score(cases, share)[0]
    days = defaultdict(list)
    for k in sorted({k for k, _ in cases}):
        days[k[0]].append(k)
    hit = 0
    for _ in range(reps):
        new = {}
        for v in days.values():
            new.update(zip(v, rng.sample([share[k] for k in v], len(v))))
        hit += score(cases, new)[0] >= real - 1e-12
    return (hit + 1) / (reps + 1)


def main():
    argv = [a for a in sys.argv if a != "--blind"]
    share, slow, quick = collect(argv)
    for name, cases in (("slow fifth", slow), ("quick fifth", quick)):
        kept = [c for c in cases if c[0] in share]
        print(f"sharp, {name}: {len(cases)} calls, {len(kept)} on days with 10 other calls or more")
        for s in ("2014-2015", "2005-2012", "S28V", "S62R"):
            v = [c for c in kept if c[0][0] == s]
            d = sorted({c[0] for c in v})
            print(f"  {s}: {len(v)} calls, {len(d)} days, long share", *(f"{share[k]:.2f}" for k in sorted(d, key=share.get)),
                  "" if "--blind" in sys.argv else f"| reach seven {sum(b for _, b in v)}")
        if "--blind" not in sys.argv:
            auc, pairs = score(kept, share)
            print(f"  within sources: {auc:.3f} of {pairs} pairs, p {chance(kept, share):.4f}")
    if "--blind" not in sys.argv:
        old = [c for c in slow if c[0] in share and c[0][0] != "S62R"]
        new = [c for c in slow if c[0] in share and c[0][0] == "S62R"]
        total = 0
        for day in sorted({c[0] for c in new}):
            near = [b for k, b in old if abs(share[k] - share[day]) <= .05]
            days = len({k for k, _ in old if abs(share[k] - share[day]) <= .05})
            mine = [b for k, b in new if k == day]
            total += len(mine) * sum(near) / len(near)
            print(f"{day[1]}: long share {share[day]:.2f}, {sum(mine)}/{len(mine)} go on, older days alike {sum(near)}/{len(near)} on {days}")
        print(f"main comparison: {sum(b for _, b in new)} of {len(new)} go on, {total:.2f} expected")


if __name__ == "__main__":
    main()
