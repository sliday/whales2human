"""Added after the main runs: two more programs on a changed table, by the same wrapper as run.py.

python3 experiments/number-scope/after.py TABLE.csv sync                     the second recount of T-1002, one minute
python3 experiments/number-scope/after.py TABLE.csv power [--worlds 1000]     T-2103, gains at a link of .3, all twenty tests
python3 experiments/number-scope/after.py TABLE.csv slopes [--worlds 400]     T-2103, coefficients at doubled odds, 14 tests
TABLE.csv is the published table or one written by make.py.
"""
import hashlib
import os
import pathlib
import re
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
source = (here / "run.py").read_text(encoding="utf8")
old = re.search(r'^OLD = "(\w+)"', source, re.M).group(1)
wrap = re.search(r'WRAP = f"""\n(.*?)"""\n', source, re.S).group(1).replace("{OLD!r}", repr(old))
table, what = os.path.abspath(sys.argv[1]), sys.argv[2]
worlds = sys.argv[sys.argv.index("--worlds") + 1] if "--worlds" in sys.argv else {"power": "1000", "slopes": "400"}.get(what)
digest = hashlib.sha256(pathlib.Path(table).read_bytes()).hexdigest()
print("table", "as published" if digest == old else "changed", digest[:12], flush=True)
YES_NO = """regular_invites fast_invites rare_invites quick_answer_quick_return speedup_invites opener_invites opening_pause_invites floor_holding
stereotyped_run interrupted_yields switch_contagion matched_repeats rare_answers_rare count_direction""".split()
OTHER = "long_coda_long_pause cross_transition tempo_following regularity_following ending_following change_following".split()


def go(program, *args):
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", wrap, digest, program, "--dialogues", table, *args], cwd=root, capture_output=True, text=True, encoding="utf8",
                       env=dict(os.environ, OPENBLAS_NUM_THREADS="1"), creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    return r.stdout if not r.returncode else r.stdout + "STOPPED: " + r.stderr.strip().split("\n")[-1] + "\n"


if what == "sync":
    print(go("experiments/sync_buildup_review.py"))
for test in (YES_NO + OTHER if what == "power" else YES_NO if what == "slopes" else []):
    for shared in "10":
        more = ["--gain-only", "--link", ".3"] if what == "power" else ["--slopes", "--effect", ".693"]
        text = go("experiments/reply_power.py", "--test", test, "--shared", shared, "--worlds", worlds, *more)
        print("".join(x + "\n" for x in text.splitlines() if what == "power" or re.search("all dates|2015-03-02|STOPPED", x)), end="", flush=True)
