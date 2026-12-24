"""Added in review of T-1533, after the score. Changes nothing in the test or its result. Requires numpy and xlrd.

content_test_review.py codas   --data D             codas left out before the pairs are formed, by reason
content_test_review.py intake  --data D --people P  what the reader finds in the human files, group by group (counts only)
content_test_review.py samples --data D --people P  each of the 200 samples behind the headline: statistic and p
content_test_review.py order   --data D --people P  planted answers again, each to the call as it finally stands
content_test_review.py encounters --data D --people P  whales and people again with dates at most three days apart joined
content_test_review.py missing --data D             planted answers as in order, then a share of all codas left out of the table
"""
import argparse
import csv
import glob
import multiprocessing as mp
import os
from collections import Counter
from datetime import date

import numpy as np

import content_data as cd
import content_test as ct

DATES = os.path.join("galapagos-ocean", "extensions", "dominica", "deployments.csv")
MAY = {"sw140": date(2018, 5, 20), "sw143": date(2018, 5, 23)}


def codas(data):
    """Codas by the first reason that leaves them out. The remainder must equal what the test uses."""
    import xlrd
    path = os.path.join(data, "S19A", "s19a.csv")
    table, shape = cd.s19a(path)
    rows = {"S19A": [], "S04": []}
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        n = int(float(r["nClicks"]))
        g = [float(r["ICI%d" % k]) for k in range(1, min(n, 41))]
        rows["S19A"].append(((r["Tag"], r["REC"]), r["Focal"] in ("0.0", "1.0"), n >= 3 and len(g) == n - 1 and min(g) > 0))
    for f in sorted(glob.glob(os.path.join(data, "S04", "*.xls"))):
        name, s = os.path.basename(f)[:-4], xlrd.open_workbook(f).sheet_by_index(0)
        for i in range(1, s.nrows):
            v = s.row_values(i)
            t = [x for x in v[4:] if isinstance(x, float)]
            if t:                                             # a row without any click time is no coda
                rows["S04"].append(((name[:6], name), v[1] in (0.0, 1.0), len(t) >= 3 and min(np.diff(t)) > 0))
    for who, left in (("S19A", table), ("S04", cd.s04(os.path.join(data, "S04"), shape))):
        used = ct.whales(data, who)
        clip = lambda key: who == "S04" and key[1] in cd.SECOND_VIEWS + cd.UNSURE
        good = [key for key, caller, gaps in rows[who] if caller and gaps]
        single = sum(len(a) + len(b) for a, b in left.values())
        final = sum(len(a) + len(b) for _, a, b in used)
        kept = sum(not clip(key) for key in good)
        print(who, "codas listed", len(rows[who]))
        print("  no usable caller mark", sum(not c for _, c, _ in rows[who]))
        print("  unusable intervals", sum(c and not g for _, c, g in rows[who]))
        if who == "S04":
            print("  clips left out, second views and doubted callers", len(good) - kept)
        print("  credited to two wearers", kept - single)
        print("  usable", single)
        if who == "S19A":
            tags = Counter()
            for (tag, _), (a, b) in left.items():
                a, b = (sorted(v, key=lambda r: r[1]) for v in (a, b))
                tags[tag] += len(ct.cues(a, b)) + len(ct.cues(b, a))
            best = {}
            for tag in sorted(tags):
                if tag[:5] not in best or tags[tag] > tags[best[tag[:5]]]:
                    best[tag[:5]] = tag
            here = sum(len(a) + len(b) for (tag, _), (a, b) in left.items() if tag in best.values())
            print("  on a second tag of the date or on a date without a pair", single - here)
        else:
            here = single
        print("  in recordings without a pair", here - final)
        print("  in the recordings scored", final, "in", len(used), "recordings on", len({d for d, _, _ in used}), "dates")
        print("  of these answering a call, the pairs", sum(len(ct.cues(a, b)) + len(ct.cues(b, a)) for _, a, b in used))


def intake():
    """Per group: conversations, speakers with 20 runs or more, runs, and pairs if every speaker is set against the rest."""
    for name in ("map", "icsi", "ami"):
        corpus, (build, unused) = ct.DATA[name]
        for half, groups in (("build", build), ("unused", unused)):
            if not groups:                                    # ICSI was kept whole for the check
                continue
            total = np.zeros(4, int)
            for g in groups:
                pairs = 0
                for talk in corpus[g].values():
                    for me in talk:
                        a = sorted(talk[me], key=lambda r: r[1])
                        b = sorted((r for w in talk if w != me for r in talk[w]), key=lambda r: r[1])
                        pairs += len(ct.cues(a, b)) + len(ct.cues(b, a))
                n = [len(corpus[g]), sum(map(len, corpus[g].values())), sum(len(v) for t in corpus[g].values() for v in t.values()), pairs]
                total += n
                print(name, half, g, *n, sep=",")
            print(name, half, "all %d groups" % len(groups), *total, sep=",")


def in_order(recs, share, rng):
    """ct.answers fixes both sides from the codas as recorded, so a call can answer a coda that is itself replaced.
    Here calls are replaced in the order of time, and each answers what was last heard."""
    names = [x for x, _ in Counter(r[2] for _, a, b in recs for r in a + b).most_common(ct.K - 1)]
    step = 1 + rng.integers(len(names) - 1)
    code = {x: names[(i + step) % len(names)] for i, x in enumerate(names)}
    out = []
    for d, a, b in recs:
        two = [[list(r) for r in sorted(v, key=lambda r: r[1])] for v in (a, b)]
        jobs = [(two[q][k][0], q, k, j) for q in (0, 1) for k, j, _ in ct.cues(two[q], two[1 - q])]
        for _, q, k, j in sorted(jobs):
            if rng.random() < share and two[1 - q][j][2] in code:
                two[q][k][2] = code[two[1 - q][j][2]]
        out.append((d, *([tuple(r) for r in v] for v in two)))
    return out


def incomplete(recs, share, lost, rng):
    """Answers planted among all codas, then each coda is left out of the table with chance `lost`, on both sides."""
    recs = [(d, *([r for r in v if rng.random() >= lost] for v in two)) for d, *two in in_order(recs, share, rng)]
    return [r for r in recs if ct.cues(r[1], r[2]) + ct.cues(r[2], r[1])]


def joined(data, who):
    """Encounter of each date index of ct.whales: dates of one place at most three days apart are one encounter."""
    table, shape = cd.s19a(os.path.join(data, "S19A", "s19a.csv"))
    if who == "S04":
        table = cd.s04(os.path.join(data, "S04"), shape)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), DATES), newline="") as f:
        when = {r["tag"][:5]: date.fromisoformat(r["date"]) for r in csv.DictReader(f)} | MAY
    names = sorted({tag[:5] for tag, _ in table})                  # the numbering of ct.whales
    used = sorted({d for d, _, _ in ct.whales(data, who)}, key=lambda d: when[names[d]])
    out, last = {}, None
    for d in used:
        day = when[names[d]]
        out[d] = max(out.values(), default=-1) + (last is None or (day - last).days > 3)
        last = day
    return out, {d: str(when[names[d]]) for d in used}


def encounters(data):
    """The whale score with encounters in place of dates in the two side statistics that use them.
    The frozen statistic takes a date only as something to allow for, so its value and p cannot move."""
    shapes = {}
    for who in ("S19A", "S04"):
        group, day = joined(data, who)
        recs = ct.whales(data, who)
        size = Counter()
        for d, a, b in recs:
            size[group[d]] += len(ct.cues(a, b)) + len(ct.cues(b, a))
        print(who, len(group), "dates,", len(size), "encounters:",
              "; ".join("+".join(day[d] for d in group if group[d] == g) + " %d pairs" % n for g, n in size.items()))
        shapes[who] = ct.shape_of([(group[d], a, b) for d, a, b in recs])
        big = size.most_common(1)[0][0]
        for name, part in ((who, recs), (who + " without its largest encounter", [r for r in recs if group[r[0]] != big])):
            if not part:
                print(name, "nothing left")
                continue
            e, rng = ct.Events(part), np.random.default_rng(20261222)
            e.day = np.array([group[d] for d in e.day])
            real, beat = ct.scores(e, np.zeros(len(e.size), int)), Counter()
            for _ in range(1999):
                s = ct.scores(e, e.shift(rng))
                beat.update(x for x in real if s[x] >= real[x] - 1e-12)
            print(name, "pairs", e.n, " ".join("%s p %.4f |" % (x, (1 + beat[x]) / 2000) for x in (ct.FROZEN, "across dates", "held-out bits")))
    return shapes["S19A"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["codas", "intake", "samples", "order", "encounters", "missing"])
    p.add_argument("--data", required=True)
    p.add_argument("--people")
    p.add_argument("--draws", type=int, default=200)
    p.add_argument("--procs", type=int, default=2)
    o = p.parse_args()
    if o.what == "codas":
        return codas(o.data)
    if o.what == "missing":
        ct.DATA["S19A"], ct.answers = ct.whales(o.data, "S19A"), incomplete
        for cell, pairs, found in ct.rates([dict(who="S19A", plant=("answers", x, y)) for x in (0.1, 0.125) for y in (0, 0.11, 0.2)], o.draws, o.procs):
            print("answers in %.1f%% of calls, %.0f%% of codas missing: %d pairs, found in %.1f%% of %d samples"
                  % (100 * cell["plant"][1], 100 * cell["plant"][2], pairs, 100 * found[ct.FROZEN], o.draws))
        return
    if not o.people:
        p.error("--people is needed")
    shape = ct.load(o.data, o.people)
    if o.what == "intake":
        print("corpus,half,group,conversations,speakers,runs,pairs")
        return intake()
    size = encounters(o.data) if o.what == "encounters" else shape["S19A"]
    jobs = [(i, dict(who=w, shape=size, strangers=s)) for w in ("map2", "icsi2", "ami2") for s in (False, True) for i in range(o.draws)]
    if o.what == "order":
        ct.answers = in_order
        shares = (0.05, 0.1, 0.125, 0.15)
        jobs = [(i, dict(who="S19A", plant=("answers", x))) for x in shares for i in range(o.draws)]
    with mp.get_context("fork").Pool(o.procs) as pool:        # the workers need the tables already read
        got = pool.map(ct.one, [(cell, i) for i, cell in jobs], chunksize=2)
    if o.what == "samples":
        print("people,strangers,sample,pairs,statistic,p")
        for (i, cell), (q, n, real) in zip(jobs, got):
            print(cell["who"][:-1], int(cell["strangers"]), i, n, "%.3f" % real[ct.FROZEN], "%.2f" % q[ct.FROZEN], sep=",")
    elif o.what == "encounters":
        for k in range(0, len(got), o.draws):
            r, cell = got[k:k + o.draws], jobs[k][1]
            print(cell["who"][:-1], "strangers" if cell["strangers"] else "talking", "in %d groups:" % len(size), "found in %.1f%% of %d samples"
                  % (100 * np.mean([q[ct.FROZEN] <= 0.05 for q, _, _ in r]), len(r)))
    else:
        for x in shares:
            r = [g for (_, cell), g in zip(jobs, got) if cell["plant"][1] == x]
            print("answers in %.1f%% of calls: found in %.1f%% of %d samples" % (100 * x, 100 * np.mean([q[ct.FROZEN] <= 0.05 for q, _, _ in r]), len(r)))


if __name__ == "__main__":
    main()
