"""Join what sound.py wrote into the two tables of this folder: python3 -I tables.py out/

pieces.csv  every piece of 20 s, with a pace if one whale stood out
clock.txt   the usual noise by solar hour, to check the clock of each deployment
days.csv    every sampled day: a mark for each of the six windows. - not recorded, 0 no steady row, 1 a steady row"""
import csv
import statistics
import sys
from pathlib import Path

A, B = Path(sys.argv[1]), Path(__file__).resolve().parent
rows = sorted(csv.reader(open(A / "pieces.csv")), key=lambda r: (r[0] != "deployment", r[0], r[1], r[3]))
csv.writer(open(B / "pieces.csv", "w", newline=""), lineterminator="\n").writerows(rows)
ends = (9, 12, 15, 20, 22, 24)
marks = {(r["deployment"], r["day"]): ["-"] * 6 for r in csv.DictReader(open(A / "days.csv"))}
for r in csv.DictReader(open(A / "peeks.csv")):
    m, k = marks[r["deployment"], r["day"]], min(5, sum(float(r["solar_hour"]) >= e for e in ends))
    m[k] = max(m[k], r["row_in_6s"]) if m[k] != "-" else r["row_in_6s"]
w = csv.writer(open(B / "days.csv", "w", newline=""), lineterminator="\n")
w.writerow("deployment day h6_9 h9_12 h12_15 h18_20 h20_22 h22_24".split())
w.writerows([*k, *v] for k, v in sorted(marks.items()))

edge = (6, 7.5, 9, 10.5, 12, 13.5, 15, 18, 18.75, 19.5, 20.25, 21, 22, 23, 24.01)
hum = {}
for r in csv.DictReader(open(A / "peeks.csv")):
    hum.setdefault(r["deployment"][6:], []).append((float(r["solar_hour"]), float(r["noise"])))
with open(B / "clock.txt", "w") as f:
    print("Usual noise at 2 to 4.7 kHz, dB against the median of the deployment, from the solar hour on top to the next. Fish and shrimp get loud after sunset.", file=f)
    print(" " * 9 + "".join(f"{e:7g}" for k, e in enumerate(edge[:-1]) if k != 6), file=f)
    for d, v in sorted(hum.items()):
        m = statistics.median(x[1] for x in v)
        c = [statistics.median([x[1] for x in v if a <= x[0] < b] or [m]) - m for k, (a, b) in enumerate(zip(edge, edge[1:])) if k != 6]
        print(f"{d:9s}" + "".join(f"{x:+7.1f}" for x in c), file=f)
