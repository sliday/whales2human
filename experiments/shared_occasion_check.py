"""Separate recount of the shared part and both p values. Standard library, no shared code. Usage: TABLE [SHUFFLES]"""
import csv, hashlib, math, random, sys

raw = open(sys.argv[1], "rb").read()
want = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
if hashlib.sha256(raw).hexdigest() != want:
    sys.exit("refused: not the pinned DominicaCodas.csv")
tries = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
calls = {}
for row in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
    name = row["IDN"].strip()
    if name in ("", "0", "9999") or "/" in name or "?" in name or "NOISE" in row["CodaType"]:
        continue
    sep = "-" if "-" in row["Date"] else "/"
    day, month, year = map(int, row["Date"].split(sep))
    calls.setdefault((row["Unit"], name), {}).setdefault((year, month, day), []).append(row["CodaType"])
lean = {}
for whale, days in calls.items():
    days = {d: t for d, t in days.items() if len(t) >= 3}
    if len(days) < 2:
        continue
    root = {d: {k: math.sqrt(t.count(k) / len(t)) for k in set(t)} for d, t in days.items()}
    kinds = {k for r in root.values() for k in r}
    mean = {k: sum(r.get(k, 0) for r in root.values()) / len(root) for k in kinds}
    lean[whale] = {d: {k: r.get(k, 0) - mean[k] for k in kinds} for d, r in root.items()}
dot = lambda a, b: sum(v * b.get(k, 0) for k, v in a.items())
pairs = [(a, b, d) for a in lean for b in lean if a < b and a[0] == b[0] for d in lean[a] if d in lean[b]]


def total(pick):
    return sum(dot(lean[a][pick[a][d]], lean[b][pick[b][d]]) for a, b, d in pairs)


real = total({w: {d: d for d in v} for w, v in lean.items()})
size = sum(math.sqrt(dot(lean[a][d], lean[a][d]) * dot(lean[b][d], lean[b][d])) for a, b, d in pairs)
print(f"{sum(map(len, lean.values()))} whale-days, {len(pairs)} pairs, shared part {real / size:+.3f}")
rng = random.Random(5)
for name, group in (("all days of a whale", lambda d: 0), ("days of one year", lambda d: d[0])):
    as_good = 0
    for _ in range(tries):
        pick = {}
        for w, v in lean.items():
            pick[w] = {}
            for g in {group(d) for d in v}:
                own = [d for d in v if group(d) == g]
                pick[w].update(zip(own, rng.sample(own, len(own))))
        as_good += total(pick) >= real - 1e-12
    print(f"shuffled over {name}: p {(as_good + 1) / (tries + 1):.4f}")
