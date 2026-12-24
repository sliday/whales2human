"""List the guide's commands whose program draws at random and has a verdict word in a printed text. Plan: plan.md.

python3 -I experiments/random-start/commands.py > experiments/random-start/commands.tsv
Some paths that the guide builds from shell variables were then mapped by hand in commands.tsv.
Each line: section of experiments/README.md, program, arguments with {D} for the folder of inputs.
"""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parents[2]
RANDOM = re.compile(r"random\.Random\(|default_rng\(|RandomState\(|random\.seed\(|\bRandom\(")
WORD = re.compile(r'''["'][^"'\n]*\b(HOLDS|FAILS?|SUPPORT(?:ED|S)?|UNRESOLVED|INCONCLUSIVE|PASS(?:ES|ED)?|NOT SHOWN|supported|not supported|inconclusive|unresolved|KILLED|DROP|UNDECIDED|SURVIVES?)\b''')
section, names, inside, seen = "", {}, False, set()
sys.stdout.reconfigure(encoding="utf8", newline="\n")
for line in (root / "experiments/README.md").read_text(encoding="utf8").replace("\\\n", " ").split("\n"):
    if line.startswith("```"):
        inside = not inside
    elif not inside and line.startswith("## "):
        section, names = line[3:].strip(), {}
    if not inside:
        continue
    for name, value in re.findall(r'''(?:^|[;\s])(?:export )?([A-Z][A-Z0-9_]*)=("[^"]*"|\S+)''', line):
        names[name] = value.strip('";')
    m = re.search(r"\bpython[\d.]*\"?\s.*?(experiments/[\w./-]+\.py)([^|;>&#]*)", line) or re.search(r'"?\$\{?PY\w*\}?"?\s.*?(experiments/[\w./-]+\.py)([^|;>&#]*)', line)
    if not m or not (root / m[1]).exists():
        continue
    code = (root / m[1]).read_text(encoding="utf8", errors="replace")
    if not RANDOM.search(code) or not WORD.search(code):
        continue
    words = m[2]
    for _ in range(4):
        words = re.sub(r"\$\{?(\w+)\}?", lambda v: "{D}" if v[1] in ("D", "DATA") or v[1] not in names or "path/to" in names[v[1]] and "/" == names[v[1]][-1] else names[v[1]], words)
    words = " ".join(words.replace('"', "").replace("'", "").split())
    if (m[1], words) not in seen:
        seen.add((m[1], words))
        print(section, m[1], words, sep="\t")
