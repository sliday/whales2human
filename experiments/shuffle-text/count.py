"""Check every quote in marks.csv and count the marks. Standard library.

python3 -I experiments/shuffle-text/count.py
"""
import collections
import csv
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
flat = lambda s: " ".join(s.split())
rows = list(csv.DictReader(open(root / "experiments/shuffle-text/marks.csv", encoding="utf8")))
drawn = {r["rank"]: r["page"] for r in csv.DictReader(open(root / "experiments/shuffle-text/draw.csv", encoding="utf8"))}
missing = 0
for r in rows:
    assert drawn[r["rank"]] == r["page"], r["rank"]
    for file, quote in (("moved_file", "moved_quote"), ("blocks_file", "blocks_quote"), ("program", "program_line")):
        if flat(r[quote]) not in flat((root / r[file]).read_text(encoding="utf8")):
            missing += 1
            print("not found:", r["rank"], r[file], "|", r[quote])
print(len(rows), "pages read; quotes not found:", missing)
last = max(int(r["rank"]) for r in rows)
print("skipped:", *(drawn[str(k)] for k in range(1, last + 1) if str(k) not in {r["rank"] for r in rows}))
for name, part in (("all", rows), *((f, [r for r in rows if r["page"].startswith(f)]) for f in ("theories/current", "theories/failed"))):
    both = sum(r["moved"] == r["blocks"] == "page" for r in part)
    print(f"{name}: both facts on the page {both} of {len(part)}; what moves {sum(r['moved'] == 'page' for r in part)}, "
          f"blocks {sum(r['blocks'] == 'page' for r in part)}; page or linked plan {sum('program only' not in (r['moved'], r['blocks']) for r in part)}")
print("program against text:", dict(collections.Counter(r["reading"] for r in rows)))
