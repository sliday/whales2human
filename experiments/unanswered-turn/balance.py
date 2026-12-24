"""Audit published episode means, Python 3.10+ standard library."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
from statistics import mean

source = Path(__file__).with_name("check-output.txt").read_text(encoding="utf8")
if sha256(source.encode()).hexdigest() != "274449d716fc2659984571b85b2324a82962886e8938382f05ae3a92e3c8d272":
    raise ValueError("Check input version against 4ba6d7d2")
days = defaultdict(list)
for row in source.split("POST HOC 4:")[1].split("POST HOC 5:")[0].splitlines():
    if " ep " in row:
        d, ep, u, x, a, y = re.findall(r"[0-9.-]+", row)
        days[d].append((int(u), float(x), int(a), float(y)))


def weighted(values):
    pairs = list(values)
    return sum(w*v for w, v in pairs) / sum(w for w, v in pairs)


effects = {}
print("date         U  A    raw   equal matched")
for d, rows in days.items():
    raw = weighted((u, x) for u, x, a, y in rows) - weighted((a, y) for u, x, a, y in rows)
    equal = mean(x-y for u, x, a, y in rows)
    effects[d] = weighted((u*a/(u+a), x-y) for u, x, a, y in rows)
    print(d, sum(r[0] for r in rows), sum(r[2] for r in rows),
          f"{raw:+.3f} {equal:+.3f} {effects[d]:+.3f}")

obs = mean(effects.values())
print(f"date mean {obs:+.3f}")
for omit in days:
    print("omit", omit, f"{mean(v for k,v in effects.items() if k != omit):+.3f}")
null = [mean(s*v for s, v in zip(signs, effects.values()))
        for signs in product((-1, 1), repeat=len(days))]
print("at least observed", sum(v >= obs for v in null), "/", len(null))
