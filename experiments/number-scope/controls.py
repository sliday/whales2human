"""One line for every table: published, callers, conversation and the 20 control cuts. Needs the outputs of run.py and, for the last columns, after.py.

python3 -I experiments/number-scope/controls.py OUT > experiments/number-scope/controls.tsv
OUT holds 36-NAME.txt (T-267), 38 (T-269), 35 (T-1002), 31 (T-178) and sync-NAME.txt (after.py sync).
"""
import pathlib
import re
import sys

out = pathlib.Path(sys.argv[1])
print("table", "T-267 cases", "gain", "rotation p", "verdict", "T-269 gain", "rotation p", "verdict", "T-1002 exchanges", "mean D", "p", "2015-03-02", "reading, scorer as run", "reading, plan as worded, 3 seeds",
      "T-178 real minus placebo, late", sep="\t")
for name in ["file", "callers", "conversation"] + [f"cut{k}" for k in range(1, 21)]:
    text = {n: (out / f"{n}-{name}.txt").read_text(encoding="utf8") for n in (36, 38, 35, 31)}
    sync = out / f"sync-{name}.txt"
    find = lambda n, p: re.search(p, text[n]).groups()
    reading = re.findall(r"readings: (.*)", sync.read_text(encoding="utf8")) if sync.exists() else []
    print(name, *find(36, r"'eligible': (\d+)"), *find(36, r"gain ([-+.\d]+); positive"), *find(36, r"rotated within.*p = ([\d.]+)"), *find(36, r"verdict: (\w+)"),
          *find(38, r"gain ([-+.\d]+); positive"), *find(38, r"rotated within.*p = ([\d.]+)"), *find(38, r"verdict: (\w+)"), *find(35, r"primary, all.*?: (\d+) exch.*mean D ([-+.\d]+).*p ([\d.]+)"),
          *find(35, r"2015-03-02  exchanges +\d+  mean D ([-+.\d]+)"), reading[0] if reading else "", " / ".join(reading[1:]), *find(31, r"contrast late: real minus placebo (.*)"), sep="\t")
