"""Separate recount of unfamiliar calls, their twins and the shuffled dates. Standard library, no shared code. Usage: pacific|dominica|caribbean|mediterranean TABLE [SHUFFLES]"""
import csv, hashlib, random, sys
from collections import defaultdict

kind, path = sys.argv[1:3]
times = int(sys.argv[3]) if len(sys.argv) > 3 else 200
raw = open(path, "rb").read()
want = {"pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "caribbean": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
        "mediterranean": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"}[kind]
if hashlib.sha256(raw).hexdigest() != want:
    sys.exit("refused: not the pinned table")


def workbook():
    """Sheet FULL read with regular expressions."""
    import html, re, zipfile
    z = zipfile.ZipFile(path)
    words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", x))) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    head = {}
    for line in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet2.xml").decode(), re.S):
        got = {}
        for column, rest, value in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)><v>([^<]*)</v>', line):
            got[column] = words[int(value)] if 't="s"' in rest else value
        if head:
            yield {name: got.get(c, "") for c, name in head.items()}
        else:
            head = got


calls = []
for r in workbook() if kind == "caribbean" else csv.DictReader(raw.decode("utf-8-sig").splitlines()):
    if kind == "pacific":
        n, day, group = int(r["nclicks"]), r["date"], (r["clan_name"], r["loc"])
        if len(day) != 10:                     # 36 calls carry only the year 1992
            continue
    elif kind == "caribbean":
        if 1995 < int(r["Year"]) < 2018:
            continue
        n, day, group = int(r["NumClicks"]), "%04d%02d%02d" % (int(r["Year"]), int(r["Month"]), int(r["Day"])), r["LocName"]
    elif kind == "mediterranean":
        n, day, group = int(r["nclicks"]), "%04d%02d%02d" % (int(r["year"]), int(r["month"]), int(r["day"])), r["loc"]
    else:
        a = r["Date"].split("-" if "-" in r["Date"] else "/")
        n, day, group = int(r["nClicks"]), "%04d%02d%02d" % tuple(int(v) for v in a[::-1]), (r["Clan"], r["Unit"])
    if 3 <= n <= (11 if kind in ("pacific", "caribbean") else 10):
        g = [float(r["ICI%d" % k] or 0) for k in range(1, n)]
        if all(v > 0 for v in g):
            calls.append((n, group, day, g))
order = {d: k for k, d in enumerate(sorted({c[2] for c in calls}))}


def alike(a, b):
    room = .15 * (sum(a) + sum(b)) / (2 * len(a))
    return all(abs(x - y) <= room for x, y in zip(a, b))


bins = defaultdict(list)                       # look up by length, since alike calls differ by at most 15% in the whole
for c in calls:
    bins[c[0], order[c[2]] % 2].append((sum(c[3]), c[3]))
for v in bins.values():
    v.sort()
from bisect import bisect_left


def familiar(c):
    v, s = bins[c[0], 1 - order[c[2]] % 2], sum(c[3])
    k = bisect_left(v, (s * .86, []))
    while k < len(v) and v[k][0] <= s * 1.17:
        if alike(c[3], v[k][1]):
            return True
        k += 1
    return False


known = defaultdict(list)
odd = []
for c in calls:
    if familiar(c):
        known[c[1], c[2], c[0]].append(c[3])
    elif 4 <= c[0] <= 10:
        odd.append(c)


usual = {k[2] for k in known}
odd = [c for c in odd if c[0] in usual]         # no usual call of this length, nothing to compare with


def without_one(g):
    yield g[1:]
    yield g[:-1]
    for k in range(len(g) - 1):
        yield g[:k] + [g[k] + g[k + 1]] + g[k + 2:]


def explained(c):
    n, where, day, g = c
    return any(alike(s, y) for y in known[where, day, n - 1] for s in without_one(g)) or \
        any(alike(g, s) for y in known[where, day, n + 1] for s in without_one(y))


print(f"{sum(4 <= c[0] <= 10 for c in calls)} calls, {len(odd)} unfamiliar")
rng = random.Random(8)
for name, kept in (("without explained calls", [c for c in odd if not explained(c)]), ("all unfamiliar calls", odd)):
    strata = defaultdict(list)
    for k, c in enumerate(kept):
        strata[c[1], c[0]].append(k)
    pairs = [(i, j) for s in strata.values() for x, i in enumerate(s) for j in s[:x]
             if alike(kept[i][3], kept[j][3]) and max(abs(a - b) for a, b in zip(kept[i][3], kept[j][3])) > .002 + 1e-9]

    def share(day):
        hit = set()
        for i, j in pairs:
            if day[i] == day[j]:
                hit |= {i, j}
        return len(hit) / len(kept)
    real, chance = [c[2] for c in kept], []
    for _ in range(times):
        day = real[:]
        for s in strata.values():
            for k, v in zip(s, rng.sample(s, len(s))):
                day[k] = real[v]
        chance.append(share(day))
    print(f"{name}: {len(kept)}, with a twin {share(real):.3f}, dates shuffled mean {sum(chance) / times:.3f} max {max(chance):.3f}")
