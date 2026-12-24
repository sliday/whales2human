"""Part 3 of plan.md: quoted numbers that stand on the quoted page today only in lines about a correction.

python3 -I experiments/stale-quotes/beside.py [REVISION] > experiments/stale-quotes/beside.csv
"""
import csv
import hashlib
import pathlib
import re
import sys

source = (pathlib.Path(__file__).parent / "search.py").read_text(encoding="utf8").split("out = csv.writer")[0]
exec(compile(source, "search.py", "exec"))                                  # same pages, links, sentences and numbers as part 1

OLD = re.compile(r"correct(ed|ion)|(first|earlier|merged|original|frozen) (version|score|report|numbers?|run)|withdrawn|superseded|before (the )?review|had said|in place of|instead of|\b(was|were|before) [−+-]?[\d.]", re.I)
new = {}


def live(q):
    if q not in new:
        new[q] = [x[0] for line in text[today[q]].split("\n") if not OLD.search(line) for x in numbers(line, True)]
    return new[q]


rows, checked = [], 0
for path, blob in sorted(today.items()):
    if path != "README.md" and path not in pages:
        continue
    for k, s, to in quotes(path, text[blob]):
        if len(to) != 1:
            continue
        q = next(iter(to))
        for v, d, percent in dict.fromkeys(numbers(s)):
            if stands(v, d, percent, have(today[q])):
                checked += 1
                if not stands(v, d, percent, live(q)):
                    clean = " ".join(re.sub(r"\]\([^)]*\)", "]", s).split())
                    at = next(i for i, x in enumerate(text[today[q]].split("\n"), 1) if stands(v, d, percent, [y[0] for y in numbers(x, True)]))
                    rows.append([hashlib.sha256(f"{path} {q} {v}".encode()).hexdigest()[:8], path, k, q, at, f"{v:.{d}f}" + ("%" if percent else ""), clean])
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["id", "from", "line", "to", "to_line", "number", "sentence"])
for r in sorted(rows):
    out.writerow(r)
print("numbers that stand on the quoted page:", checked, "only beside a correction:", len(rows), "sentences:", len({(r[1], r[2], r[3]) for r in rows}), file=sys.stderr)
