"""The largest gain that buzz-clustering, gap-shrink and gulf-ascent could reach. Plan: reach-three-plan.md.

python3 -I -B reach_three.py Supplementary_data.Rdata 3041.pdf [--out reach-three.csv]

Runs the three pages' own functions on their pinned files, checks the published headline, swaps the cue
for one that knows the answer, and works out the T-1467 shares again with these three rows in place.
"""
import argparse
import csv
import sys
import types
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "fair-chance")]
sys.modules.setdefault("openpyxl", types.ModuleType("openpyxl"))  # reach.py imports it for another page
import buzz_clustering as bc  # noqa: E402
import gap_shrink as gs  # noqa: E402
import gulf_ascent as ga  # noqa: E402
import score  # noqa: E402
from reach import KEEPS, NO_ROOM, UNKNOWN, deal, judge, levels, same  # noqa: E402


def buzz_clustering(norway, _):
    tags, groups = bc.load(norway.parent), []
    for a, b in bc.PAIRS:
        groups.append(np.array([w for x, y in ((b, a), (a, b)) for w in bc.windows(tags[x], tags[y], Counter())], dtype=int))

    def forecasts(cues):
        """Counts of the 60 neighbours, and how many of them had the cue, from the other deployments."""
        new = [np.column_stack([g[:, :2], c, g[:, 3:]]) for g, c in zip(groups, cues)]
        return [bc.predict(g, np.vstack([n for n in new if n is not new[i]])) for i, g in enumerate(new)]

    def gain(preds, cues):
        return float(np.mean([bc.score(bc.loss(g, 240 * p[:, :4]) - bc.loss(g, bc.adjust(p, c)))
                              for g, p, c in zip(groups, preds, cues)]))
    real = [g[:, 2] for g in groups]
    preds = forecasts(real)
    rival = float(np.mean([bc.score(bc.loss(g, 240 * p[:, :4])) for g, p in zip(groups, preds)]))
    seen = [sum(map(len, groups)), rival, rival - gain(preds, real)]

    knows = [np.isin(g[:, 5], (0, 3)).astype(int) for g in groups]
    full = [np.column_stack([p[:, :4], 0 * p[:, 4]]) for p in preds]  # q = 0, so the whole step is taken
    top = gain(full, [2 * k - 1 for k in knows])
    dealt = []
    for g, p, c in zip(groups, preds, real):
        better = bc.loss(g, bc.adjust(p, 0 * c)) - bc.loss(g, bc.adjust(p, 0 * c + 1))
        new = np.zeros_like(c)
        new[np.argsort(-better, kind="stable")[:c.sum()]] = 1
        dealt.append(new)
    any_cue, this_cue = gain(forecasts(knows), knows), gain(forecasts(dealt), dealt)
    print(f"  q as published: any cue {gain(preds, knows):.6f}, this cue {gain(preds, dealt):.6f}")
    print(f"  bound with the whole step in every window {top:.6f}")
    print("  any cue per deployment:", *(f"{bc.score(bc.loss(g, 240 * p[:, :4]) - bc.loss(g, bc.adjust(p, k))):.4f}"
                                         for g, p, k in zip(groups, forecasts(knows), knows)))
    print("  cue on / equal minutes / windows:", *(f"{c.sum()}/{k.sum()}/{len(c)}" for c, k in zip(real, knows)))
    return ["2166", ".535216", ".536101"], seen, any_cue, this_cue, f"script; no yes/no cue can pass {top:.4f}"


def gap_shrink(norway, _):
    with redirect_stdout(StringIO()):
        data = np.array(list(gs.sample(gs.read(norway))), dtype=float)[:, :-1]
    pair, y, cue = data[:, 0], data[:, 4], data[:, -1]
    base = gs.score(data, None)[0]

    def mean(v):
        return float(np.mean([v[pair == p].mean() for p in gs.PAIRS]))

    def gain(v):
        return mean(base - gs.score(data, v)[0])
    miss = np.empty(len(y))  # the scorer keeps only the size of the error, the deal needs its sign
    for p in gs.PAIRS:
        test, x = pair == p, data[:, 5:-1]
        m, s = x[~test].mean(0), x[~test].std(0)
        z = (x - m) / np.where(s > 0, s, 1)
        w = np.linalg.solve(z[~test].T @ z[~test] + np.eye(z.shape[1]), z[~test].T @ (y[~test] - y[~test].mean()))
        miss[test] = y[test] - y[~test].mean() - z[test] @ w
    assert np.allclose(abs(miss), base)
    split = levels(miss, (0, 1))
    larger, smaller = (gain(deal(cue, miss, pair, s)) for s in (1, -1))
    print(f"  this cue on the largest misses {larger:.4f}, on the smallest, as the page predicted, {smaller:.4f}")
    print(f"  any cue: on in {int(split.sum())} of {len(y)}; spread of the misses {miss.std():.1f} m/min")
    print("  gain per pair, any cue:", *(f"{(base - gs.score(data, split)[0])[pair == p].mean():.2f}" for p in gs.PAIRS))
    return (["1755", "37.4235", "37.4326"], [len(y), mean(base), mean(gs.score(data, cue)[0])], gain(split),
            max(larger, smaller), "script")


def gulf_ascent(norway, report):
    train = [c for tags in ga.norway(norway).values() for c in ga.cases(tags)]
    w, rows = ga.fit(train), ga.cases(ga.gulf(report))
    minutes = defaultdict(list)
    for c in rows:
        minutes[c.b, c.id].append(c)
    size = Counter(b for b, _ in minutes)

    def marks(on):
        """Brier gain with the cue on in the rows of `on`, by the page's own scorer."""
        a, b = ga.score([replace(c, mark=i in on) for i, c in enumerate(rows)], w)
        return float(a - b)

    def best(pool):
        """The rows of `pool` in the order in which one more mark gains most. Exact, see the plan."""
        steps, index = [], defaultdict(list)
        for i in pool:
            index[rows[i].b, rows[i].id].append(i)
        for key, some in index.items():
            p = [float(ga.expit(np.dot(c.x, w))) for c in minutes[key]]
            drop = {i: float(ga.expit(np.dot(rows[i].x, w)) - ga.expit(np.dot(rows[i].x, w) - .4)) / len(p) for i in some}
            miss, y = np.mean(p) - rows[some[0]].y, rows[some[0]].y
            for i in sorted(some, key=lambda i: drop[i], reverse=y == 0):
                steps.append(((miss ** 2 - (miss - drop[i]) ** 2) / size[key[0]], i))
                miss -= drop[i]
        return [i for _, i in sorted(steps, key=lambda s: -s[0])]

    def dealt(key):
        pools = defaultdict(list)
        for i, c in enumerate(rows):
            pools[key(c)].append(i)
        return marks({i for v in pools.values() for i in best(v)[:sum(rows[i].mark for i in v)]})
    base, updated = ga.score(rows, w)
    any_cue = marks({i for i, c in enumerate(rows) if not c.y})
    this_cue = dealt(lambda c: 0)
    calm = sum(not c.y for c in rows)
    print(f"  marked rows {sum(c.mark for c in rows)} of {len(rows)}; {calm} rows belong to minutes without a rise")
    print(f"  marks kept for each whale {dealt(lambda c: c.b):.6f}, for each ordered pair {dealt(lambda c: (c.a, c.b)):.6f}")
    print(f"  every row marked {marks(set(range(len(rows)))):.6f}")
    for b in sorted(size):
        mine = [replace(c, mark=not c.y) for c in rows if c.b == b]
        print(f"  any cue, listener {b}: {np.subtract(*ga.score(mine, w)):.6f}")
    return ["429", ".091970", ".094908"], [len(minutes), base, updated], any_cue, this_cue, "script; both are exact"


PAGES = {"buzz-clustering": buzz_clustering, "gap-shrink": gap_shrink, "gulf-ascent": gulf_ascent}


def shares(codes, verdicts):
    """As at the end of reach.py: the T-1467 shares with `no room` counted like an unreachable pass rule."""
    by, sizes = defaultdict(list), {}
    for page, s in score.read(score.HERE / "sample.csv").items():
        if s["use"] != "pilot":
            new = verdicts.get(page[:-3], KEEPS)
            row = dict(codes[page], ceiling="yes") if new == NO_ROOM else codes[page]
            by[s["stratum"]].append(UNKNOWN if new == UNKNOWN else score.verdict(row))
            sizes[s["stratum"]] = int(s["stratum_pages"])
    print("  ", dict(Counter(verdicts.values())), dict(Counter(v for x in by.values() for v in x)))
    tests = set(score.VERDICTS[:5])
    for name, top in [(v, {v}) for v in score.VERDICTS[:5]] + [("the last two", {score.UNFAIR, score.UNKNOWN})]:
        print("     {:24s} {:.1%} ({:.1%} to {:.1%})".format(name, *score.share(by, sizes, top, tests)))
    print("     reading:", score.reading(by, sizes)[2])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("norway", type=Path)
    ap.add_argument("report", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    codes = {**score.read(score.HERE / "first.csv"), **score.read(score.HERE / "corrected.csv")}
    with (HERE / "reach.csv").open(newline="", encoding="utf-8") as f:
        old = {r["page"]: r for r in csv.DictReader(f)}
    table = []
    for page, run in PAGES.items():
        print(page)
        published, seen, any_cue, this_cue, how = run(args.norway, args.report)
        if not same(published, seen):
            raise SystemExit(f"{page}: published {published}, replayed {seen}")
        want, found = score.plausible(codes[page + ".md"]), [judge(g, score.plausible(codes[page + ".md"])) for g in (any_cue, this_cue)]
        if page == "gap-shrink":  # a fitted weight: a near miss is not proven
            found = [UNKNOWN if .9 * want < g < want else v for g, v in zip((any_cue, this_cue), found)]
        table.append(dict(page=page, plausible=f"{want:.6g}", found_80=codes[page + ".md"]["mde"], published=" ".join(published),
                          replayed=" ".join(f"{x:.6g}" for x in seen), any_cue=f"{any_cue:.6g}", share=f"{want / any_cue:.2f}",
                          this_cue=f"{this_cue:.6g}", any_verdict=found[0], this_verdict=found[1], basis=how))
        print("  " + " | ".join(table[-1].values()))
        for size, name in ((0, "smaller"), (2, "larger")):
            other = score.plausible(codes[page + ".md"], size)
            print(f"  at the {name} size of T-1467, {other:.6g}: {judge(any_cue, other)}, {judge(this_cue, other)}")
    for col, name in (("any_verdict", "any cue"), ("this_verdict", "this cue")):
        before = {p: r[col] for p, r in old.items()}
        print(f"\n{name}\n  as published")
        shares(codes, before)
        print("  with the three rows")
        shares(codes, {**before, **{r["page"]: r[col] for r in table}})
    if args.out:
        with args.out.open("w", newline="", encoding="utf-8") as f:
            out = csv.DictWriter(f, table[0], lineterminator="\n")
            out.writeheader()
            out.writerows(table)


if __name__ == "__main__":
    main()
