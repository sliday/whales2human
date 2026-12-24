"""Usage: python3 -I check_planted.py TRAINS checks|power [--procs N]

Before the freeze: the checks of sections 7 and 8 that can stop a verdict, on planted sets of cells 980 to 995, which the
plan does not use. "checks" runs each check as planned, where it must pass, and with a fault made on purpose, where it
must fail. "power" repeats the shares of the plan's power tables with new seeds.
"""

import argparse
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt
import limit
import verdict

Cell = limit.Cell
_JOB = {}


# ---------------------------------------------------------------- faults

rebuild, memory, nearest_whales = limit.rebuild, bt.memory, limit.nearest_whales


def late_by_one(t, off, source, hear, waves, late, *rest):
    return rebuild(t, off, source, hear, waves, late + 1, *rest)


def early(t, off, source, hear, waves, late, *rest):
    return rebuild(t, off, source, hear, waves, -late, *rest)


def no_push(t, *_):
    return t.copy()


def last_heard(t, off, ways, hear, move, eps):
    """The last whale heard pushes instead of the nearest."""
    by = nearest_whales(t, off, ways, hear, move, eps)
    for b in np.flatnonzero(np.diff(hear.off)):
        part = slice(off[b], off[b + 1])
        by[part] = np.where(by[part] >= 0, hear.who[hear.off[b + 1] - 1], -2)
    return by


def no_memory(minutes):
    """r without the products of changes one or more clicks apart."""
    return memory(minutes) * (np.arange(bt.LAGS + 1) == 0)


def no_memory_at_all(minutes):
    return 0 * memory(minutes)


FAULTS = {
    "delay 1 s too long": (limit, "rebuild", late_by_one),
    "delay with the wrong sign": (limit, "rebuild", early),
    "push never made": (limit, "rebuild", no_push),
    "wrong pusher": (limit, "nearest_whales", last_heard),
    "r only at zero clicks apart": (bt, "memory", no_memory),
    "r left out": (bt, "memory", no_memory_at_all),
}


def start(trains):
    _JOB["encounters"] = bt.load(trains)


def job(cell, i, fault):
    if not fault:
        return limit.one_set(_JOB["encounters"], cell, i)
    module, name, broken = FAULTS[fault]
    right, encounters = getattr(module, name), _JOB["encounters"]
    setattr(module, name, broken)
    try:
        return limit.one_set([e._replace(r=bt.memory(e.minutes)) for e in encounters], cell, i)
    finally:
        setattr(module, name, right)


def sets(pool, cell, fault=""):
    """The table of a cell, by column."""
    rows = list(pool.map(job, [cell] * cell.sets, range(cell.sets), [fault] * cell.sets))
    return {name: np.array([float(x if x != "" else "nan") for x in y])
            for name, y in zip(limit.HEAD, zip(*rows, strict=True), strict=True)}  # fmt: skip


# ---------------------------------------------------------------- checks


def say(name, got, want):
    print(f"  {'ok ' if got == want else 'BAD'} {name}: {'passes' if got else 'fails'}", flush=True)
    return got == want


def checks(pool):
    good, x = [], {}
    for number, (new, size) in {1: (980, 3), 2: (981, 3.75), 3: (982, 4)}.items():
        x[number] = sets(pool, Cell(new, 200, size, source="clicks"))
        share, (want, _) = verdict.low_beats(x[number], "published").mean(), verdict.ANCHOR[number]
        print(f"anchor {size} ms: {100 * share:.1f}%, published {100 * want:.1f}%")
    x[21] = sets(pool, Cell(983, 50, 0))
    for name, (want, tolerance) in verdict.NO_PUSH.items():
        print(f"no push, {name}: mean {x[21][name].mean():+.4f}, published {want:+.4f}, tolerance {tolerance}")
    first = verdict.first_checks(x)
    good += [say(name, passed, True) for name, passed in first.items()]

    fault = "delay 1 s too long"
    bad = {**x, 3: sets(pool, Cell(982, 100, 4, source="clicks"), fault)}
    print(f"anchor 4 ms, {fault}: {100 * verdict.low_beats(bad[3], 'published').mean():.1f}%")
    good.append(say(f"anchor with {fault}", verdict.first_checks(bad)["anchor"], False))
    # the nearest-only half is too coarse to see the smaller fault in r; the pooled half sees both
    for fault, seen in (("r only at zero clicks apart", (False, True)), ("r left out", (False, False))):
        bad = {**x, 21: sets(pool, Cell(983, 50, 0), fault)}
        got = verdict.first_checks(bad)
        for name, half, want in zip(verdict.NO_PUSH, ("no push, pooled", "no push, nearest only"), seen, strict=True):
            print(f"no push, {fault}, {name}: mean {bad[21][name].mean():+.4f}")
            good.append(say(f"{half}, with {fault}", got[half], want))

    late, now = Cell(984, 48, 12, 2, receipt=True, told="delay"), Cell(985, 50, 12, receipt=True, told="delay")
    x[20], x[22] = sets(pool, late), sets(pool, now)
    print(f"told the delay: medians {np.median(x[20]['told']):+.1f} and {np.median(x[22]['told']):+.1f}")
    good.append(say("told the delay", verdict.told_holds(x[20]["told"], x[22]["told"]), True))
    good.append(say("receipt, every whale", verdict.receipt_holds(x, (20, 22)), True))
    print(f"  largest receipt {max(np.max(x[c]['receipt_s']) for c in (20, 22)):.1e} s")
    for fault in ("delay 1 s too long", "delay with the wrong sign", "push never made"):
        bad = {20: sets(pool, late, fault)}
        print(f"told the delay, {fault}: median {np.median(bad[20]['told']):+.1f}, receipt {bad[20]['receipt_s'].max():.1e} s")
        good.append(say(f"told the delay, {fault}", verdict.told_holds(bad[20]["told"], x[22]["told"]), False))
        good.append(say(f"receipt, {fault}", verdict.receipt_holds(bad, (20,)), False))

    x[40] = sets(pool, Cell(986, 48, 12, 2, who="wrong"))
    print("wrong whales: medians " + ", ".join(f"{np.median(x[c][f'{r}_pooled']):+.1f} ({r}, {name})"
          for r in ("published", "recomputed") for c, name in ((40, "12 ms"), (21, "no push"))))  # fmt: skip
    good.append(say("wrong whales", verdict.wrong_whales_hold(x), True))
    x[40] = sets(pool, Cell(986, 48, 12, 0))
    good.append(say("wrong whales, but the right ones pushed without a delay", verdict.wrong_whales_hold(x), False))
    x[40] = sets(pool, Cell(986, 48, 12, 2))  # a blind spot, printed and not judged: this check stops no verdict
    print(f"  the right whales at 2 s: medians {np.median(x[40]['published_pooled']):+.1f} (published), "
          f"{np.median(x[40]['recomputed_pooled']):+.1f} (recomputed); 'wrong whales' would say "
          f"{'passes' if verdict.wrong_whales_hold(x) else 'fails'}")  # fmt: skip

    one = Cell(987, 100, 5, who="nearest", receipt=True, told="whale")
    x[24], x[8] = sets(pool, one), sets(pool, Cell(988, 100, 5, receipt=True))
    print(f"told the whale: medians {np.median(x[24]['told']):+.1f} and {np.median(x[8]['recomputed_pooled']):+.1f}")
    good.append(say("told the whale", verdict.told_holds(x[24]["told"], x[8]["recomputed_pooled"]), True))
    good.append(say("receipt, nearest and every whale", verdict.receipt_holds(x, (8, 24)), True))
    print(f"  largest receipt {max(np.max(x[c]['receipt_s']) for c in (8, 24)):.1e} s")
    for fault in ("push never made", "wrong pusher"):
        bad = {24: sets(pool, one, fault)}
        print(f"told the whale, {fault}: median {np.median(bad[24]['told']):+.1f}, receipt {bad[24]['receipt_s'].max():.1e} s, "
              f"clicks with another pusher {bad[24]['other_pusher'].sum():.0f}")  # fmt: skip
        good.append(say(f"told the whale, {fault}", verdict.told_holds(bad[24]["told"], x[8]["recomputed_pooled"]), False))
        good.append(say(f"receipt, {fault}", verdict.receipt_holds(bad, (24,)), False))
    return all(good)


def power(pool):
    """Shares with new seeds beside those of the plan's tables. Differences are in standard errors of the two together."""
    good = True
    for name, cell, low, n, count in (
        ("4.5 ms, 1 s", Cell(989, 200, 4.5, 1), 23, 472, verdict.low_beats),
        ("4.5 ms, 2 s", Cell(990, 200, 4.5, 2), 114, 472, verdict.low_beats),
        ("4.5 ms, 0.5 s", Cell(991, 200, 4.5, 0.5), 3, 200, verdict.low_beats),
        ("4.5 ms, no delay", Cell(992, 200, 4.5), 1, 800, verdict.low_beats),
        ("5 ms, every whale, missed by both", Cell(993, 200, 5), 0, 472, verdict.missed),
        ("5 ms, nearest whale, missed by both", Cell(994, 200, 5, who="nearest"), 108, 172, verdict.missed),
        ("4 ms, nearest whale, missed by both", Cell(995, 100, 4, who="nearest"), 69, 100, verdict.missed),
    ):
        k = int(count(sets(pool, cell)).sum())
        both = (k + low) / (cell.sets + n)
        error = (both * (1 - both) * (1 / cell.sets + 1 / n)) ** 0.5
        z = (k / cell.sets - low / n) / error if error else 0.0
        good &= abs(z) < 3
        print(f"  {name}: {k} of {cell.sets}, {100 * k / cell.sets:.1f}%; plan {100 * low / n:.1f}%; z {z:+.1f}", flush=True)
    return good


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trains", type=Path)
    ap.add_argument("part", choices=("checks", "power"))
    ap.add_argument("--procs", type=int, default=int(os.environ.get("W2H_JOBS", 1)))
    args = ap.parse_args()
    start(args.trains)
    job(Cell(999, 1, 5, who="nearest", receipt=True, told="whale"), 0, "")  # compile once, not in every worker
    job(Cell(999, 1, 5, 1, told="delay"), 0, "")
    with limit.workers(args.procs, start, args.trains) as pool:
        good = checks(pool) if args.part == "checks" else power(pool)
    print("PASS" if good else "FAIL")
    return int(not good)


if __name__ == "__main__":
    sys.exit(main())
