"""Draw the pages to read. Plan: plan.md. Run in a full clone at the commit named there.

python3 -I experiments/shuffle-text/draw.py > experiments/shuffle-text/draw.csv
Order: SHA-256 of "shuffle-text|" and the page's path. One page for each author of the page's first commit.
"""
import csv
import hashlib
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[2]
git = lambda *x: subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True, encoding="utf8").stdout
WORD = re.compile(r"shuffl|permut|\brotat(?:ed|ion|ions|ing)\b", re.I)
CODE = re.compile(r"shuffl|permut|rotat|np\.roll|\.sample\(", re.I)
LINK = re.compile(r"\]\(([^)#\s]+)")
seen = {"stroke-clock", "shallow-search", "gulf-presence", "acoustic-id", "irregular-count-repeat", "spectral-imitation", "ship-noise", "backtrack",
        "pulse-swap", "five-brackets", "join-order", "heart-turn", "buzz-advance", "previous-cue", "count-direction", "lead-placebo", "click-vowel",
        "overlap-turn", "next-turn", "extra-peaks"}                                   # read for T-2460
same = {"Theater of Whales": "weals-theater", "Whales Theater": "weals-theater"}      # one account
skip = {"makifag", "whales2human contributor"}
rows = []
for folder in ("theories/current", "theories/failed", "discoveries"):
    for page in sorted((root / folder).glob("*.md")):
        text = page.read_text(encoding="utf8")
        if page.name == "README.md" or page.stem in seen or not WORD.search(text):
            continue
        near = {(page.parent / x).resolve() for x in LINK.findall(text) if not x.startswith("http")}
        programs = {p for p in near if p.suffix == ".py"}
        for p in near:                                # a linked folder of the study, or programs that its plan links
            if p.suffix == ".md" and "experiments" in p.parts and p.is_file() and p.name != "README.md":
                programs |= {(p.parent / x).resolve() for x in LINK.findall(p.read_text(encoding="utf8")) if x.endswith(".py")}
                if p.parent.name != "experiments":
                    programs |= set(p.parent.glob("*.py"))
        name = page.stem.replace("-", "_")
        programs |= {root / "experiments" / f"{name}.py"} | set((root / "experiments" / page.stem).glob("*.py"))
        programs = sorted(p.relative_to(root).as_posix() for p in programs if p.is_file() and root in p.parents and CODE.search(p.read_text(encoding="utf8")))
        if programs:
            path = page.relative_to(root).as_posix()
            rows.append((hashlib.sha256(f"shuffle-text|{path}".encode()).hexdigest(), path, " ".join(programs)))
rows.sort()
out, authors = csv.writer(sys.stdout, lineterminator="\n"), set()
out.writerow(["rank", "page", "programs", "author"])
for _, path, programs in rows:
    who = git("log", "--diff-filter=A", "--follow", "--format=%an", "--", path).split("\n")
    who = [w for w in who if w][-1] if any(who) else ""
    who = same.get(who, who)
    if who in skip or who in authors:
        continue
    authors.add(who)
    out.writerow([len(authors), path, programs, who])
    if len(authors) == 40:
        break
print(f"{len(rows)} pages in the draw", file=sys.stderr)
