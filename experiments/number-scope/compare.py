"""Compare the two outputs of every command. Plan: plan.md

python3 -I experiments/number-scope/compare.py OUT [--name conversation] [--table FILE] [--lines]
words: the verdict words, in order. sides: the side of .05 of every printed p. wording: all text with numbers masked.
"""
import argparse
import collections
import pathlib
import re

a = argparse.ArgumentParser()
a.add_argument("out", type=pathlib.Path)
a.add_argument("--name", default="conversation")
a.add_argument("--table", type=pathlib.Path)
a.add_argument("--lines", action="store_true")
a = a.parse_args()
here = pathlib.Path(__file__).resolve().parent
WORD = re.compile(r"\b(HOLDS|FAILS?|SUPPORT(?:ED|S)?|UNRESOLVED|INCONCLUSIVE|PASS(?:ES|ED)?|NOT SHOWN|not supported|supported|inconclusive|unresolved|KILLED|DROP|UNDECIDED|SURVIVES?)\b")
P = re.compile(r"\bp(?:[ _-]?(?:value|one|two|perm|boot|sided|shuffle|date))*[\"']?\s*(?:=|:|<|≤|\s)\s*(0?\.\d+|0|1(?:\.0+)?)(?![\d%])", re.I)
NUMBER = re.compile(r"[-+−]?(?:\d[\d,]*\.?\d*|\.\d+)(?:e[-+]?\d+)?|\b(?:nan|inf)\b", re.I)


def lines(path):
    """Output without the folder names, which differ between the two runs by design."""
    return [re.sub(r"inputs-\w+", "inputs", x).rstrip() for x in path.read_text(encoding="utf8", errors="replace").splitlines()]


rows = []
for n, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1):
    section, program, words = (line.split("\t") + [""])[:3]
    f = [a.out / f"{n:02}-{s}.txt" for s in ("file", a.name)]
    if not all(x.exists() for x in f):
        continue
    bad = [x.with_suffix(".err").read_text(encoding="utf8", errors="replace").split("\n") for x in f if x.with_suffix(".err").exists()]
    if bad:
        rows.append((n, program, "no output", "", "", "", bad[0][0] + " " + ([b for b in bad[0] if b.strip()][-1])[:80]))
        continue
    x, y = map(lines, f)
    text = ["\n".join(t) for t in (x, y)]
    w = [WORD.findall(t) for t in text]
    p = [[float(v) for v in P.findall(t)] for t in text]
    m = [collections.Counter(re.sub(r"[\s#]+", " ", NUMBER.sub("#", v)).strip() for v in t) for t in (x, y)]
    same = x == y
    crossed = sum((u <= .05) != (v <= .05) for u, v in zip(*p)) if len(p[0]) == len(p[1]) else "?"
    rows.append((n, program, "same" if same else "numbers" if w[0] == w[1] else "WORDS", " ".join(w[0]), crossed, len(p[0]), sum(((m[0] - m[1]) + (m[1] - m[0])).values())))
    if a.lines and not same and (w[0] != w[1] or crossed or m[0] != m[1]):
        print(f"\n#### {n} {program} {words}")
        if len(x) == len(y):
            for u, v in zip(x, y):
                k = [WORD.findall(t) + [float(z) <= .05 for z in P.findall(t)] + [NUMBER.sub("#", t)] for t in (u, v)]
                if k[0] != k[1]:
                    print("  -", u[:260], "\n  +", v[:260])
        else:
            print("  other number of lines:", len(x), len(y))
head = ("command", "program", "result", "words", "p crosses .05", "p values", "other wording")
body = "\n".join("\t".join(map(str, r)) for r in [head, *rows]) + "\n"
print(body)
print(collections.Counter(r[2] for r in rows))
if a.table:
    a.table.write_text(body, encoding="utf8", newline="\n")
