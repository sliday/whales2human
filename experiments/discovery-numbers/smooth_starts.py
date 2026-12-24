"""How much do two counts on discoveries/fourth-click-tail-transfer.md hang on the random start? Added after review.

python3 -I experiments/discovery-numbers/smooth_starts.py INPUTS [STARTS]
Part 1 takes every set of 12 of the 21 intact calls, instead of 20,000 random ones. Part 2 runs w04_tail_transfer.py from other starts.
"""
import itertools
import pathlib
import re
import statistics
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import random
import w04_tail_transfer as w

D = pathlib.Path(sys.argv[1])
rows = w.dialogues(D / "S01/sperm-whale-dialogues.csv")
lib = w.library(rows)
other = w.references(rows, random.Random(0))["other"]
span = [sum(r["gaps"][3:6]) for r in lib]
same = sorted(w.near(g, lib) for g in other if min(span) <= sum(g[3:6]) <= max(span))
command = ["experiments/w04_tail_transfer.py", "--dialogues", D / "S01/sperm-whale-dialogues.csv", "--vachon", D / "S28V/rsos211737_si_002.xlsx",
           "--older", D / "S01/DominicaCodas.csv", "--birth", D / "S05/Haifa_annotations.csv"]
counts = []
for k in range(int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 41):
    text = subprocess.run([sys.executable, "-I", str(here / "seeds.py"), str(k), *map(str, command)], cwd=here.parents[1], capture_output=True, text=True, check=True).stdout
    counts.append([int(x) for x in re.findall(r"smooth .*?at or below T (\d+)/2000", text)])
goal = float(re.search(r"T = ([\d.]+)", text)[1])
sets = [(v[5] + v[6]) / 2 for v in itertools.combinations(same, 12)]
low, high = (sum(x <= goal + d for x in sets) / len(sets) for d in (-.00005, .00005))      # goal is printed with four decimals
print(f"{len(same)} calls, {len(sets)} sets of 12, median distance at or below {goal}: {low:.4f} to {high:.4f}")
for name, v in zip(("primary group", "birth group"), zip(*counts)):
    print(f"smooth merges as close as the {name}, sets of 2000: published start {v[0]}, {len(v) - 1} others median {statistics.median(v[1:])}, {min(v[1:])} to {max(v[1:])}")
