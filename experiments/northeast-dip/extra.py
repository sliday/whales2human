"""Summarize one full pass over the listed files, with one vote per date."""
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import PINS


def summarize(rows, depth):
    n = len(rows)
    print("minimum depth", depth, "dates", n, "minutes", sum(r[0] for r in rows))
    if not n:
        print("inconclusive")
        return
    wins, wide = (sum(r[k] for r in rows) for k in (2, 3))
    print("date medians 0 -1 1 -5 5", *(f"{median(x):.6f}" for x in zip(*(r[1] for r in rows))))
    print("wins", wins, "wide wins", wide)
    if n > 1:
        removed = [(wins-r[2])/(n-1) for r in rows]
        print("drop one date", min(removed), max(removed))
    if n < 6:
        print("inconclusive")
    elif wins/n >= .8 and min(removed) >= .8 and wide >= wins:
        print("pass")
    else:
        print("fail")


def main():
    seen, tallies = set(), {5: [], 100: []}
    complete = valid = checks = 0
    for line in sys.stdin:
        name, key, *values = line.split()
        if name not in PINS or not name.startswith("oo") or (name, key) in seen:
            raise ValueError(line)
        seen.add((name, key))
        print(line.strip())
        if key == "complete":
            complete += int(values[0])
            valid += int(values[2])
            checks += int(values[4])
        else:
            depth, minutes = int(key), int(values[0])
            if values[1] == "abstain":
                if minutes >= (10 if depth == 100 else 1):
                    raise ValueError(line)
                continue
            mad = list(map(float, values[1:6]))
            a, b = map(int, values[6:])
            if a != (mad[0] < min(mad[1:3])) or b != (mad[0] < min(mad[3:])):
                raise ValueError("Recheck precision or scores in "+name)
            tallies[depth].append((minutes, mad, a, b))
    for name in PINS:
        if name.startswith("oo"):
            keys = {k for f, k in seen if f == name}
            if not keys:
                print("missing", name)
            elif keys != {"complete", "5", "100"}:
                raise ValueError("Incomplete output for "+name)
    print("complete", complete, "valid", valid, "checks", checks)
    for depth in (100, 5):
        summarize(tallies[depth], depth)


if __name__ == "__main__":
    main()
