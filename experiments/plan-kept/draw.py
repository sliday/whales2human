"""Draw the plans to read. Plan: plan.md. Run in a full clone at the commit named there.

python3 -I experiments/plan-kept/draw.py > experiments/plan-kept/draw.csv
A pair is a plan file in experiments/ and the one result page with a link to it that is not an index.
Order: SHA-256 of "plan-kept|" and the plan's path. One plan per author of the plan's first commit.
"""
import csv
import hashlib
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[2]
git = lambda *x: subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True, encoding="utf8").stdout
LINK = re.compile(r"\]\(([^)#\s]+)")
graded = {"role-renaming", "vowel-switch", "deep-cadence", "role-recovery", "final-buzz", "two-tags", "search-time", "size-wait",
          "depth-credit", "dive-phase", "sustained-strokes", "reciprocity", "wearer-join"}          # recalculated in T-1359
same = {"Theater of Whales": "weals-theater", "Whales Theater": "weals-theater"}      # one account
skip = {"makifag", "whales2human contributor"}                                       # my own, and a name several people use
pages = {}
for folder in ("theories/current", "theories/failed", "discoveries"):
    for page in sorted((root / folder).glob("*.md")):
        if page.name == "README.md":
            continue
        for link in LINK.findall(page.read_text(encoding="utf8")):
            if "://" in link:
                continue
            target = (page.parent / link).resolve()
            if target.suffix == ".md" and "plan" in target.name and target.is_file() and (root / "experiments") in target.parents:
                pages.setdefault(target.relative_to(root).as_posix(), set()).add(page.relative_to(root).as_posix())
rows = []
for plan, linked in pages.items():
    if len(linked) == 1 and pathlib.Path(next(iter(linked))).stem not in graded:
        rows.append((hashlib.sha256(f"plan-kept|{plan}".encode()).hexdigest(), plan, next(iter(linked))))
rows.sort()
authors, used = set(), set()
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["rank", "plan", "page", "first commit", "author", "taken"])
for rank, (_, plan, page) in enumerate(rows[:int(sys.argv[1]) if len(sys.argv) > 1 else 80], 1):
    first = git("log", "--follow", "--diff-filter=A", "--format=%h|%an", "--", plan).strip().split("\n")[-1]
    commit, _, author = first.partition("|")
    author = same.get(author, author)
    taken = author not in authors | skip and page not in used and len(authors) < 20
    if taken:
        authors.add(author)
        used.add(page)
    out.writerow([rank, plan, page, commit, author, "yes" if taken else ""])
print(f"{len(pages)} plans linked from a page, {len(rows)} in the draw", file=sys.stderr)
