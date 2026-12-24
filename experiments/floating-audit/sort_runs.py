"""Sort the runs of audit.py: which outputs differ, and where a word of verdict, a sign or a p changes. sort_runs.py AUDIT.py WORK[,WORK] OUT.csv [part]
With `part` it prints the lines that differ for programs whose name holds it."""
import csv
import difflib
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

spec = importlib.util.spec_from_file_location("audit", sys.argv[1])
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
NUMBER = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
P = re.compile(r"(?i)\bp(?:[ _=:<≤]|\s(?:shift|value)\s?)+\s*(0?\.\d+|1\.0+|[\d.]+e-\d+)")
WORD = re.compile(r"(?i)\b(not shown|shown|pass(?:es|ed)?|fail(?:s|ed)?|held|holds|supported|retired?|inconclusive|undecided|unclear|open|true|false|yes|no|confirmed|refuted|transferred|repeated|adds)\b")


def look(a, b):
    """lines that differ, and what kind of change"""
    x, y = audit.lines(a), audit.lines(b)
    d = [l for l in difflib.unified_diff(x, y, n=0, lineterm="") if not l.startswith(("---", "+++", "@@"))]
    kind, size = set(), 0.
    for p, q in zip([l[1:] for l in d if l[0] == "-"], [l[1:] for l in d if l[0] == "+"]):
        if NUMBER.sub("#", p) != NUMBER.sub("#", q) and [w.lower() for w in WORD.findall(p)] != [w.lower() for w in WORD.findall(q)]:
            kind.add("word")
        for u, v in zip(P.findall(p), P.findall(q)):
            if any((float(u) <= t) != (float(v) <= t) for t in (.05, .025, .01)):
                kind.add("p")
        for u, v in zip(NUMBER.findall(p), NUMBER.findall(q)):
            u, v = float(u), float(v)
            if u * v < 0 and max(abs(u), abs(v)) > 1e-4:
                kind.add("sign")
            if max(abs(u), abs(v)) > 0:
                size = max(size, abs(u - v) / max(abs(u), abs(v)))
    return d, kind, size


rows = {}
for f in [f for w in sys.argv[2].split(",") for f in sorted((Path(w) / "runs").glob("*.json"))]:
    block = json.loads(f.read_text())
    for k, s in enumerate(block.get("steps", [])):
        if not s["id"]:
            continue
        r, note = audit.verdict(block, k)
        if r == "differs" and s["raw"]["code"] == 0 and s["mended"]["code"] != 0:
            r, note = ("too slow", "") if s["mended"]["code"] == "time" else ("stops when cut", (s["mended"]["err"].strip().splitlines() or [""])[-1][:110])
        d, kind, size = [], set(), 0.
        if r == "differs":
            for n in {"", *s["raw"]["files"]}:
                e, q, z = look(s["raw"]["out"] if not n else s["raw"]["files"][n], s["mended"]["out"] if not n else s["mended"]["files"].get(n, ""))
                d, kind, size = d + ([f"[{n}]"] if n and e else []) + e, kind | q, max(size, z)
        key, new = (s["program"], s["raw"]["args"]), dict(result=r, note=note, change=" ".join(sorted(kind)), lines=len(d), page=block["page"], line=block["line"], d=d)
        if key not in rows or (r in audit.TESTED and rows[key]["result"] not in audit.TESTED):
            rows[key] = new
if sys.argv[4:]:
    for (p, a), v in rows.items():
        if sys.argv[4] in p:
            print("##", p, a, "|", v["result"], v["note"], v["change"])
            print("\n".join("   " + l[:230] for l in v["d"][:int(sys.argv[5]) if sys.argv[5:] else 40]))
    sys.exit()
with open(sys.argv[3], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("program arguments result note change lines".split())
    for (p, a), v in sorted(rows.items()):
        w.writerow([p, a, v["result"], v["note"].replace("’", "'"), v["change"], v["lines"]])
print(len(rows), "commands", dict(Counter(v["result"] for v in rows.values())), "| programs that differ", len({p for (p, _), v in rows.items() if v["result"] == "differs"}),
      "of", len({p for (p, _), v in rows.items() if v["result"] in audit.TESTED}))
print("kinds", dict(Counter(v["change"] or "numbers only" for v in rows.values() if v["result"] == "differs")))
