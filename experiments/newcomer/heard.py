"""Post hoc, after review of #1760: is a "newcomer" new, and has a "leaver" gone silent?

  heard.py

The planned score reads vertical-minutes.csv, which has a row only when a depth could be computed. heading-windows.csv
shows the same whales, under the same numbers, in 30 s windows with at least 12 clicks. Here a whale counts as heard in
a minute if either table has it. The plan and score.py are unchanged.
"""
import csv, math, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np

import score
from score import ADEON, STEEP, Data, chance, describe, effects, interval, show


def tables():
    depth, heard, reach, length, day = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(set)), {}, {}, {}
    for r in csv.DictReader(open(ADEON / "heading-windows.csv")):
        k, w = r["recording"], int(r["whale"])
        heard[k][w].add(int(r["window"]) // 2)
        reach[k, w] = float(r["range"])
    for r in csv.DictReader(open(ADEON / "vertical-minutes.csv")):
        k, w = r["recording"], int(r["whale"])
        depth[k][w][int(r["minute"])] = float(r["depth"])
        heard[k][w].add(int(r["minute"]))
        reach[k, w], length[k], day[k] = float(r["range"]), int(r["minutes"]), r["station_day"]
    apart = {(r["recording"], *sorted((int(r["whale_a"]), int(r["whale_b"])))) for r in csv.DictReader(open(ADEON / "heading-pairs.csv"))}
    return depth, heard, reach, length, day, apart


def without():
    """The planned rows. Out: cases whose newcomers had all been heard before, and leavers still heard in the next minute."""
    depth, heard, _, length, _, apart = tables()
    kept, count = [], defaultdict(int)
    rows = iter(score.read("second"))
    for k, whales in depth.items():
        for w, y in whales.items():
            for m in range(1, length[k] - 1):
                if m - 1 not in y or m not in y:
                    continue
                came = [v for v, x in whales.items() if v != w and min(x) == m]
                sure = [v for v in came if (k, *sorted((v, w))) in apart]
                if came and not sure:
                    continue
                r = next(rows)
                assert (r["rec"], r["m"], r["came"]) == (k, m, bool(sure))
                old = bool(sure) and all(min(heard[k][v]) < m for v in sure)
                still = r["left"] and m + 1 in heard[k][w]
                count["cases"] += r["came"]
                count["cases, every newcomer heard before"] += old
                count["leavers"] += r["left"]
                count["leavers, still heard"] += still
                count["leavers after an arrival"] += r["left"] and r["came"]
                count["leavers after an arrival, still heard"] += still and r["came"]
                if not old and not still:
                    kept.append(r)
    return kept, count


def again():
    """The planned rules with "heard" read from both tables. A resident still needs a depth in minutes m - 1 and m."""
    depth, heard, reach, length, day, apart = tables()
    rows = []
    for k, whales in depth.items():
        for w, y in whales.items():
            for m in range(1, length[k] - 1):
                if m - 1 not in y or m not in y:
                    continue
                came = [v for v, x in heard[k].items() if v != w and min(x) == m]
                sure = [v for v in came if (k, *sorted((v, w))) in apart]
                if came and not sure:
                    continue
                rows.append(dict(rec=k, day=day[k], m=m, five=length[k] == 5, came=bool(sure), depth=y[m], last=y[m] - y[m - 1],
                                 range=reach[k, w], others=sum(v != w and m - 1 in x for v, x in heard[k].items()), age=min(m - min(heard[k][w]), 4),
                                 left=m + 1 not in heard[k][w], move=y[m + 1] - y[m] if m + 1 in y else math.nan,
                                 near=bool(sure) and float(np.mean([reach[k, v] for v in sure])) < reach[k, w]))
    return rows


def run(name):
    d = Data(dict(planned=lambda: score.read("second"), without=lambda: without()[0], again=again)[name]())
    e = effects(d)
    return d, e, interval(d), chance(d, e)


def main():
    for what, n in without()[1].items():
        print(f"{what}: {n}")
    rows = [r for r in score.read("second") if r["came"]]
    print(f"arrival minutes {len({(r['rec'], r['m']) for r in rows})} in {len({r['rec'] for r in rows})} recordings, "
          f"{sum(r['day'].startswith('ble') for r in rows)} of {len(rows)} cases from Blake Escarpment")
    size = np.abs([r["move"] for r in rows if not math.isnan(r["move"])])
    print(f"depth change of one resident after an arrival, either way: mean {size.mean():.0f} m, median {np.median(size):.0f} m\n")
    names = {"planned": "As planned", "without": "Without those cases and leavers", "again": "Heard in either table"}
    with ProcessPoolExecutor(3) as pool:
        for name, (d, e, (q, got), (low, high, _)) in zip(names, pool.map(run, names)):
            describe(d, names[name])
            show(d, e, q, got)
            print("  dealt out again, p low / high:", ", ".join(f"{n} {a:.3f} / {b:.3f}" for n, a, b in zip(("farther", "nearer", "any", "depth"), low, high)))
            print("  by the plan's words:", " | ".join(score.reading(e, q, low, high, int((d.came & ~d.near).sum()))), "\n")


if __name__ == "__main__":
    main()
