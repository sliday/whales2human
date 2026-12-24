"""Draw the pull requests to read. Plan: plan.md. Needs a full clone at the commit named there.

python3 -I experiments/approval-notes/draw.py > experiments/approval-notes/draw.csv
Order: SHA-256 of "approval-notes|" and the number. One pull request for each account in the merge title.
"""
import csv
import datetime
import hashlib
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[2]
log = subprocess.run(["git", "-C", str(root), "log", "--merges", "--format=%cI|%s"], capture_output=True, text=True, encoding="utf8").stdout
LIMIT = datetime.datetime(2026, 12, 23, 12, tzinfo=datetime.timezone.utc)
rows = {}
for line in log.splitlines():
    when, title = line.split("|", 1)
    m = re.match(r"Merge pull request #(\d+) from ([^/\s]+)/", title)
    if m:
        when = datetime.datetime.fromisoformat(when).astimezone(datetime.timezone.utc)
        if when < LIMIT:
            rows[int(m[1])] = (when, m[2])
order = sorted(rows, key=lambda n: hashlib.sha256(f"approval-notes|{n}".encode()).hexdigest())
out, seen = csv.writer(sys.stdout, lineterminator="\n"), {"makifag"}
out.writerow(["rank", "pr", "account", "merged_utc"])
for n in order:
    when, who = rows[n]
    if who.lower() not in seen:
        seen.add(who.lower())
        out.writerow([len(seen) - 1, n, who, when.strftime("%Y-%m-%d %H:%M")])
    if len(seen) == 71:
        break
print(len(rows), "merged pull requests in the draw", file=sys.stderr)
