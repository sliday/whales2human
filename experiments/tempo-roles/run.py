"""Within-tag role comparison on one pinned version of Assayag et al."""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median
import sys


def read(source, variant):
    if sha256(source.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Wrong S19A version")
    use = {2014: "sw106a sw114b sw119a", 2015: "sw061b sw078a sw085a sw090a sw091b sw097a sw100b",
           2016: "sw103a sw115b sw134a"}
    tags = {t: date(y, 1, 1)+timedelta(days=int(t[2:5])-1)
            for y, values in use.items() for t in values.split()}
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    nviews = Counter(tag[:5] for tag in {r["Tag"] for r in rows})
    unique = defaultdict(list)
    stats = Counter()
    for r in rows:
        t = r["Tag"]
        if t not in tags or (variant == "single" and nviews[t[:5]] > 1):
            stats["off panel"] += 1
            continue
        n = int(r["nClicks"])
        if not 3 <= n <= 10 or not all(r[k] for k in ("guy_coda_type", "Unit", "REC")):
            stats["form"] += 1
            continue
        gaps = tuple(Decimal(r.get(f"ICI{j}") or 0).quantize(Decimal("1e-7")) for j in range(1, n))
        if not all(g.is_finite() and g > 0 for g in gaps):
            stats["invalid"] += 1
            continue
        unique[t, gaps].append(r)
    visits = defaultdict(lambda: defaultdict(lambda: {0: defaultdict(list), 1: defaultdict(list)}))
    for (tag, gaps), group in unique.items():
        if len(group) != 1:
            stats["repeated"] += len(group)
            continue
        r = group[0]
        whale, flag = int(r["Whale"] or 0), r["Focal"]
        if flag == "1.0" and whale == 1:
            role = 1
        elif flag == "0.0" and whale > 1 and (variant != "second" or whale == 2):
            role = 0
        else:
            stats["role screen"] += 1
            continue
        key = (tags[tag], tag, r["Unit"])
        label = (r["guy_coda_type"], len(gaps)+1)
        visits[key][r["REC"]][role][label].append(sum(gaps))
        stats["focal" if role else "outside"] += 1
        stats["clicks"] += len(gaps)+1
    print("screen", variant, stats, "groups", len(visits), "excerpts", sum(map(len, visits.values())))
    return visits


def agree(x, y):
    return 0.5 if x*y == 0 else int(x*y > 0)


def evaluate(visits, center, guard):
    scores = defaultdict(dict)
    stats = Counter()
    used = set()
    for key, recs in sorted(visits.items()):
        for a, b in combinations(sorted(recs), 2):
            stats["possible pairs"] += 1
            def changes(role):
                left, right = recs[a][role], recs[b][role]
                return {k: center(left[k])-center(right[k]) for k in sorted(left.keys() & right.keys())}
            focal, others = changes(1), changes(0)
            if not focal or not others:
                stats["no overlap for one role"] += 1
                continue
            cross, matched, own = [], [], []
            for x, y in product(focal, others):
                if x == y or (guard and x[1] == y[1]):
                    continue
                q = agree(focal[x], others[y])
                cross.append(q)
                used.update((key, f, r, label) for f in (a, b) for r, label in ((1, x), (0, y)))
                if y in focal:
                    matched.append(q)
                    own.append(agree(focal[x], focal[y]))
                if "--cases" in sys.argv:
                    print("case", key[1], a, b, x, y, q, own[-1] if y in focal else "-")
            if cross:
                scores["cross"][key[0], a, b] = cross
            else:
                stats["no allowed form pair"] += 1
            if matched:
                scores["matched"][key[0], a, b] = matched
                scores["within"][key[0], a, b] = own
                scores["cross-minus-within"][key[0], a, b] = [x-y for x, y in zip(matched, own)]
    print("pairs", stats, "used calls", sum(len(visits[k][f][r][x]) for k, f, r, x in used),
          "clicks", sum(len(visits[k][f][r][x])*x[1] for k, f, r, x in used))
    for name in ("cross", "matched", "within", "cross-minus-within"):
        pairs = scores[name]
        by_day = defaultdict(list)
        raw = []
        for (d, a, b), seq in sorted(pairs.items()):
            by_day[d].append(mean(seq))
            raw.extend(seq)
        daily = [mean(s) for s in by_day.values()]
        if not daily:
            print(name, "no support")
            continue
        omissions = [mean(daily[:j]+daily[j+1:]) for j in range(len(daily)) if len(daily) > 1]
        print(name, len(by_day), len(pairs), len(raw),
              *(f"{z:.9f}" for z in (mean(daily), mean(map(mean, pairs.values())), mean(raw))),
              "omit", min(omissions, default=None), max(omissions, default=None), "totals", Counter(raw))
        if name == "cross" and center == median:
            for (d, series), value in zip(by_day.items(), daily):
                print("day", d, len(series), f"{value:.9f}")


for panel in ("all", "second", "single"):
    sessions = read(Path(sys.argv[1]), panel)
    for statistic in (median, mean):
        for different in (False, True):
            print(panel, statistic.__name__, int(different))
            evaluate(sessions, statistic, different)
