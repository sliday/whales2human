"""Run the listed commands with several random starts and keep the outputs. Plan: plan.md.

python3 experiments/random-start/run.py INPUTS OUT FIRST LAST [--only N,N,...] [--seconds 180] [--workers 8] [--copies FOLDER]
FIRST and LAST are the starts, 0 being the published one. Some programs write into experiments/. Each worker therefore
uses its own copy of the repository in FOLDER, and changed files are put back after each command.
"""
import argparse
import os
import pathlib
import queue
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

a = argparse.ArgumentParser()
a.add_argument("inputs", type=pathlib.Path)
a.add_argument("out", type=pathlib.Path)
a.add_argument("first", type=int)
a.add_argument("last", type=int)
a.add_argument("--only", default="")
a.add_argument("--seconds", type=int, default=180)
a.add_argument("--workers", type=int, default=8)
a.add_argument("--copies", type=pathlib.Path)
a = a.parse_args()
here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
copies = (a.copies or a.out / "copies").resolve()
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
only = {int(x) for x in a.only.split(",") if x}
free = queue.Queue()


def listing(folder):
    found = {}
    stack = [str(folder)]
    while stack:
        for e in os.scandir(stack.pop()):
            if e.is_dir():
                if e.name != "__pycache__":
                    stack.append(e.path)
            else:
                s = e.stat()
                found[e.path] = (s.st_mtime_ns, s.st_size)
    return found


def prepare(k):
    copy = copies / str(k)
    if not copy.exists():
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    shutil.copytree(here, copy / "experiments/random-start", dirs_exist_ok=True)
    free.put((copy, listing(copy)))


def run(job):
    n, start, program, words = job
    copy, before = free.get()
    try:
        folder = (a.out / f"{n:03}").resolve()
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{start:03}.txt"
        if target.exists():
            return
        work = folder / f"files{start:03}"
        args = []
        for w in words.split():
            if "{D}" in w:
                known = a.inputs.resolve() / w.split("{D}", 1)[1].strip("/")
                w = w.split("{D}")[0] + (known if known.exists() else work / w.split("{D}", 1)[1].strip("/")).as_posix()
                if not known.exists():
                    work.mkdir(exist_ok=True)
            args.append(w)
        t = time.time()
        try:
            r = subprocess.Popen([sys.executable, "-I", "-X", "utf8", "experiments/random-start/seeds.py", str(start), program, *args], cwd=copy, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, start_new_session=os.name != "nt")
            out, err = r.communicate(timeout=a.seconds)
            code = r.returncode
        except subprocess.TimeoutExpired:
            if os.name == "nt":                    # the workers of the program too, or they would run on
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(r.pid)], capture_output=True)
            else:
                os.killpg(r.pid, 9)
            r.communicate()
            code, out, err = "time", b"", b""
        spent = time.time() - t
        target.write_bytes(out)
        if code:
            (folder / f"{start:03}.err").write_bytes(f"exit {code}\n".encode() + err[-3000:])
        after = listing(copy)
        for path in after.keys() | before.keys():
            if after.get(path) != before.get(path):
                source = root / pathlib.Path(path).relative_to(copy)
                if source.exists():
                    shutil.copyfile(source, path)
                    s = os.stat(path)
                    before[path] = (s.st_mtime_ns, s.st_size)
                elif path in after:
                    os.remove(path)
        print(n, start, code, f"{spent:.1f}", program, sep="\t", flush=True)
    finally:
        free.put((copy, before))


jobs = []
for n, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1):
    section, program, words = (line.split("\t") + [""])[:3]
    selftest = any(w in words for w in ("--self-test", "--selftest", "--self-check"))
    if (not only or n in only) and not selftest and not (a.last and (a.out / f"{n:03}/000.err").exists()):
        jobs += [(n, start, program, words) for start in range(a.first, a.last + 1)]
for k in range(a.workers):
    prepare(k)
with ThreadPoolExecutor(a.workers) as pool:
    list(pool.map(run, jobs))
