"""Run every command of commands.tsv and keep the output. Plan: plan.md.

python3 experiments/discovery-numbers/run.py INPUTS OUT [PAGE ...]
"""
import os
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

inputs, out = (pathlib.Path(x).resolve() for x in sys.argv[1:3])
here = pathlib.Path(__file__).resolve().parent
env = dict(os.environ, PYTHONIOENCODING="utf8", OPENBLAS_NUM_THREADS="1")


def run(job):
    k, page, command = job
    folder = out / page
    folder.mkdir(parents=True, exist_ok=True)
    words = [w.replace("{D}", inputs.as_posix()).replace("{O}", folder.as_posix()) for w in command.split()]
    r = subprocess.run([sys.executable, "-I", f"experiments/{words[0]}", *words[1:]], cwd=here.parents[1], env=env, capture_output=True)
    (folder / f"{k:02}.txt").write_bytes(r.stdout)
    if r.returncode:
        (folder / f"{k:02}.err").write_bytes(r.stderr)
    return f"{'ok  ' if not r.returncode else 'EXIT'} {k:02} {page}: {command[:70]}"


jobs = [(k, *line.split("\t")) for k, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1)]
pages = list(dict.fromkeys(j[1] for j in jobs if not sys.argv[3:] or j[1] in sys.argv[3:]))
with ThreadPoolExecutor(6) as pool:                     # commands of one page in turn: a later one may read an earlier output
    for lines in pool.map(lambda page: [run(j) for j in jobs if j[1] == page], pages):
        print(*lines, sep="\n", flush=True)
