"""Which published commands say something else when their random numbers are drawn again?

  python3 audit.py run INPUTS WORK [SEEDS] [PART ...]   run every command with the published seeds and with SEEDS other sets (2)
  python3 audit.py table WORK [OUT.csv]                 sort the commands
  python3 audit.py show WORK PART                       the lines in which a verdict word, a p or a number crosses a limit

Start it in the root of a checkout of main that holds experiments/fault-audit (#2032 by @sergey-nechaev), whose reading and fenced
running of commands it uses. INPUTS holds the inputs under the names that the commands use, WORK is a new folder outside the checkout.
AUDIT_LIMIT is the time for one command in s, AUDIT_JOBS the number at a time. PART limits the run to programs whose path holds one of
the words, a later run with more SEEDS adds the missing sets."""
import csv
import importlib.util
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fault_audit", Path.cwd() / "experiments/fault-audit/audit.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
RANDOM = re.compile(r"\brandom\b|default_rng|RandomState|random_state|\brng\b")
WORD = re.compile(r"(?i)\b(not shown|shown|not supported|supported|pass(?:es|ed)?|fail(?:s|ed)?|held|holds|retired?|inconclusive|undecided|unclear|open|true|false|yes|no|"
                  r"confirmed|refuted|transferred|repeated|advances?|rejected|not met|met|significant)\b")
P = re.compile(r"(?<![A-Za-z])[pP](?:[_-]\w+|[ _-]?[vV]al(?:ue)?s?)?[\"']?(?:\s*\([^)]{0,30}\))?[\s:=<≤]+(0?\.\d+|1\.0+|\d(?:\.\d+)?[eE]-\d+)")
NUMBER = re.compile(r"(?<![\w.])[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?(?![\w])")
LIMITS = (.05, .025, .01)
SKIP = re.compile(r"(^|/)(test_|power)|self-?test")            # programs that test themselves or count false alarms decide no verdict


def drawing():
    """Programs that use random numbers, themselves or through a program that they import or name."""
    text = {f: Path(f).read_text(errors="replace") for f in base.tracked("*.py")}
    near = {}
    for f in text:
        near.setdefault(Path(f).name, []).append(f)
    uses = {}
    for f, s in text.items():
        names = {n.split(".")[-1] + ".py" for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", s, re.M) for n in re.split(r"[, ]+", m[1] or m[2])}
        names |= {Path(n).name for n in re.findall(r"[\"']([\w./-]+\.py)[\"']", s)}
        uses[f] = {g for n in names for g in near.get(n, []) if len(near[n]) == 1 or Path(g).parent == Path(f).parent or Path(g).parent.name in s}
    found = {f for f, s in text.items() if RANDOM.search(s)}
    while more := {f for f in text if f not in found and uses[f] & found}:
        found |= more
    return found, set(text)


def seeded(r):
    return "[seeded]" in r["opened"]


def run_block(work, root, names, all_steps, seeds, old):
    """The steps that may draw, and before them the steps whose output they read, with each set of seeds."""
    todo = []
    for s in reversed(all_steps):
        if s["id"] or any(base.tail(s) & base.tail(t) for t in todo if t["id"]) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    todo, passes = todo[::-1], old
    for k in range(seeds + 1):
        if str(k) in passes or k and not any(seeded(r) and r["code"] != "time" for r in passes["0"]):
            continue
        shutil.rmtree(work / "OUT", ignore_errors=True)
        (work / "OUT").mkdir()
        done, printed = [], ""
        for n, s in enumerate(todo):
            if k and passes["0"][n]["code"] in ("time", "stdin"):
                done.append(passes["0"][n])                        # too slow once is enough
                continue
            try:
                r, printed = base.once(s, str(k), work, root, names, printed)
            except FileNotFoundError as e:
                r = dict(code="stdin", sec=0, out="", err=f"input missing: {Path(str(e.filename)).name}", files={}, opened={}, args="")
            done.append(r)
        passes[str(k)] = done
    return dict(steps=[dict(id=s["id"], program=s["program"], stdin=s["stdin"]) for s in todo], passes=passes)


def run(root, work, seeds, parts):
    root, work = Path(root).resolve(), Path(work).resolve()
    drawn, programs = drawing()
    all_blocks, number = base.blocks(drawn, programs)
    names = {}
    for f in sorted(root.rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, f)
    (work / "runs").mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "seeded.py", work / "mended.py")            # the name under which the merged program starts its helper
    base.HERE = work
    if not (work / "repo").exists():
        (work / "repo").mkdir()
        tar = subprocess.run(["git", "archive", "HEAD"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(work / "repo")], input=tar, check=True)
    todo = queue.Queue()
    for n, (page, line, all_steps) in enumerate(all_blocks):
        f = work / "runs" / f"{n:04d}.json"
        old = json.loads(f.read_text()) if f.exists() else dict(passes={}, seeds=-1)
        if old["seeds"] < seeds and any(s["id"] and not SKIP.search(" ".join([s["program"], *s["given"]])) and (not parts or any(p in s["program"] for p in parts)) for s in all_steps):
            todo.put((f, page, line, all_steps, old))
    print(f"{len(number)} commands of {len({k[0] for k in number})} programs in {len(all_blocks)} blocks, {todo.qsize()} blocks to run", flush=True)

    def worker(i):
        w = work / f"w{i}"
        if not (w / "repo").exists():
            shutil.copytree(work / "repo", w / "repo")
            time.sleep(1)
        (w / "home").mkdir(exist_ok=True)
        while True:
            try:
                f, page, line, all_steps, old = todo.get_nowait()
            except queue.Empty:
                return
            try:
                f.write_text(json.dumps(dict(page=page, line=line, seeds=seeds, **run_block(w, root, names, all_steps, seeds, old["passes"]))))
            except Exception as e:                                 # one odd block must not stop the others
                print("block", f.name, page, line, repr(e), flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(int(os.environ.get("AUDIT_JOBS", 4)))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def crossings(a, b):
    """[(kind, line, line)] for the lines of two runs that differ in a verdict word, or in a p or another number across a limit."""
    found, x, y = [], {"": a["out"], **a["files"]}, {"": b["out"], **b["files"]}
    for name in x:
        p, q = base.lines(x[name]), base.lines(y.get(name, ""))
        if len(p) != len(q):
            found.append(("length", f"[{name}] {len(p)} lines", f"{len(q)} lines"))
            continue
        for u, v in zip(p, q):
            if u == v:
                continue
            if [w.lower() for w in WORD.findall(u)] != [w.lower() for w in WORD.findall(v)]:
                found.append(("word", u, v))
            elif any((float(m) <= t) != (float(n) <= t) for m, n in zip(P.findall(u), P.findall(v)) for t in LIMITS):
                found.append(("p", u, v))
            elif len(m := NUMBER.findall(u)) == len(n := NUMBER.findall(v)) and any(
                    0 < float(c) < .2 and 0 < float(d) < .2 and (float(c) <= .05) != (float(d) <= .05) for c, d in zip(m, n)):
                found.append(("number", u, v))
            elif any(m != n and .004 <= float(m) <= .09 for m, n in zip(P.findall(u), P.findall(v))):
                found.append(("near", u, v))                       # a p that other shuffles move and that lies close to a limit
    return found


def reach(block):
    """For each step of a block: does it draw random numbers itself ("own"), read a file or the print of a step that did ("reads"), or neither ("")?"""
    out, drawn, bare = [], set(), lambda w: re.sub(r"^\$O(UT)?[./]?", "", w)
    for s, a in zip(block["steps"], block["passes"]["0"]):
        used = {k.split("/OUT/")[-1] for k in a["opened"] if "/OUT/" in k} | {bare(w) for w in re.findall(r"\$O\S*", a["args"])}
        if s["stdin"] and s["stdin"] != "|":
            used.add(bare(s["stdin"]))
        reads = s["stdin"] == "|" and out and out[-1] or used & drawn or any(d.startswith(u + "/") for u in used if u for d in drawn)
        out.append("own" if seeded(a) else "reads" if reads else "")
        if out[-1]:
            drawn |= {bare(f) for f in a["files"]}
    return out


def results(work):
    rows = {}
    for f in sorted((Path(work) / "runs").glob("*.json")):
        block = json.loads(f.read_text())
        for n, (s, touched) in enumerate(zip(block["steps"], reach(block))):
            runs = [block["passes"][k][n] for k in sorted(block["passes"], key=int)]
            a = runs[0]
            if s["id"] is None or (s["program"], a["args"]) in rows and rows[s["program"], a["args"]]["result"] not in ("error", "input missing", "no seed set"):
                continue
            last = (a["err"].strip().splitlines() or a["out"].strip().splitlines() or [""])[-1][:110]
            changed, found = 0, []
            if a["code"] == "time":
                result = "too slow"
            elif a["code"] not in (0, 1, 2) or "Traceback" in a["err"] or a["code"] and not [k for k in a["opened"] if k[0] != "["]:
                result = "input missing" if re.search("No such file|usage|missing|not found|SHA|sha|checksum|hash|required|stdin", last) else "error"
            elif not touched:
                result = "no seed set"
            elif len(runs) == 1:
                result = "too slow"                                    # the step that draws ran out of time, so there was no second run
            else:
                found = [c for r in runs[1:] for c in [crossings(a, r)]]
                changed = sum((r["out"], r["files"]) != (a["out"], a["files"]) for r in runs[1:])
                kinds = {k for c in found for k, _, _ in c}
                stops = any("Traceback" in r["err"] for r in runs[1:])
                late = any(r["code"] == "time" for r in runs[1:])          # the first run was just in time, a later one was not
                result = "too slow" if late else "stops" if stops else "same" if not changed else next((k for k in ("word", "p", "number", "near", "length") if k in kinds), "no crossing")
            rows[s["program"], a["args"]] = dict(program=s["program"], arguments=a["args"], result=result, seeds=len(runs) - 1, changed=changed,
                                                 crossed=sum(any(k in ("word", "p", "number") for k, _, _ in c) for c in found), seconds=a["sec"],
                                                 page=block["page"], note=last if result in ("error", "input missing") else "", found=found)
    return [rows[k] for k in sorted(rows)]


def main():
    what, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "run" and len(rest) > 1:
        run(rest[0], rest[1], int(rest[2]) if len(rest) > 2 else 2, rest[3:])
    elif what == "table" and rest:
        rows = results(rest[0])
        print(len(rows), "commands,", ", ".join(f"{n} {k}" for k, n in Counter(r["result"] for r in rows).most_common()))
        if len(rest) > 1:
            with open(rest[1], "w", newline="") as f:
                w = csv.DictWriter(f, [k for k in rows[0] if k not in ("found", "seconds")], extrasaction="ignore", lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
    elif what == "show" and len(rest) == 2:
        for r in results(rest[0]):
            if rest[1] in r["program"] and r["result"] in ("word", "p", "number", "near"):
                print("\n##", r["program"], r["arguments"], "|", r["result"], f'{r["crossed"]} of {r["seeds"]}', "|", r["page"])
                for k, c in enumerate(r["found"], 1):
                    for kind, u, v in c[:12]:
                        if kind != "length":
                            print(f"  {k} {kind}\n   - {u[:300]}\n   + {v[:300]}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
