"""Separate recount of w04_long_days.py. Shares no code with it or with the programs it imports.
  python -I experiments/w04_long_days_check.py S01_DIR S28V_XLSX REMOTE_DIR
The part after "After the score" was written when the result was known. Needs xlrd."""
import collections, csv, hashlib, io, pathlib, random, re, sys, zipfile
import xlrd

here = pathlib.Path(__file__).resolve().parent
PIN = {"1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"}


def load(path, want):
    data = pathlib.Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() not in want:
        sys.exit(f"{path} is not the pinned file")
    return data


def micro(cells):
    g = [round(1e6 * float(c or 0)) for c in cells]
    while g and not g[-1]:
        g.pop()
    return g


def once(items):
    kept = collections.defaultdict(list)
    for day, rec, g in items:
        if not any(r != rec and all(abs(a - b) < 2000 for a, b in zip(g, h)) for r, h in kept[day, len(g)]):
            kept[day, len(g)].append((rec, g))
    return [(day, g) for (day, _), v in kept.items() for _, g in v]


def fullsheet(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    text = lambda n: z.read(n).decode()
    words = ["".join(re.findall(r"<t(?: [^>]*)?>(.*?)</t>", x, re.S)) for x in re.findall(r"<si>(.*?)</si>", text("xl/sharedStrings.xml"), re.S)]
    rid = re.search(r'r:id="([^"]+)"', next(t for t in re.findall(r"<sheet [^>]*>", text("xl/workbook.xml")) if 'name="FULL"' in t))[1]
    rel = next(t for t in re.findall(r"<Relationship [^>]*>", text("xl/_rels/workbook.xml.rels")) if f'Id="{rid}"' in t)
    name = re.search(r'Target="([^"]+)"', rel)[1].lstrip("/")
    head = None
    for row in re.findall(r"<row .*?</row>", text(name if name.startswith("xl/") else "xl/" + name), re.S):
        cell = {}
        for ref, attr, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<v>(.*?)</v>", body or "")
            if v:
                cell[ref] = words[int(v[1])] if 't="s"' in attr else v[1]
        if head is None:
            head = cell
        else:
            yield {n: cell.get(c) for c, n in head.items()}


ok = lambda g: len(g) > 1 and min(g) > 0
calls = []
s01 = pathlib.Path(sys.argv[1])
rows = []
for r in csv.DictReader(io.StringIO(load(s01 / "sperm-whale-dialogues.csv", PIN).decode("utf-8-sig"))):
    if r["REC"][2:5] in ("106", "114", "119", "061", "078", "085", "090"):
        g = micro([r[f"ICI{k}"] for k in range(1, int(r["nClicks"])) if k < 29])
        # like the published reader: only calls whose first gaps exist
        if ok(g):
            rows.append((r["REC"][:5], r["REC"][:6], g))
calls += [("2014-2015", *c) for c in once(rows)]
for r in csv.DictReader(io.StringIO(load(s01 / "DominicaCodas.csv", PIN).decode("utf-8-sig"))):
    y = int(r["Date"][-4:])
    g = micro([r[f"ICI{k}"] for k in range(1, int(r["nClicks"]))])
    if 2005 <= y <= 2012 and ok(g):
        calls.append(("2005-2012", r["Date"].replace("-", "/"), g))
rows = []
for r in fullsheet(load(sys.argv[2], PIN)):
    y, m, d = (int(float(r[k])) for k in ("Year", "Month", "Day"))
    if 2005 <= y <= 2016 or y == 2023 or (y, m, d) in ((2018, 5, 20), (2018, 5, 23)):
        continue
    g = micro([r.get(f"ICI{k}") for k in range(1, 41)])
    if ok(g) and len(g) + 1 == int(float(r["NumClicks"])):
        rows.append(((y, m, d, (r.get("LocName") or "").strip()), r["REC"], g))
calls += [("S28V", day[:3], g) for day, g in once(rows)]
want = dict(reversed(x.split()) for x in (here / "paired-opening.sha256").read_text().splitlines() if x.strip().endswith(".xls"))
seen = []
for name in sorted(want):
    path = pathlib.Path(sys.argv[3]) / name.split("/")[-1]
    sheet = xlrd.open_workbook(file_contents=load(path, {want[name]})).sheet_by_index(0)
    for i in range(sheet.nrows):
        t = [round(1000 * c) for c in sheet.row_values(i) if c != ""]
        g = [1000 * (b - a) for a, b in zip(t, t[1:])]
        if not any(len(h) == len(g) and all(abs(a - b) < 2000 for a, b in zip(g, h)) for h in seen):
            seen.append(g)
            if ok(g):
                calls.append(("S62R", path.stem.rstrip("abc"), g))

opening = lambda g: len(g) > 2 and min(g[:2]) >= 220000 and 15000 <= g[2] < 160000
rest, slow = collections.defaultdict(list), []
for s, d, g in calls:
    if not opening(g):
        rest[s, d].append(len(g) > 5)
    elif 6 * g[2] < g[0] + g[1] and len(g) > 3 and g[3] >= 130000:
        slow.append(((s, d), len(g) > 5))
long = {k: sum(v) / len(v) for k, v in rest.items() if len(v) > 9}
slow = [c for c in slow if c[0] in long]


def main(width, cases=slow):
    old, new, hope = [c for c in cases if c[0][0] != "S62R"], [c for c in cases if c[0][0] == "S62R"], 0
    for k, _ in new:
        near = [b for h, b in old if abs(long[h] - long[k]) <= width + 1e-12]
        hope += sum(near) / len(near)
    return f"{sum(b for _, b in new)}/{len(new)} go on, {hope:.2f} expected"


def within(cases, value=long):
    p = [(value[k] > value[h]) + (value[k] == value[h]) / 2 for k, a in cases for h, b in cases if a and not b and k[0] == h[0] and k != h]
    return (sum(p) / len(p), len(p)) if p else (float("nan"), 0)


def tail(cases, seed=3):
    r, real, hit = random.Random(seed), within(cases)[0], 0
    for _ in range(5000):
        new = {}
        for s in {k[0] for k, _ in cases}:
            ks = sorted({k for k, _ in cases if k[0] == s})
            vs = [long[k] for k in ks]
            r.shuffle(vs)
            new.update(zip(ks, vs))
        hit += within(cases, new)[0] >= real - 1e-9
    return (hit + 1) / 5001


print(len(slow), "slow sharp calls on", len({k for k, _ in slow}), "days;", main(.05))
print("within sources %.3f of %d pairs" % within(slow), f"p {tail(slow):.3f}")
print("\nAfter the score")
for w in (.03, .08, .12, .2):
    print("  shares within", w, ":", main(w))
older = [c for c in slow if c[0][0] != "S62R"]
print("  older days with a share of .20 or more:", sum(b for k, b in older if long[k] >= .2), "of", sum(long[k] >= .2 for k, _ in older))
print("  within sources, older days only: %.3f of %d pairs" % within(older), f"p {tail(older):.3f}")
for k in sorted({k for k, _ in slow if k[0] in ("2014-2015", "S62R")}, key=lambda k: (k[0], long[k])):
    v = [b for h, b in slow if h == k]
    print("   ", k[1], f"long share {long[k]:.2f}, {sum(v)}/{len(v)} go on")
low = min((within([c for c in slow if c[0] != k])[0], str(k[1])) for k in {k for k, _ in slow})
print("  least without one day: %.3f, without %s" % low)
