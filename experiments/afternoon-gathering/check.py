"""Review check of T-2543, written from the text of plan.md. Shares no code with afternoon.py, after.py or recount.py.

  python3 -I check.py PHOTOS.xlsx GALAPAGOS.csv > check.txt       about 3 minutes, standard library

Part 1 recounts the plan. Parts 2 to 5 were chosen by the reviewer AFTER the results were known."""
import csv
import math
import random
import re
import sys
import zipfile
from collections import Counter, defaultdict
from xml.etree.ElementTree import iterparse

T = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def read(path):
    book = zipfile.ZipFile(path)
    words = []
    for _, e in iterparse(book.open("xl/sharedStrings.xml")):
        if e.tag == T + "si":
            words.append("".join(t.text or "" for t in e.iter(T + "t")).strip())
    names = None
    for _, e in iterparse(book.open("xl/worksheets/sheet1.xml")):
        if e.tag != T + "row":
            continue
        line = {}
        for c in e:
            v = c.findtext(T + "v")
            if v is not None:
                line[c.get("r").rstrip("0123456789")] = words[int(v)] if c.get("t") == "s" else v.strip()
        e.clear()
        if names is None:
            names = {title: letter for letter, title in line.items()}
        else:
            yield {title: line.get(letter, "") for title, letter in names.items()}


def number(text):
    digits = re.match(r"\d+", text)
    return int(digits.group()) if digits else 0


def archive(path):
    """day -> (year, sorted times, rows of (time, cluster, adults, line of the file))"""
    days = {}
    for i, r in enumerate(read(path)):
        whole = round(float(r["DateTime"]) * 86400)
        day, s = divmod(whole, 86400)
        if day == 42470:
            continue                                   # 10 April 2016, rule 6
        d = days.setdefault(day, [r["Year"][:4], [], []])
        d[1].append(s)
        if r["Cluster"]:
            d[2].append((s, r["Cluster"], number(r["Adults"]), i))
    for d in days.values():
        d[1].sort()
    return days


def spans(rows, mode):
    """(first, last, adults) of each cluster.
    plan   one cluster per number and day, with its largest count
    split  the same, but a number that comes back after other clusters and over 30 minutes is a new cluster
    row    each photograph stands alone, with the count in its own row"""
    if mode == "row":
        return [(s, s, n) for s, _, n, _ in rows]
    found = {}
    turn = Counter()
    last = {}
    order = sorted(rows, key=lambda r: (r[0], r[3]))
    for k, (s, c, n, _) in enumerate(order):
        if mode == "split" and c in last and s - last[c][0] > 1800 and any(q[1] != c for q in order[last[c][1] + 1:k]):
            turn[c] += 1
        last[c] = (s, k)
        f = found.setdefault((c, turn[c]), [s, s, 0])
        f[1], f[2] = max(f[1], s), max(f[2], n)
    return list(found.values())


def cut(days, low, high=999, mode="plan", lost=7200, company=False):
    """rows: day, year, clock, followed, first step, gathering"""
    out = []
    for day, (year, times, rows) in sorted(days.items()):
        good = [(a, b) for a, b, n in spans(rows, mode) if low <= n <= high]
        begin = times[0]
        for here, after in zip(times, times[1:] + [None]):
            if after is not None and after - here <= lost:
                continue
            k = 0
            while begin + 1200 * k <= here:
                lo = begin + 1200 * k
                y = any(a < lo + 1200 and b >= lo for a, b in good)
                out.append((day, year, (lo + 600) / 3600, (lo - times[0]) / 3600 if company else k / 3, float(k == 0), int(y)))
                k += 1
            begin = after
    return out


def cholesky_solve(m, v):
    n = len(v)
    low = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = m[i][j] - sum(low[i][k] * low[j][k] for k in range(j))
            low[i][j] = math.sqrt(s) if i == j else s / low[j][j]
    z = []
    for i in range(n):
        z.append((v[i] - sum(low[i][k] * z[k] for k in range(i))) / low[i][i])
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (z[i] - sum(low[k][i] * x[k] for k in range(i + 1, n))) / low[i][i]
    return x


def logit(cells, columns, level=1):
    """Slopes and day-summed errors. Each year (or day) has a level, solved for inside every Newton step."""
    block = defaultdict(list)
    for c in cells:
        block[c[level]].append((tuple(c[i] for i in columns), c[5], c[0]))
    block = [b for b in block.values() if 0 < sum(r[1] for r in b) < len(b)]
    p = len(columns)
    beta = [0.0] * p
    height = [0.0] * len(block)
    for _ in range(60):
        info = [[0.0] * p for _ in range(p)]
        push = [0.0] * p
        parts = []
        for g, b in enumerate(block):
            off = [sum(q * w for q, w in zip(beta, x)) for x, _, _ in b]
            want = sum(y for _, y, _ in b)
            h = height[g]
            for _ in range(60):                        # the level that gives this block its own number of gatherings
                mu = [1 / (1 + math.exp(-(h + o))) for o in off]
                step = (want - sum(mu)) / sum(m * (1 - m) for m in mu)
                h += max(-1.0, min(1.0, step))
                if abs(step) < 1e-10:
                    break
            height[g] = h
            w = [m * (1 - m) for m in mu]
            total = sum(w)
            mean = [sum(a * x[i] for a, (x, _, _) in zip(w, b)) / total for i in range(p)]
            for a, m, (x, y, _) in zip(w, mu, b):
                q = [x[i] - mean[i] for i in range(p)]
                for i in range(p):
                    push[i] += (y - m) * q[i]
                    for j in range(p):
                        info[i][j] += a * q[i] * q[j]
            parts.append((mu, mean))
        move = cholesky_solve(info, push)
        beta = [a + max(-1.0, min(1.0, m)) for a, m in zip(beta, move)]
        if max(map(abs, move)) < 1e-9:
            break
    day = defaultdict(lambda: [0.0] * p)
    for b, (mu, mean) in zip(block, parts):
        for m, (x, y, d) in zip(mu, b):
            for i in range(p):
                day[d][i] += (y - m) * (x[i] - mean[i])
    k = len(day)
    out = []
    for i in range(p):
        row = cholesky_solve(info, [float(i == j) for j in range(p)])
        out.append((beta[i], math.sqrt(sum(sum(a * b for a, b in zip(row, u)) ** 2 for u in day.values()) * k / (k - 1))))
    return out


def text(r, hours=9):
    return "%.2f (%.2f to %.2f)" % tuple(math.exp(hours * v) for v in (r[0], r[0] - 2 * r[1], r[0] + 2 * r[1]))


def show(name, cells):
    r = logit(cells, (2, 3, 4))
    print("%-34s clock %-24s followed %-22s | %d steps on, %d days" % (
        name, text(r[0]), text(r[1], 3), sum(c[5] for c in cells), len({c[0] for c in cells if c[5]})), flush=True)


SIZES = (("3 or more", 3, 999), ("4 or more", 4, 999), ("5 or more", 5, 999), ("exactly 3", 3, 3))


def main(photos, notes):
    days = archive(photos)
    three = cut(days, 3)
    print("1. THE PLAN, RECOUNTED")
    print("days %d, follows %d, steps %d" % (len(days), sum(c[4] for c in three), len(three)))
    for name, low, high in SIZES:
        show(name, cut(days, low, high))

    print("\n2. HOW FIRM IS EACH SIZE UNDER THE SAME CHANGES?   clock, 16.5 h against 7.5 h")
    for name, low, high in SIZES:
        cells = cut(days, low, high)
        print(name)
        for label, r in (("as planned", logit(cells, (2, 3, 4))), ("clock alone", logit(cells, (2,))),
                         ("same day only", logit(cells, (2,), 0)),
                         ("first hour of a follow", logit([c for c in cells if c[3] < 1], (2,))),
                         ("follow ends after 1 h", logit(cut(days, low, high, lost=3600), (2, 3, 4))),
                         ("follow ends after 4 h", logit(cut(days, low, high, lost=14400), (2, 3, 4))),
                         ("since the first photo of the day", logit(cut(days, low, high, company=True), (2, 3, 4)))):
            print("    %-34s %s" % (label, text(r[0])))
        # the comparison of the thesis: classes of three hours, 15 to 18 h against 6 to 9 h
        classed = [c + tuple(float(a <= c[2] < b) for a, b in ((0, 6), (9, 12), (12, 15), (15, 18), (18, 24))) for c in cells]
        for label, more in (("at equal time followed", (3, 4)), ("clock alone", ())):
            use = tuple(i for i in range(6, 11) if any(c[i] and c[5] for c in classed))
            keep = [c for c in classed if not any(c[i] for i in range(6, 11) if i not in use)]
            r = dict(zip(use, logit(keep, use + more)))
            print("    against 6 to 9 h, %-22s 12 to 15 h %-22s 15 to 18 h %s" % (label, text(r[8], 1), text(r[9], 1)))

    print("\n3. CLUSTER NUMBERS USED TWICE")
    for day, (year, times, rows) in sorted(days.items()):
        seen, twice = {}, []
        for a in spans(rows, "plan"):
            seen[a[0], a[1]] = a
        n_plan, n_split = len(spans(rows, "plan")), len(spans(rows, "split"))
        if n_split > n_plan:
            before = sum(c[5] for c in cut({day: days[day]}, 3))
            after = sum(c[5] for c in cut({day: days[day]}, 3, mode="split"))
            print("  day %d (%s): %d numbers come back after other clusters and over 30 min, steps with 3 or more adults %d -> %d" % (
                day, year, n_split - n_plan, before, after))
    for mode, label in (("split", "numbers that come back split"), ("row", "count of the row, no spans")):
        for name, low, high in SIZES:
            show(name + ", " + label, cut(days, low, high, mode))

    print("\n4. HOW OFTEN CHANCE SAYS CLOCK")
    # Boat times stay. A day's whales come from another day at least as long: its steps, turned round by a random number.
    # The plan calls it CLOCK when the lower limit is above 1, one side only, nominally 2.5% (2.3% at two errors).
    size = [0] * len(three)
    for low in (3, 4, 5):
        for i, c in enumerate(cut(days, low)):
            size[i] = low if c[5] else size[i]
    line = defaultdict(list)
    for i, c in enumerate(three):
        line[c[0]].append(i)
    line = list(line.values())
    real = {low: logit(cut(days, low), (2, 3, 4))[0] for low in (3, 4, 5)}
    rng = random.Random(2543)
    clock, beyond, rounds = Counter(), Counter(), 1000
    for _ in range(rounds):
        fake = [0] * len(three)
        for own in line:
            donor = rng.choice([d for d in line if len(d) >= len(own)])
            shift = rng.randrange(len(donor))
            for j, i in enumerate(own):
                fake[i] = size[donor[(shift + j) % len(donor)]]
        for low in (3, 4, 5):
            b, e = logit([c[:5] + (int(f >= low),) for c, f in zip(three, fake)], (2, 3, 4))[0]
            clock[low] += b - 2 * e > 0
            beyond[low] += b / e >= real[low][0] / real[low][1]
            beyond[low, "two"] += abs(b / e) >= abs(real[low][0] / real[low][1])
    for low in (3, 4, 5):
        print("%d or more: false CLOCK %.1f%% of %d rounds; ratio to error as large as the real one, upwards p %.3f, either way p %.3f" % (
            low, 100 * clock[low] / rounds, rounds, (beyond[low] + 1) / (rounds + 1), (beyond[low, "two"] + 1) / (rounds + 1)))

    print("\n5. GALAPAGOS 2023, planned side row")
    marks = defaultdict(lambda: [0, 0])
    for r in csv.DictReader(open(notes, newline="")):
        h, m = r["interval_start"][11:16].split(":")
        k = marks[r["Date"], 3600 * int(h) + 60 * int(m)]
        k[0] = max(k[0], number(r["Ad"]))
        k[1] |= "Soc" in r["Behaviour.state"] or "Res" in r["Behaviour.state"]
    begin, last, cells = 0, None, ([], [])
    for (day, s), (adults, social) in sorted(marks.items()):
        if last is None or last[0] != day or s - last[1] > 7200:
            begin = s
        last = (day, s)
        for box, y in zip(cells, (adults >= 4, social)):
            box.append((day, 0, s / 3600, (s - begin) / 3600, float(s == begin), int(y)))
    show("4 or more adults", cells[0])
    show("socialising or resting", cells[1])


main(*sys.argv[1:3])
