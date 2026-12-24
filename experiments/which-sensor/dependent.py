"""The five studies that hang on the wrong sensor of sw14_106b, 114b and 119b, run again for every choice of it.

Usage: python3 -B experiments/which-sensor/dependent.py S06_PY D [JOBS] > every.csv      from the top folder of the repository, about ten minutes
S06_PY is tools/s06.py of main (#2428). D holds S06/, S01/sperm-whale-dialogues.csv and S19A/retag.csv.

The published programs run unchanged. Only scipy.io.loadmat gives them the three records with the compass repaired, for each tag by the accelerometer
(a) or by the magnetometer (m), in the order 106b, 114b, 119b. "amm" blames the accelerometer of 106b and the magnetometer of the other two. "---" repairs nothing.
No other known fault of the records is touched. Nothing is written into the repository or into D."""
import concurrent.futures as cf
import csv
import importlib.util
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from itertools import product
from pathlib import Path

THREE = ("sw14_106b", "sw14_114b", "sw14_119b")
WAYS = ["---", *map("".join, product("am", repeat=3))]
S01 = "S01/sperm-whale-dialogues.csv"
# study, program, arguments, [(number, the study's rule, where it is printed)]
RUNS = [("T-1428", "experiments/who-bends-first/corrected.py", ["{D}/S06"],
         [("headings alike in the last minute, together, p", "at most .05", r"minute, together: .*?, p (\S+)")]),
        ("T-1614", "experiments/tagged-course/course.py", ["score", "{C}"],
         [("shared course below 100 m, average of four dates", "at least the next line", r"average of 4 dates (\S+)"), ("needed to beat 95% of strangers", "", r"Needed (\S+)"),
          ("the same, p", "", r"average of 4 dates .*?, p (\S+)\."), ("course changes within dives, p", "at most .05", r"3\. course changes .*?, p (\S+)")]),
        ("T-921", "experiments/motion_context.py", ["{D}"], [("gain of the first gap over history, alternate tags", "above 0", r"gain all alternate radius history (\S+)")]),
        ("T-936", "experiments/motion_transfer_test.py", ["{D}", "{D}/" + S01],
         [(f"gain of the first gap over {word}, alternate tags", "above 0", rf"gain nearest all alternate {key} (\S+)")
          for word, key in (("history", "history"), ("the second gap", "second"), ("the third gap", "third"), ("the average", "ensemble"))]),
        ("T-945", "experiments/wearer_transfer.py", ["{D}", "{D}/" + S01],
         [("gain of the first gap over history, other tags", "above 0", r"gain all after alternate history (\S+)"),
          ("gain of the first gap over the average of three, other tags", "above 0", r"gain all after alternate order (\S+)")])]


def one(s06_py, ways, program, arguments):
    """in a process of its own: the program with its reader exchanged"""
    import scipy.io
    spec = importlib.util.spec_from_file_location("s06", s06_py)
    s06 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s06)
    s06.real, blame = scipy.io.loadmat, dict(zip(THREE, ways))

    def loadmat(file, *args, **options):
        tag = s06.tag_of(file)
        if ways == "---" or tag not in THREE:
            return s06.real(file, *args, **options)
        print("repaired", tag, blame[tag], file=sys.stderr)
        return s06.loadmat(file, *args, repair=("compass",), blame={"a": "acc", "m": "mag"}[blame[tag]], **options)

    scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat
    sys.argv = [program, *arguments]
    sys.path.insert(0, str(Path(program).resolve().parent))
    runpy.run_path(program, run_name="__main__")


def run(job):
    (study, program, arguments, _), ways, s06_py, folder = job
    with tempfile.TemporaryDirectory() as t:
        if study == "T-1614":  # reads one flat folder and writes beside itself, so it runs from a copy
            program = shutil.copy(program, t)
            for f in (folder / "S06").glob("*prh*.mat"):
                os.symlink(f.resolve(), Path(t) / f.name)
            os.symlink((folder / "S19A/retag.csv").resolve(), Path(t) / "s19a.csv")
        got = subprocess.run([sys.executable, "-B", __file__, "--one", s06_py, ways, str(program), *(a.format(D=folder, C=t) for a in arguments)],
                             capture_output=True, text=True, env={**os.environ, "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"})
    if got.returncode:
        raise SystemExit(f"{study} {ways}: {got.stderr[-600:]}")
    return got.stdout, " ".join(sorted({x[5:] for x in re.findall(r"repaired (\S+)", got.stderr)}))


if __name__ == "__main__":
    if sys.argv[1] == "--one":
        one(*sys.argv[2:5], sys.argv[5:])
        sys.exit()
    folder, workers = Path(sys.argv[2]).resolve(), int(sys.argv[3]) if len(sys.argv) > 3 else 4
    jobs = [(r, w, sys.argv[1], folder) for r in RUNS for w in WAYS]
    with cf.ThreadPoolExecutor(workers) as pool:
        out = list(pool.map(run, jobs))
    table = csv.writer(sys.stdout, lineterminator="\n")
    table.writerow(["study", "number", "rule", "opens", "as_published", *WAYS[1:]])
    for k, (study, _, _, numbers) in enumerate(RUNS):
        part = out[k * len(WAYS):(k + 1) * len(WAYS)]
        for name, rule, where in numbers:
            table.writerow([study, name, rule, part[1][1], *(f"{float(re.search(where, text)[1]):.6g}" for text, _ in part)])
