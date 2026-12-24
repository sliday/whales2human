"""Check the marks and count them.

python3 -I experiments/approval-notes/count.py [--web] > experiments/approval-notes/count.txt
file_has must stand in the file, no part of file_lacks (split at |) may. --web also looks for review_words in the approvals (10 requests).
"""
import csv
import json
import math
import pathlib
import sys
import urllib.request

here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
notes, read = (list(csv.DictReader((here / name).open(encoding="utf8"))) for name in ("notes.csv", "read.csv"))


def flat(text):
    return " ".join(text.split())


wrong = 0
for n in notes:
    text = flat((root / n["file"]).read_text(encoding="utf8"))
    bad = flat(n["file_has"]) not in text or any(w in text for w in n["file_lacks"].split("|") if w)
    wrong += bad
    if bad:
        print("DOES NOT FIT", n["pr"], n["note"])
print(f"file quotes that do not fit: {wrong} of {len(notes)}")
if "--web" in sys.argv:
    wrong = 0
    for pr in dict.fromkeys(n["pr"] for n in notes):
        url = f"https://api.github.com/repos/DenisSergeevitch/whales2human/pulls/{pr}/reviews?per_page=100"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "count.py"})) as page:
            said = flat([r["body"] for r in json.load(page) if r["state"] == "APPROVED" and r["user"]["login"] == "DenisSergeevitch"][-1])
        wrong += sum(flat(n["review_words"]) not in said for n in notes if n["pr"] == pr)
    print(f"review quotes not found in the approval: {wrong}")


def share(k, n, z=1.96):
    mid, half = (k / n + z * z / 2 / n) / (1 + z * z / n), z * math.sqrt(k / n * (1 - k / n) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return f"{k} of {n}, {k / n:.0%} ({mid - half:.0%} to {mid + half:.0%})"


texts = [r for r in read if r["approved_utc"]]
assert all(int(r["notes"]) == sum(n["pr"] == r["pr"] for n in notes) for r in texts)
print("approvals with a note:", share(sum(int(r["notes"]) > 0 for r in texts), len(texts)))
print("approvals with an open note:", share(len({n["pr"] for n in notes if n["state"] == "open"}), len(texts)))
for asked in ("yes", "no"):
    group = [n["state"] for n in notes if n["asked"] == asked]
    print(f"notes, change asked for: {asked}:", len(group), {s: group.count(s) for s in ("done", "open", "unclear")})
print("kinds:", {k: sum(n["kind"] == k for n in notes) for k in ("error", "gap")})
print("approved between", min(r["approved_utc"] for r in texts), "and", max(r["approved_utc"] for r in texts))
