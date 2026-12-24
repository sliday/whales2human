"""Counts of the listener summary, and a check that its numbers stand on the pages it links.

python3 -I experiments/listener-summary/count.py        (from the root, no packages, a second)
"""
import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "theories/current/listener-summary.md"
rows = list(csv.DictReader((Path(__file__).parent / "pages.csv").open()))
asked = [r for r in rows if r["in_scope"] in ("yes", "partly")]
print(f"{len(rows)} pages read, {len(asked)} ask the question at least in part")
print("cue:", dict(Counter(r["cue"] for r in asked).most_common()))
place = Counter(r["recordings"] for r in asked)
reused = len(asked) - place["other"]
print("recordings:", dict(place.most_common()))
print(f"Dominica 2014-2016 or Norway: {reused} of {len(asked)} ({100 * reused / len(asked):.0f}%)")
pairs = sum("S160W" in (ROOT / r["page"]).read_text() for r in asked)
print(f"name the table of the four Norwegian pairs of 2019 (S160W): {pairs}")

first = PAGE.read_text().split("## What was tried")[1].split("\n## ")[0]
linked = {(PAGE.parent / x).resolve().relative_to(ROOT).as_posix() for x in re.findall(r"\]\(([^)#:]+\.md)", first)}
print(f"linked in the first table: {len(linked)}, not among the pages read: {len(linked - {r['page'] for r in rows})}")

plain = lambda s: s.replace("\u2212", "-").replace(",", "").replace("\u2013", " to ")
missing = 0
for line in PAGE.read_text().split("\n"):
    links = [x for x in re.findall(r"\]\(([^)#]+\.md)[^)]*\)", line) if not x.startswith("http")]
    if not links or line.startswith(("Of 318 pages", "The 318 pages")):
        continue
    source = plain(" ".join((PAGE.parent / x).resolve().read_text() for x in links))
    text = plain(re.sub(r"\[[^\]]*\]\([^)]*\)", "", line))
    for n in re.findall(r"(?<![\w-])[+-]?\d*\.?\d+%?", text):
        if not re.search(r"(?<![\d.])" + re.escape(n.lstrip("+-")), source):
            missing += 1
            print("not on the linked page:", n, "|", line[:80])
print("numbers not found on a linked page:", missing)
