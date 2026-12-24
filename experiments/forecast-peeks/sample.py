"""The order in which merged forecasting programs were read. Run at the pinned main:

    python3 -I sample.py CHECKOUT > population.csv

Population: every program under experiments/ that is not a test file and names log loss, a Brier
score or a ROC area. Order: SHA-256 of "peek" + path."""
import csv, hashlib, re, subprocess, sys
repo = sys.argv[1]
ls = subprocess.run(["git", "-C", repo, "ls-files", "experiments/*.py"], capture_output=True, text=True).stdout.split()
strong = re.compile(r"log_?loss|logloss|brier|roc_auc|log-loss|log loss", re.I)
rows = []
for f in ls:
    if re.search(r"(^|/)test_|_test\.py$", f): continue
    if strong.search(open(f"{repo}/{f}", errors="replace").read()): rows.append((hashlib.sha256(("peek" + f).encode()).hexdigest(), f))
w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow(["order", "program"])
for i, (_, f) in enumerate(sorted(rows), 1): w.writerow([i, f])
