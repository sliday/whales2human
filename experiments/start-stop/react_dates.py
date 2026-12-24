"""After the score: two recorders stood at Blake Escarpment in the same days of autumn 2019, one read for the plan and one for the test. The rules of
react-plan.md on the cases that are left without those dates.      python3 react_dates.py react-development.csv react-test.csv.gz"""
import csv
import gzip
import re
import sys
import tempfile

import react


def rows(path):
    return list(csv.DictReader(gzip.open(path, "rt") if path.endswith(".gz") else open(path)))


def where(r):
    return (r["recorder"][:3] if len(r["recorder"]) > 4 else "NEC", re.search(r"\d{8}(?=T)", r["recording"]).group())


first, test = rows(sys.argv[1]), rows(sys.argv[2])
both = {where(r) for r in first} & {where(r) for r in test}
left = [r for r in test if where(r) not in both]
print(f"dates of the test on which the plan had a recorder at the same place: {', '.join(' '.join(b) for b in sorted(both))}\n{len(test) - len(left)} of {len(test)} cases. Without them:")
with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
    w = csv.DictWriter(f, test[0].keys())
    w.writeheader()
    w.writerows(left)
    f.flush()
    react.score([f.name])
