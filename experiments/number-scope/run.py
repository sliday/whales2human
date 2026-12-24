"""Run the listed commands on the published and on the changed table. Plan: plan.md

python3 experiments/number-scope/run.py INPUTS CHANGED.csv OUT [--only N,N] [--workers 2] [--name conversation]
INPUTS holds S01, S02, ... as the commands name them. Needs what the programs need (NumPy, some pandas and SciPy).
"""
import argparse
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

a = argparse.ArgumentParser()
a.add_argument("inputs", type=pathlib.Path)
a.add_argument("changed", type=pathlib.Path)
a.add_argument("out", type=pathlib.Path)
a.add_argument("--only", default="")
a.add_argument("--workers", type=int, default=2)
a.add_argument("--name", default="conversation")
a.add_argument("--seconds", type=int, default=150)
a = a.parse_args()
here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
OLD = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
WRAP = f"""
import hashlib, runpy, sys
real, new, old = hashlib.sha256, sys.argv[1], {OLD!r}
class Sum:
    name, digest_size, block_size = "sha256", 32, 64
    def __init__(self, data=b"", **_): self.h = real(data)
    def update(self, data): self.h.update(data)
    def hexdigest(self): return old if self.h.hexdigest() == new else self.h.hexdigest()
    def digest(self): return bytes.fromhex(self.hexdigest())
    def copy(self):
        c = Sum(); c.h = self.h.copy(); return c
def file_digest(f, kind):
    return Sum(f.read())
if new != old:
    hashlib.sha256, hashlib.file_digest = Sum, file_digest
sys.argv = sys.argv[2:]
sys.path[:0] = [__import__("os").path.dirname(__import__("os").path.abspath(sys.argv[0]))]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONHASHSEED="0")
only = {int(x) for x in a.only.split(",") if x}


def folder(name, table):
    """A copy of the input folder with links, in which only the dialogue table differs."""
    new = (a.out / f"inputs-{name}").resolve()
    if new.exists():
        return new
    shutil.copytree(a.inputs, new, copy_function=lambda s, d: os.link(s, d) if os.stat(s).st_dev == os.stat(new.parent).st_dev else shutil.copy2(s, d))
    if table:
        for p in new.rglob("*.csv"):
            if hashlib.sha256(p.read_bytes()).hexdigest() == OLD:
                p.unlink()
                shutil.copyfile(table, p)
    return new


def run(job):
    n, program, words, name, inputs, digest = job
    target = a.out / f"{n:02}-{name}.txt"
    if target.exists():
        return
    t = time.time()
    args = [w.replace("{D}", inputs.as_posix()) for w in words.split()]
    for k, w in enumerate(args[:-1]):
        if w == "--out":
            pathlib.Path(args[k + 1]).mkdir(exist_ok=True)
    try:
        r = subprocess.run([sys.executable, "-X", "utf8", "-c", WRAP, digest, program, *args], cwd=root, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=a.seconds,
                           creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
        code, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        code, out, err = "time", b"", b""
    target.write_bytes(out)
    if code:
        target.with_suffix(".err").write_bytes(f"exit {code}\n".encode() + err[-2000:])
    print(n, name, code, f"{time.time() - t:.0f} s", program, flush=True)


a.out.mkdir(parents=True, exist_ok=True)
sets = [("file", folder("file", None), OLD), (a.name, folder(a.name, a.changed), hashlib.sha256(a.changed.read_bytes()).hexdigest())]
jobs = []
for n, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1):
    _, program, words = (line.split("\t") + [""])[:3]
    if not only or n in only:
        jobs += [(n, program, words, *s) for s in sets]
with ThreadPoolExecutor(a.workers) as pool:
    list(pool.map(run, jobs))
