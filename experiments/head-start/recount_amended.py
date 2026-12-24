"""Second count of the corrections in amendment.md, in plain Python. Shares no code with head_start.py or amended.py.

recount_amended.py clall.txt
"""
import os
import random
import sys
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor
from statistics import mean, pstdev

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recount as rc

WORLDS = 500


def weights(whales, lengths):
    S = {w["tag"]: sum((v - mean(lengths[w["tag"]])) ** 2 for v in lengths[w["tag"]]) if lengths[w["tag"]] else 0 for w in whales}
    f = {t: max(len(lengths[t]) - 1, 0) for t in S}
    V = sum(S.values()) / sum(f.values())
    return {t: (f[t] + 4) * V / (S[t] + 4 * V) for t in S}


def fit(dates, rows, lengths):
    return rc.slope(dates, rows, lengths, weights([w for _, ws in dates for w in ws], lengths))


def forecast(dates, rows, lengths, every):
    a, b = [], []
    for k, (_, whales) in enumerate(dates):
        others, theirs = dates[:k] + dates[k + 1:], rows[:k] + rows[k + 1:]
        if not any(rows[k]):
            continue
        g = fit(others, theirs, lengths)
        known = [(x, lengths[w["tag"]][h]) for (_, ws), per in zip(others, theirs) for w, mine in zip(ws, per) for h, x in mine]
        for w, mine in zip(whales, rows[k]):
            past = []
            for h, x in mine:  # in the order of the day
                y = lengths[w["tag"]][h]
                use = past or (known if every else None)
                if use:
                    mx, my = mean(u[0] for u in use), mean(u[1] for u in use)
                    a.append((y - my) ** 2 / 3600)
                    b.append((y - my - g * (x - mx)) ** 2 / 3600)
                past.append((x, y))
    return f"own history {mean(a):.2f}, with the head start {mean(b):.2f}, {len(a)} hunts"


def world(dates, share, longer, rng):
    """New dates whose runs hold their own made-up clicks."""
    out = []
    for date, whales in dates:
        new = []
        for w in whales:
            runs = [dict(r, source=r) for r in w["runs"]]
            hunts = [r for r in runs if r["hunt"]]
            for r, k in zip(hunts, dealt_order(hunts, rng)):
                r["source"] = w["hunts"][k]
            for r in hunts:
                r["length"] = r["start"] + r["source"]["own"][-1] - r["source"]["start"] - r["start"]
            new.append(dict(tag=w["tag"], runs=runs, hunts=hunts, starts=w["starts"]))
        for s, i, r in sorted(((r["start"], i, r) for i, w in enumerate(new) for r in w["hunts"]), key=lambda q: q[0]):
            leads = [q for j, c in enumerate(new) if j != i for q in [ahead(c, s)] if q]
            if leads and rng.random() < share:
                _, companion = min(leads, key=lambda q: q[0])
                goal = laid(companion)[-1] + rng.uniform(0, 300) - s
                if 600 <= goal <= r["room"] and (longer or goal < r["length"]):
                    if goal > r["length"]:
                        r["clicks"] = laid(r) + [s + r["length"] + q for q in range(1, int(goal - r["length"]) + 1)]
                    r["clicks"] = laid(r)[:bisect_right(laid(r), s + goal)] + [s + goal]
                    r["length"] = goal
        out.append((date, new))
    return out


def laid(run):
    """The made-up clicks of a run, laid out when first needed."""
    if "clicks" not in run:
        source = run["source"]
        run["clicks"] = [run["start"] + c - source["start"] for c in source["own"]]
    return run["clicks"]


def dealt_order(hunts, rng):
    order, free = list(range(len(hunts))), [k for k, r in enumerate(hunts) if r["length"] <= r["room"]]
    size = [r["length"] for r in hunts]
    if len(free) > 1:
        for _ in range(30 * len(free)):
            a, b = rng.choice(free), rng.choice(free)
            if size[order[a]] <= hunts[b]["room"] and size[order[b]] <= hunts[a]["room"]:
                order[a], order[b] = order[b], order[a]
    return order


def ahead(companion, s):
    k = bisect_right(companion["starts"], s) - 1
    if k < 0:
        return None
    run = companion["runs"][k]
    if not run["seen"] or run["bad_start"] or s - run["start"] > 3600:
        return None
    clicks = laid(run)
    return (s - run["start"], run) if s - clicks[bisect_right(clicks, s) - 1] <= 60 else None


def read(dates):
    rows, lengths = [], {}
    for _, whales in dates:
        per = []
        for i, w in enumerate(whales):
            lengths[w["tag"]] = [r["length"] for r in w["hunts"]]
            mine = []
            for h, r in enumerate(w["hunts"]):
                leads = [q[0] for j, c in enumerate(whales) if j != i for q in [ahead(c, r["start"])] if q]
                if leads:
                    mine.append((h, min(leads)))
            per.append(mine)
        rows.append(per)
    return rows, lengths


def build(job):
    date, whales = rc.build(*job, 0)
    for w in whales:
        for r in w["runs"]:
            r["own"] = w["t"][bisect_left(w["t"], r["start"]):bisect_right(w["t"], r["end"])]
    return date, whales


def load(path):
    """Every date is built once, each by its own process."""
    lines = rc.CLOCKS.split("\n")[1:-1]
    clicks = rc.load(path, {x for l in lines for x in l.split()[2::2]})
    with ProcessPoolExecutor() as pool:
        return list(pool.map(build, [({t: clicks[t] for t in l.split()[2::2]}, l) for l in lines]))


READY = {}  # the dates, handed to each process once


def ready(dates):
    READY["dates"] = dates


def planted(job):
    seen, longer, share = job
    rng, got, n = random.Random(f"{longer} {share}"), [], []
    for _ in range(WORLDS):
        new = world(READY["dates"], share, longer, rng)
        r, l = read(new)
        got.append(fit(new, r, l))
        n.append(sum(len(m) for per in r for m in per))
    return (f"  {'sooner or later' if longer else 'sooner only    '} {share:4.0%}  {mean(n):5.1f}  {mean(got):+.3f}  {pstdev(got):.3f}  "
            f"{mean(b >= seen for b in got):6.1%}")


def main():
    dates = load(sys.argv[1])
    lengths = {w["tag"]: [r["length"] for r in w["hunts"]] for _, ws in dates for w in ws}
    rows = [rc.rows_of(ws) for _, ws in dates]
    seen = fit(dates, rows, lengths)
    print(f"slope seen {seen:+.6f}")
    print("without each date: " + ", ".join(
        f"{d} {fit(dates[:k] + dates[k + 1:], rows[:k] + rows[k + 1:], lengths):+.3f}"
        for k, (d, _) in enumerate(dates) if any(len(m) > 1 for m in rows[k])))
    print("no forecast for a first row: " + forecast(dates, rows, lengths, False))
    print("first rows from other dates: " + forecast(dates, rows, lengths, True))
    print(f"planted effects, {WORLDS} worlds a line: rows, slope, sd, as high as seen or more")
    with ProcessPoolExecutor(initializer=ready, initargs=(dates,)) as pool:
        for line in pool.map(planted, [(seen, longer, share) for longer in (False, True) for share in (0, .25, .5, .75, 1)]):
            print(line)


if __name__ == "__main__":
    main()
