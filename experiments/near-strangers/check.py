"""Second calculation, no shared code. Usage: check.py S02.csv  (standard library)

Choice only: share of a day's calls that belong to the ten types by which the clan is known best,
own share over the share in all other clans. Median of days, ranks of episodes inside the clan.
"""
import csv
import datetime as dt
import random
import statistics as st
import sys
from collections import Counter, defaultdict

random.seed(10)
days = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace", newline="")):
    if len(r["date"]) == 10 and r["clan_name"] not in ("", "NA", "#N/A") and r["coda_type"] not in ("", "NA", "#N/A"):
        days[r["clan_name"], r["loc"], dt.date.fromisoformat(r["date"])].append(r["coda_type"])
days = {k: v for k, v in days.items() if len(v) >= 10}
episodes = []
for clan, place, day in sorted(days):
    last = episodes[-1] if episodes else None
    if last and last[0] == clan and last[1] == place and (day - last[2][-1]).days <= 3:
        last[2].append(day)
    else:
        episodes.append((clan, place, [day]))
clans = sorted({c for c, _, _ in days})
total = {c: Counter() for c in clans}
for (c, _, _), v in days.items():
    total[c].update(v)
rows = defaultdict(list)
for clan, place, when in episodes:
    own = total[clan] - Counter(k for d in when for k in days[clan, place, d])
    if own.total() < 30:
        continue
    away = Counter()
    for c in clans:
        if c != clan:
            away.update({k: n / total[c].total() / (len(clans) - 1) for k, n in total[c].items()})
    best = sorted((k for k in own if own[k] >= 5), key=lambda k: -(own[k] / own.total() + .001) / (away[k] + .001))[:10]
    share = st.median(st.fmean(k in best for k in days[clan, place, d]) for d in when)
    gap = min((max((when[0] - d).days, (d - when[-1]).days, 0) for c, p, d in days if p == place and c != clan), default=9999)
    if gap <= 3 or gap > 14:
        rows[clan].append((share, gap <= 3))


def score(mix):
    top = size = 0
    for v in rows.values():
        near = [n for _, n in v]
        if mix:
            random.shuffle(near)
        if any(near) and not all(near):
            rank = [(sum(b < a for b, _ in v) + .5 * sum(b == a for b, _ in v)) / len(v) for a, _ in v]
            w = min(sum(near), len(near) - sum(near))
            top += w * (st.fmean(r for r, n in zip(rank, near) if n) - st.fmean(r for r, n in zip(rank, near) if not n))
            size += w
    return top / size


real, fake = score(False), [score(True) for _ in range(5000)]
print(f"calls the clan is best known by, near strangers against far: {100 * real:+.1f} rank points, two-sided p {(1 + sum(abs(f) >= abs(real) for f in fake)) / 5001:.4f}, episodes {sum(map(len, rows.values()))}")
