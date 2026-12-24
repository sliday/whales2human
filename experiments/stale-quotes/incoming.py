"""Part 2 of plan.md: sentences on other pages that point to a page with a correction note.

python3 -I experiments/stale-quotes/incoming.py [REVISION] > experiments/stale-quotes/incoming.csv
"""
import collections
import csv
import hashlib
import pathlib
import re
import sys

source = (pathlib.Path(__file__).parent / "search.py").read_text(encoding="utf8").split("out = csv.writer")[0]
exec(compile(source, "search.py", "exec"))                                  # same pages, links and sentences as part 1

NOTE = re.compile(r"^[\s>*_#-]*(corrected|correction|withdrawn|retracted|superseded)\b", re.I)
noted = {}
for p in sorted(pages):
    found = [k for k, line in enumerate(text[today[p]].split("\n"), 1) if NOTE.match(line)]
    if found:
        noted[p] = found
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["id", "from", "line", "to", "note_line", "sentence"])
rows = []
for path, blob in sorted(today.items()):
    if path != "README.md" and path not in pages:
        continue
    for k, s, to in quotes(path, text[blob]):
        for q in sorted(to & set(noted)):
            clean = re.sub(r"\]\([^)]*\)", "]", s)
            rows.append([hashlib.sha256(f"{path} {q} {clean}".encode()).hexdigest()[:8], path, k, q, noted[q][0], clean])
for r in sorted(rows):
    out.writerow(r)
print("pages with a note:", len(noted), "of them pointed to:", len({r[3] for r in rows}), "sentences that point to them:", len(rows), "from pages:", len({r[1] for r in rows}), file=sys.stderr)
