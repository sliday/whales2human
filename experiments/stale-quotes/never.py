"""Part 4 of plan.md: sentences with numbers that never stood on the quoted page.

python3 -I experiments/stale-quotes/never.py [REVISION] > experiments/stale-quotes/never.csv
"""
import csv
import hashlib
import pathlib
import re
import sys

source = (pathlib.Path(__file__).parent / "search.py").read_text(encoding="utf8").split("out = csv.writer")[0]
exec(compile(source, "search.py", "exec"))                                  # same pages, links, sentences and numbers as part 1
rows = []
for path, blob in sorted(today.items()):
    if path != "README.md" and path not in pages:
        continue
    said = list(quotes(path, text[blob]))
    own = [x[0] for _, s, _ in said if "](" not in s for x in numbers(s, True)]
    for k, s, to in said:
        if len(to) != 1:
            continue
        q = next(iter(to))
        odd = [f"{v:.{d}f}" + ("%" if percent else "") for v, d, percent in dict.fromkeys(numbers(s))
               if not stands(v, d, percent, have(today[q])) and not stands(v, d, percent, own)
               and not any(stands(v, d, percent, have(i)) for i in set(main[key(q)]) | ever[key(q)])]
        if odd:
            rows.append([hashlib.sha256(f"{path} {q} {k} {s}".encode()).hexdigest()[:8], path, k, q, " ".join(odd), " ".join(re.sub(r"\]\([^)]*\)", "]", s).split())])
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["id", "from", "line", "to", "numbers", "sentence"])
for r in sorted(rows):
    out.writerow(r)
print("sentences:", len(rows), "numbers:", sum(len(r[4].split()) for r in rows), file=sys.stderr)
