"""Second calculation of the corrections in Note 6 of plan.md (T-1806).

Shares no code with score.py, rivals.py or check.py. Point estimates only.
Plain scans, weights and hazards written out from the text of the plan.

  python3 -I check_notes.py DIR     DIR as for score.py, needs xlrd 2.0.2
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import xlrd

ROOT = Path(sys.argv[1])
VIEWS = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 134a".split()
EXTRA = ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26")
MS = 1000000  # times are whole nanoseconds
SECOND = 1000 * MS
listed = dict(reversed(x.split()) for x in
              (Path(__file__).resolve().parent / "inputs.sha256").read_text().splitlines())


def ns(text):
    """Decimal text to whole nanoseconds, None if it is not a finite number."""
    try:
        x = float(text)
    except ValueError:
        return None
    return round(x * SECOND) if math.isfinite(x) else None


def load(name):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == listed[name], name
    return raw


def coda(where, day, unit, line, wearer, who, clicks):
    return {"unit": unit, "rec": where, "day": day, "line": line, "w": wearer,
            "who": "W" if wearer else who, "t": clicks[0], "clicks": clicks,
            "gaps": [b - a for a, b in zip(clicks, clicks[1:])], "double": False}


def table():
    out = []
    for line, r in enumerate(csv.DictReader(load("retagged.csv").decode("utf-8-sig").splitlines()), 2):
        t, n = ns(r["TsTo"]), ns(r["nClicks"])
        if t is None or n is None or n < 3 * SECOND:
            continue
        gaps = [ns(r[f"ICI{k}"]) for k in range(1, min(n // SECOND - 1, 40) + 1)]
        if any(g is None or g <= 0 for g in gaps):
            continue
        clicks = [t]
        for g in gaps:
            clicks.append(clicks[-1] + g)
        tag = r["Tag"].strip()[2:]
        out.append(coda((tag, r["REC"].strip()), tag[:3], tag, line, float(r["Focal"]) == 1,
                        r["Whale"].strip(), clicks) if r["Focal"].strip() else None)
    return [c for c in out if c]


def sheets():
    out = []
    for name in listed:
        if name.startswith("S04/"):
            clip = name[4:-4]
            page = xlrd.open_workbook(file_contents=load(name)).sheet_by_index(0)
            for i in range(1, page.nrows):
                row = page.row_values(i)
                clicks = [round(x * SECOND) for x in row[4:] if isinstance(x, float)]
                if len(clicks) >= 3 and row[0] == len(clicks) and sorted(set(clicks)) == clicks:
                    out.append(coda(clip, clip[2:5], clip, i + 1, row[1] == 1, "others", clicks))
    return out


def double_credits(codas, tag_of):
    """Mark codas that two tags both give to their own wearer. One clock per unit."""
    day = {c["unit"]: c["day"] for c in codas}
    units = sorted(day)
    for x in units:
        for y in units:
            if x < y and day[x] == day[y] and tag_of(x) != tag_of(y):
                same = [(a, b) for a in codas if a["unit"] == x for b in codas if b["unit"] == y
                        and len(a["gaps"]) == len(b["gaps"])
                        and all(abs(p - q) <= 2 * MS for p, q in zip(a["gaps"], b["gaps"]))]
                if not same:
                    continue
                whole = [round((b["t"] - a["t"]) / SECOND) for a, b in same]
                usual = max(whole, key=whole.count)
                for a, b in same:
                    if a["w"] and b["w"] and (whole.count(usual) < 5 or
                                              abs(b["t"] - a["t"] - usual * SECOND) <= 1.5 * SECOND):
                        a["double"] = b["double"] = True


def prepare(codas):
    recs = {}
    for c in codas:
        recs.setdefault(c["rec"], []).append(c)
    for group in recs.values():
        group.sort(key=lambda c: (c["t"], c["line"]))
        for i, c in enumerate(group):
            c["home"], c["at"] = group, i
            mine = [o for o in group if o["who"] == c["who"]]
            k = next(j for j, o in enumerate(mine) if o is c)
            steps = [(b["t"] - a["t"]) / SECOND for a, b in zip(mine, mine[1:])]
            c["before"] = steps[k - 1] if k else None
            run = []
            for g in reversed(steps[max(k - 3, 0):k]):
                if g > 15:
                    break
                run.append(g)
            run.sort()
            c["pace"] = (run[(len(run) - 1) // 2] + run[len(run) // 2]) / 2 if run else None
            c["seen"] = k + 1 < len(mine) and steps[k] < 30
            c["length"] = steps[k] if c["seen"] else 30.0 if k + 1 < len(mine) else \
                min(30.0, (group[-1]["t"] - c["t"]) / SECOND)
            c["calm"] = not c["double"] and not any(
                o["who"] != c["who"] and abs(o["t"] - c["t"]) <= SECOND for o in group)
    return list(recs.values())


def hazards(rows, base=None):
    """rows: (weight, length, seen). 120 quarter-second bins, then nothing."""
    out = []
    for k in range(120):
        here = [r for r in rows if k <= 4 * r[1] < k + 1]
        hit = sum(w for w, _, seen in here if seen)
        risk = sum(w for w, length, _ in rows if 4 * length >= k) - sum(
            w for w, _, seen in here if not seen) / 2
        out.append((hit / risk if risk > 0 else 0) if base is None else (hit + 10 * base[k]) / (risk + 10))
    return out


class Rhythm:
    """The clocks of width 0.2 for both classes, learnt from the given codas."""

    def __init__(self, codas):
        self.calm = {w: [c for c in codas if c["calm"] and c["w"] == w] for w in (True, False)}
        self.base = {w: hazards([(1, c["length"], c["seen"]) for c in v]) for w, v in self.calm.items()}
        self.store = {}

    def expected(self, c, lo, hi):
        key = (c["w"], None if c["pace"] is None else round(math.log(c["pace"]), 2))
        if key not in self.store:
            calm = self.calm[c["w"]]
            if key[1] is None:
                rows = [(1, o["length"], o["seen"]) for o in calm
                        if o["before"] is None or o["before"] > 15]
            else:
                rows = [(math.exp(-((math.log(o["pace"]) - key[1]) / .2) ** 2 / 2), o["length"], o["seen"])
                        for o in calm if o["pace"] is not None]
            self.store[key] = [-4 * math.log(1 - min(h, .99)) for h in hazards(rows, self.base[c["w"]])]
        return sum(r * max(0, min(hi, (k + 1) / 4) - max(lo, k / 4))
                   for k, r in enumerate(self.store[key]))


def echo(a, b, now):
    x, y = ([t for t in c["clicks"] if t <= now] for c in (a, b))
    if sum(any(abs(p - q) <= 2 * MS for q in y) for p in x) >= 2:
        return True
    return len(x) == len(y) >= 3 and all(
        abs((x[i + 1] - x[i]) - (y[i + 1] - y[i])) <= 2 * MS for i in range(len(x) - 1))


def joint_starts(recs):
    out = []
    for group in recs:
        for c in group:
            rest = [(o["t"] - c["t"], o) for o in group if o is not c]
            across = [(d, o) for d, o in rest if o["w"] != c["w"]]
            if c["w"] and c["double"] or any(-SECOND <= d <= 0 for d, _ in rest) or \
                    any(abs(d) < 10 * MS for d, _ in across):
                continue
            join = [o for d, o in across if 10 * MS <= d <= SECOND
                    and not echo(o, c, c["t"] + SECOND) and not o["double"]]
            if join and any(-15 * SECOND <= d <= -10 * MS for d, _ in across):
                out.append((c, join[0]))
    return out


def follow(pairs, clock_of):
    """Test B: own start first, observed and expected, and how many pairs had no next start."""
    o, e, silent = {}, {}, 0
    for first, second in pairs:
        group, now = first["home"], first["t"] + SECOND
        later = [c for c in group if now < c["t"] <= now + 15 * SECOND]
        stop = later[0]["t"] if later else min(now + 15 * SECOND, group[-1]["t"])
        silent += not later
        for role, c in (("opener", first), ("joiner", second)):
            key = c["w"], role
            o[key] = o.get(key, 0) + (bool(later) and later[0]["who"] == c["who"])
            e[key] = e.get(key, 0) + clock_of(c["day"]).expected(
                c, (now - c["t"]) / SECOND, (stop - c["t"]) / SECOND)
    return o, e, silent


def soon(recs, pairs, clock_of, company):
    """Wearer's own next start up to 4 s by date: joint and calm, observed and expected."""
    out = {}
    work = [(0, c, (a["t"] + SECOND - c["t"]) / SECOND) for a, b in pairs for c in (a, b) if c["w"]]
    for group in recs:
        for c in group:
            if c["w"] and c["calm"] and (not company or any(
                    not o["w"] and 10 * MS <= c["t"] - o["t"] <= 15 * SECOND for o in group)):
                work.append((2, c, 1.0))
    for at, c, start in work:
        row = out.setdefault(c["day"], [0, 0.0, 0, 0.0])
        row[at] += c["seen"] and start < c["length"] <= 4
        row[at + 1] += clock_of(c["day"]).expected(c, start, min(4, c["length"]))
    return out


def ratios(rows):
    o1, e1, o0, e0 = (sum(r[i] for r in rows.values()) for i in range(4))
    within = [sum(r[a] * r[b] / (r[1] + r[3]) for r in rows.values()) for a, b in ((0, 3), (2, 1))]
    return f"joint {o1}/{e1:.1f}, calm {o0}/{e0:.1f}, pooled x{o1 / e1 / (o0 / e0):.2f}, " \
           f"within dates x{within[0] / within[1]:.2f}"


everything = table()
double_credits(everything, lambda unit: unit)
codas = [c for c in everything if c["unit"] in VIEWS]
recs = prepare(codas)
clocks = {d: Rhythm([c for c in codas if c["day"] != d]) for d in {c["day"] for c in codas}}
pairs = joint_starts(recs)
o, e, silent = follow(pairs, clocks.get)
print(f"1. {len(pairs)} joint starts, {silent} without a next start")
logs, size = {}, {}
for w, who in ((True, "wearer"), (False, "non-wearer")):
    a, b = (w, "opener"), (w, "joiner")
    logs[w] = math.log(o[b] / e[b] / (o[a] / e[a]))
    size[w] = o[a] * o[b] / (o[a] + o[b])
    print(f"   {who}: opener {o[a]}/{e[a]:.1f}, joiner {o[b]}/{e[b]:.1f}, joiner/opener x{math.exp(logs[w]):.2f}")
print(f"   both x{math.exp(sum(logs[w] * size[w] for w in logs) / sum(size.values())):.2f}")

wait = cut = fresh = cases = 0
open_end = quiet = 0
for group in recs:
    for c in group:
        near = [(o["t"] - c["t"], o) for o in group if not o["w"]]
        if not c["w"] or c["double"] or any(abs(d) <= SECOND and d > -10 * MS for d, _ in near) or \
                not any(-15 * SECOND <= d <= -10 * MS for d, _ in near):
            continue
        cases += 1
        now = c["t"] + SECOND
        later = [o for o in group if now < o["t"] <= now + 15 * SECOND]
        full = (later[0]["t"] - now) / SECOND if later else 15.0
        left = full if later else max(0.0, min(15.0, (group[-1]["t"] - now) / SECOND))
        wait, cut = wait + full, cut + left
        quiet += not later
        open_end += left < full
        if later and not later[0]["w"]:
            fresh += not any(o["who"] == later[0]["who"] and now - 30 * SECOND <= o["t"] <= now for o in group)
print(f"2. {cases} cases nobody joined, {quiet} without a next start, {open_end} of them cut by the last mark")
print(f"   waiting {wait:.0f} s, with the cut {cut:.0f} s, newcomers {fresh}, "
      f"rate {fresh / wait:.4f} and {fresh / cut:.4f} per s")

for c in codas:  # all other voices as one, for the clocks used on S04
    if not c["w"]:
        c["who"] = "others"
prepare(codas)
one = Rhythm(codas)
may = sheets()
double_credits(may, lambda unit: unit.split("_")[0])
may = [c for c in may if c["unit"] not in EXTRA]
twice = [c for c in may if c["double"]]
print(f"3. May 2018: {len(may)} codas, credited to both wearers:",
      ", ".join(f"{u} rows {' '.join(str(c['line']) for c in twice if c['unit'] == u)}"
                for u in sorted({c["unit"] for c in twice})))
spring = prepare(may)
mates = joint_starts(spring)
print(f"   {len(mates)} joint starts. Wearer back within 4 s")
for company in (False, True):
    print(f"   calm codas {'in company' if company else 'all'}: "
          + ratios(soon(spring, mates, lambda d: one, company)))
