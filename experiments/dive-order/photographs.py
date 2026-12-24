"""The photograph table of Konrad et al. (2018): reading, dives of named whales, joint dives."""
import datetime, hashlib, html, re, zipfile
from collections import Counter, defaultdict
from itertools import combinations

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
DAY0 = datetime.date(1899, 12, 30)


def rows(path):
    assert hashlib.file_digest(open(path, "rb"), "sha256").hexdigest() == DIGEST, path
    z = zipfile.ZipFile(path); text = lambda n: z.read(n).decode("utf-8")
    words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"<si>(.*?)</si>", text("xl/sharedStrings.xml"), re.S)]
    out, head = [], None
    for r in re.findall(r"<row[^>]*?>(.*?)</row>", text("xl/worksheets/sheet1.xml"), re.S):
        cell = {}
        for c, a, b in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r, re.S):
            v = re.search(r"<v>([^<]*)</v>", b or "")
            if v:
                cell[c] = words[int(v.group(1))] if 't="s"' in a else v.group(1)
        if head is None:
            head = cell; continue
        q = {head[c]: v for c, v in cell.items() if c in head}
        t = float(q["DateTime"]); second = round(t * 86400)                # whole seconds: fractions of a day are not exact
        c = q.get("Cluster", ""); c = str(int(float(c))) if c.replace(".", "", 1).isdigit() else c
        out.append(dict(day=(DAY0 + datetime.timedelta(second // 86400)).isoformat(), s=second % 86400, whale=q.get("IDN", ""), part=q.get("Part", "").upper(),
                        cls=q.get("Class", "").upper(), cluster=c, team=q.get("Organization", "")))
    return out


def dives(R):
    """(whale, day, first second, last second, cluster): fluke photographs of one whale less than two minutes apart are one dive."""
    out = []
    for r in sorted((r for r in R if r["part"].startswith("F") and r["whale"] not in ("", "0")), key=lambda r: (r["whale"], r["day"], r["s"])):
        if out and out[-1][:2] == [r["whale"], r["day"]] and r["s"] - out[-1][3] < 120:
            out[-1][3] = r["s"]
        else:
            out.append([r["whale"], r["day"], r["s"], r["s"], r["cluster"]])
    return out


def joint(R, low=3, high=300, last=False):
    """(one, other, day, one went first, gap, cluster) for whales of one cluster, no mature males, no calves of that day. last: by the last photograph."""
    males, seen = {r["whale"] for r in R if r["cls"] == "M"}, defaultdict(Counter)
    for r in R:
        seen[r["whale"], r["day"]][r["cls"][:1]] += 1
    calf = lambda w, d: seen[w, d]["C"] > seen[w, d]["A"]
    group = defaultdict(dict)
    for w, d, a, b, c in sorted(dives(R), key=lambda q: q[2]):
        if c and w not in males and not calf(w, d):
            group[d, c].setdefault(w, (a, b))
    out = []
    for (d, c), v in group.items():
        for a, b in combinations(sorted(v), 2):
            gap, k = abs(v[a][0] - v[b][0]), int(last)
            if low <= gap <= high and v[a][k] != v[b][k]:
                out.append((a, b, d, v[a][k] < v[b][k], gap, c))
    return out
