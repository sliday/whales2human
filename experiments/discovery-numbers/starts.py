"""Run every program that draws at random with its own start and five others, then list what moves. Plan: plan.md, step 5.

python3 experiments/discovery-numbers/starts.py INPUTS OUT          run, then compare
python3 experiments/discovery-numbers/starts.py INPUTS OUT --read   compare outputs that are there already
--only N,N,... runs these commands again and compares all
The last Balearic command needs the lock that run.py writes: give OUT the same folder as run.py, or run command 60 first.
"""
import os
import pathlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

inputs, out = (pathlib.Path(x).resolve() for x in sys.argv[1:3])
here = pathlib.Path(__file__).resolve().parent
env = dict(os.environ, PYTHONIOENCODING="utf8", OPENBLAS_NUM_THREADS="1")
DRAWS = re.compile(r"Random\(|default_rng\(")
jobs = []
for n, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1):
    page, command = line.split("\t")
    words = command.split()
    source = (here.parent / words[0]).read_text(encoding="utf8")
    if DRAWS.search(source) and "--med" not in words:                      # S28M could not be downloaded
        jobs.append((n, page, words))


def run(job):
    (n, page, words), k = job
    folder = out / "starts" / f"{n:02}_{k}"
    folder.mkdir(parents=True, exist_ok=True)
    full = [w.replace("{D}", inputs.as_posix()).replace("{O}/60.txt", f"{out.as_posix()}/{page}/60.txt").replace("{O}", folder.as_posix()) for w in words]
    r = subprocess.run([sys.executable, "-I", str(here / "seeds.py"), str(k), f"experiments/{full[0]}", *full[1:]], cwd=here.parents[1], env=env, capture_output=True)
    text = r.stdout.decode("utf8", "replace").replace("\\", "/").replace(folder.as_posix(), "OUT")
    (out / "starts" / f"{n:02}_{k}.txt").write_text(text, encoding="utf8")
    if r.returncode:
        print("EXIT", n, k, r.stderr.decode("utf8", "replace")[-200:])


only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else []
if "--read" not in sys.argv:
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(run, [(j, k) for k in range(6) for j in jobs if not only or str(j[0]) in only]))
NUM = r"[-+]?\d*\.?\d+"
LIMITS = 0, .01, .025, .05, 1                               # sides that a verdict may hang on
changed = crossed = 0
for n, page, words in jobs:
    texts = [(out / "starts" / f"{n:02}_{k}.txt").read_text(encoding="utf8").splitlines() for k in range(6)]
    moved = [lines for lines in zip(*texts) if len(set(lines)) > 1]
    new_words = [lines for lines in moved if len({re.sub(NUM, "#", x) for x in lines}) > 1] + [()] * (len({len(t) for t in texts}) > 1)
    changed += len(new_words)
    print(f"## {n} {page}, {words[0]}: {len(texts[0])} lines, {len(moved)} with a number that moves, {len(new_words)} with other words")
    for lines in moved:
        columns = list(zip(*(re.findall(NUM, x) for x in lines)))
        cross = [f"{c[0]} crosses {x}" for c in columns for x in LIMITS if len({float(v) > x for v in c}) > 1]
        crossed += bool(cross)
        print("  ", re.sub(r"\s+", " ", re.sub(NUM, "#", lines[0])).strip()[:90], "|", "; ".join(cross).upper(), ", ".join(f"{c[0]} ({min(c, key=float)} to {max(c, key=float)})" for c in columns if len(set(c)) > 1))
print(f"commands {len(jobs)}, lines whose words change: {changed}, lines with a number on both sides of {LIMITS}: {crossed}")
