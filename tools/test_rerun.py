"""Checks rerun.py on a small made-up repository. Run from anywhere: python3 tools/test_rerun.py [--unfenced]"""
import csv
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("rerun.py")
GOOD, OTHER, FIXED = "1\n2\n3\n", "7\n8\n", "1\n2\n4.0\n"
HASH = hashlib.sha256(GOOD.encode()).hexdigest()
PROGRAMS = {
    "mean.py": "import sys\nx=[float(l) for l in open(sys.argv[1])]\nprint('mean',sum(x)/len(x))\n",
    # refuses a file with another hash, and a symbolic link
    "pinned.py": "import sys\nfrom hashlib import sha256\nfrom pathlib import Path\nf=Path(sys.argv[1])\n"
                 f"assert not f.is_symlink() and sha256(f.read_bytes()).hexdigest()=='{HASH}','sha256'\nprint(max(f.read_text().split()))\n",
    "pinned2.py": "import sys,hashlib\nwith open(sys.argv[1],'rb') as f: h=hashlib.new('sha256');h.update(f.read())\n"
                  f"assert h.digest()==bytes.fromhex('{HASH}')\nprint('p =',.04 if '4' in open(sys.argv[1]).read() else .06)\n",
    # refuses a file of another size, and still sees its other properties
    "sized.py": "import os,sys\nfrom pathlib import Path\nf=Path(sys.argv[1])\n"
                "assert f.stat().st_size==os.path.getsize(f)==6 and f.stat().st_mtime>0 and f.is_file()\nprint(f.read_text())\n",
    "count.py": "import sys\nprint(len(open(sys.argv[1]).readlines()),'lines')\n",
    "other.py": "import sys\nprint(open(sys.argv[1]).read())\n",
    "chance.py": "import sys,random\nopen(sys.argv[1]).read()\nprint(random.random())\nprint('the same')\n",
    "make.py": "import sys\nopen(sys.argv[2],'w').write(open(sys.argv[1]).read().replace('\\n',' '))\n",
    "use.py": "import sys\nprint('from',open(sys.argv[1]).read())\n",
    "stops.py": "import sys\nprint({'3':'three'}[open(sys.argv[1]).read().split()[-1]])\n",
    "pool.py": "import sys\nfrom multiprocessing import Pool\ndef last(f): return open(f).read().split()[-1]\n"
               "if __name__=='__main__':\n    with Pool(1) as p: print(p.map(last,[sys.argv[1]]))\n",
    "broken.py": "import sys\nprint(open(sys.argv[1]).read())\nraise ValueError('always')\n",
    # the same in every run, but in another order or under another name
    "sets.py": "import sys\nopen(sys.argv[1]).read()\nfor w in set('one two three four five six seven eight nine ten'.split()): print(w)\n",
    "temp.py": "import sys,tempfile\nopen(sys.argv[1]).read()\nd=tempfile.mkdtemp()\nopen(d+'/a.txt','w').write('the same')\n",
    # too slow on the corrected file only, and a program that reads what the slow one prints
    "slow.py": "import sys,time\nt=open(sys.argv[1]).read()\nprint('begin',flush=True)\nif '4.0' in t: time.sleep(99)\nprint('end')\n",
    "after.py": "import sys\nassert sys.stdin.read().split()[-1]=='end'\nprint('complete')\n",
    # the message of an error is long, and a folder is named without its path
    "deep.py": "import sys\nopen(sys.argv[1]).read()\ndef f(n):\n    if not n: raise ValueError('always')\n    " + ";".join(["n+=0"] * 60) + ";f(n-1)\n    n+=1;f(0)\nf(30)\n",
    "folder.py": "import sys\nprint(open(sys.argv[1]+'/c.txt').read())\n",
    # the inputs are named elsewhere: in a list beside the program, in a program run by path, or in one handed over
    "pins.py": "import sys\nfrom pathlib import Path\nassert Path(__file__).with_name('pins.sha256').exists()\nprint(open(sys.argv[1]).read())\n",
    "load9.py": "import sys\n# reads the S09 files\ndef load(f): return open(f).read()\nif __name__=='__main__': print(load(sys.argv[1]))\n",
    "bypath.py": "import sys\nfrom pathlib import Path\nfrom runpy import run_path\nprint(run_path(str(Path(__file__).with_name('load9.py')))['load'](sys.argv[1]))\n",
    "handed.py": "import sys\nfrom runpy import run_path\nprint(run_path(sys.argv[1])['load'](sys.argv[2]))\n",
    "alone.py": "import sys\nprint(open(sys.argv[1]+'/S09/c.txt').read())\n",
    # one folder is the author's own and cannot be filled in
    "own.py": "import os,sys\nprint(open(sys.argv[1]).read(),os.path.exists(sys.argv[2]))\n",
    "leak.py": "import sys\nfrom pathlib import Path\nopen(sys.argv[1]).read()\ntry: Path(sys.argv[1]).write_text('spoiled'); print('wrote')\nexcept OSError: print('kept')\n",
}
PAGE = """# Page
```sh
D=/path/to/inputs
""" + "\n".join(f'python3 experiments/{p} "$D/a.txt"' for p in PROGRAMS if p not in ("other.py", "make.py", "use.py", "slow.py", "after.py", "folder.py", "handed.py", "alone.py", "own.py")) + """
python3 experiments/other.py "$D/b.txt"
python3 experiments/folder.py S09
python3 experiments/handed.py experiments/load9.py "$D/a.txt"
python3 experiments/own.py "$D/a.txt" S09_NEW
python3 experiments/make.py "$D/a.txt" /tmp/made.txt
python3 experiments/use.py /tmp/made.txt
python3 experiments/slow.py "$D/a.txt" | python3 experiments/after.py
```
"""
EXPECT = {"mean.py": "differs", "pinned.py": "differs", "pinned2.py": "differs", "sized.py": "differs", "count.py": "same", "other.py": "not read", "chance.py": "same",
          "make.py": "differs", "use.py": "differs", "stops.py": "stops", "pool.py": "differs", "broken.py": "error", "leak.py": "same", "sets.py": "same", "temp.py": "same", "deep.py": "error", "folder.py": "differs",
          "pins.py": "differs", "load9.py": "differs", "bypath.py": "differs", "handed.py": "differs", "own.py": "differs",
          "slow.py": "too slow", "after.py": "too slow"}

with tempfile.TemporaryDirectory() as t:
    t = Path(t).resolve()
    repo, inputs, fixed, nothing = (t / n for n in ("repo", "inputs", "fixed", "nothing"))
    for p in (repo / "experiments", *(p / "S09" for p in (inputs, fixed, nothing))):
        p.mkdir(parents=True)
    for n, s in PROGRAMS.items():
        (repo / "experiments" / n).write_text(s)
    (repo / "experiments/pins.sha256").write_text(f"{HASH}  S09/a.txt\n")
    (repo / "page.md").write_text(PAGE)
    (inputs / "a.txt").write_text(GOOD)
    (inputs / "b.txt").write_text(OTHER)
    (fixed / "a.txt").write_text(FIXED)
    (nothing / "a.txt").write_text(GOOD)
    for p, text in ((inputs, GOOD), (fixed, FIXED), (nothing, GOOD)):
        (p / "S09/c.txt").write_text(text)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    for c in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
        subprocess.run(git + c, cwd=repo, check=True)
    run = lambda *a: subprocess.run([sys.executable, str(TOOL), *a], cwd=repo, capture_output=True, text=True)
    for fix in (f"fixed={fixed}", f"nothing={nothing}"):           # the second is added to the runs of the first
        r = run("run", str(t / "work"), str(inputs), fix, "--jobs", "2", "--limit", "12", *sys.argv[1:])
    assert r.returncode == 0, r.stdout + r.stderr
    run("table", str(t / "work"), "fixed", str(t / "f.csv"))
    run("table", str(t / "work"), "nothing", str(t / "n.csv"))
    now = {Path(x["program"]).name: x for x in csv.DictReader(open(t / "f.csv"))}
    wrong = {n: (now.get(n, {}).get("result"), e) for n, e in EXPECT.items() if now.get(n, {}).get("result") != e}
    assert not wrong, wrong
    assert now["pinned2.py"]["note"] == "p", now["pinned2.py"]
    assert now["mean.py"]["opened"] == "a.txt" and now["use.py"]["opened"] == ""
    null = {x["result"] for x in csv.DictReader(open(t / "n.csv"))}
    assert null == {"same", "not read", "error"}, null
    assert (inputs / "a.txt").read_text() == GOOD and (fixed / "a.txt").read_text() == FIXED
    assert "+mean 2.3" in run("show", str(t / "work"), "fixed", "mean").stdout
    assert now["own.py"]["note"].startswith("partly tested: S09_NEW"), now["own.py"]
    found, _, alone = run("list", "--reads", "S09").stdout.partition("no command in a page")
    names = {w for w in PROGRAMS if f"experiments/{w} " in found}
    assert names == {"pins.py", "load9.py", "bypath.py", "handed.py", "folder.py", "own.py"} and "experiments/alone.py" in alone, (names, alone)
    bad = t / "bad"
    bad.mkdir()
    (bad / "typo.txt").write_text("")
    assert "not in INPUTS" in run("run", str(t / "work2"), str(inputs), f"bad={bad}", *sys.argv[1:]).stderr
print("ok")
