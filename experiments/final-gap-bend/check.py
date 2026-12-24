"""Independent whole-table recount using rational times and interval sets."""
import csv
import hashlib
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path


PANEL = set("sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw115b sw133a sw134a".split())
EPS = F(2, 1000)


def q(value):
    try:
        return F(value)
    except ValueError:
        return None


def main(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = dict(enumerate(csv.DictReader(source), 2))
    rec = {i: (r["Tag"].strip(), r["REC"].strip()) for i, r in rows.items()}
    start = {i: q(r["TsTo"]) for i, r in rows.items()}
    duration = {i: q(r["Duration"]) for i, r in rows.items()}
    wearer = {i for i, r in rows.items() if q(r["Focal"]) == 1}
    clicks, intervals = {}, {}
    for i, row in rows.items():
        n, role, label = (q(row[k]) for k in ("nClicks", "Whale", "Focal"))
        if n is None or n.denominator != 1 or not 2 <= n <= 41:
            continue
        gaps = tuple(q(row[f"ICI{k}"]) for k in range(1, int(n)))
        if (None in gaps or min(gaps) <= 0 or start[i] is None or start[i] < 0
                or duration[i] is None or abs(sum(gaps) - duration[i]) > F(1, 2000)
                or role is None or role.denominator != 1 or role < 1 or label != (role == 1)):
            continue
        intervals[i] = gaps
        clicks[i] = tuple(start[i] + sum(gaps[:k]) for k in range(int(n)))
    unknown = {rec[i] for i, t in start.items() if t is None}
    extent = {}
    for i in rows:
        if i in clicks:
            extent[i] = clicks[i][-1]
        elif start[i] is not None and duration[i] is not None and duration[i] >= 0:
            extent[i] = start[i] + duration[i]

    disputed = set()
    focal = {i for i in wearer & clicks.keys() if len(clicks[i]) >= 3}
    for a, b in combinations(sorted(focal), 2):
        ta, tb = rec[a][0], rec[b][0]
        if (ta != tb and ta[:-1] == tb[:-1] and len(clicks[a]) == len(clicks[b])
                and max(abs(x - y) for x, y in zip(intervals[a], intervals[b])) <= EPS):
            disputed.update((a, b))
    pairs = []
    for b in sorted(focal - disputed):
        tag, excerpt = rec[b]
        if tag not in PANEL or not excerpt.startswith(tag) or rec[b] in unknown:
            continue
        if clicks[b][2] - start[b] > 1:
            continue
        neighbors = {i for i in rows if rec[i] == rec[b]} - {b}
        possible = [a for a in neighbors & clicks.keys() - wearer if len(clicks[a]) >= 4
                    and extent[a] - start[a] <= F(3, 2) and start[a] <= start[b] <= extent[a]]
        if len(possible) != 1:
            continue
        a, = possible
        if not start[a] < start[b] < extent[a]:
            continue
        if any(start[i] <= max(extent[a], clicks[b][2]) and (i not in extent or extent[i] >= start[a])
               for i in neighbors - {a}):
            continue
        if min(abs(x - y) for x in clicks[a] for y in clicks[b][:3]) <= EPS:
            continue
        pairs.append((a, b))

    support = Counter()
    leads = Counter()
    for a, b in pairs:
        earlier = sorted(intervals[a][:-1])
        mid = len(earlier) // 2
        twice_median = 2 * earlier[mid] if len(earlier) % 2 else earlier[mid - 1] + earlier[mid]
        stretch = 4 * intervals[a][-1] >= 3 * twice_median
        u, v = intervals[b][:2]
        short = 5 * v <= 4 * u and 100 * (u - v) >= 1
        support[rec[b][0], stretch, short] += 1
        if short:
            for margin in (5, 10, 25):
                lead = F(margin, 1000)
                for index in (-2, -1):
                    leads[margin, stretch, index] += clicks[b][2] + lead < clicks[a][index]
    for margin in (5, 10, 25):
        for stretch in (False, True):
            n = sum(support[tag, stretch, True] for tag in PANEL)
            print("leads", f"{margin / 1000:.3f}", stretch, n,
                  leads[margin, stretch, -2], leads[margin, stretch, -1])
    for tag in sorted(PANEL):
        print("support", tag, *(support[tag, s, b] for s, b in
                                ((False, False), (False, True), (True, False), (True, True))))
    print("retained-locators", " ".join(f"{a}:{b}" for a, b in sorted(pairs)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
