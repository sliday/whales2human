"""The audit behind commands.csv: which published programs print another result on records that end where the tag came off?

  python3 audit.py list                              programs that read S06, and their published commands
  python3 audit.py run WHOLE CUT WORK [part of a name]  run them on both folders of inputs, every block of a page in its own order
  python3 audit.py table WORK                        sort the runs, write WORK/commands.csv and compare it with the one here
  python3 audit.py read WORK [part of a name] [cut]  for commands that differ: numbers that change sign or cross .01, .05 or .1, and words

Start it in the root of a checkout. WHOLE holds the inputs under the names that the commands use, CUT is the copy that cut.py makes of
it, WORK is a new folder outside the checkout. The numbers in commands.csv are those of main at 9973cf3e2. On macOS the programs have
no network, write only to their own folder and cannot read keys. On other systems nothing stops them: use a container. About six hours
of run time for everything, spread over half of the cores, and 2 GB of disk for the copies of the repository in WORK. The rules for
commands and blocks are those of the audit of sensor faults (#2032).
"""
import csv
import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = float(os.environ.get("AUDIT_LIMIT", 120))                  # s for one command
ORDER = "same", "differs", "stops on the cut records"               # tested, from the least to the most that a cut can do
PASSES = dict(whole=("cut.py", "whole"), cut=("cut.py", "run"), again=("cut.py", "whole"), inside=("inside.py",))
LONG = re.compile(r"-?\d+\.\d{8,}(?:[eE][-+]?\d+)?|-?\d(?:\.\d+)?[eE]-\d+")
HOME = str(Path.home())
FENCE = ('(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "%s")(subpath "/dev"))(deny file-read* '
         + "".join(f'(subpath "{HOME}/{x}")' for x in (".ssh", ".aws", ".config", ".claude", "Library/Keychains", "Documents")) + ")")


# ---- which programs, which commands

def tracked(kind):
    names = subprocess.run(["git", "ls-files", kind], capture_output=True, text=True, check=True).stdout.split()
    return [f for f in names if not f.startswith("experiments/off-whale-audit/")]


def readers():
    """Programs that hold `loadmat` and `prh` or S06, and all programs that import one of them."""
    text = {f: Path(f).read_text(errors="replace") for f in tracked("*.py")}
    direct = {f for f, s in text.items() if "loadmat" in s and re.search(r"prh|S06", s)}
    named, uses = defaultdict(list), defaultdict(set)
    for f in text:
        named[Path(f).stem].append(f)
    for f, s in text.items():
        for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", s, re.M):
            for n in re.split(r"[, ]+", m[1] or m[2]):
                same = named.get(n.split(".")[-1], [])
                uses[f].update(g for g in same if len(same) == 1 or Path(g).parent == Path(f).parent)
    found = set(direct)
    while more := {f for f in text if f not in found and uses[f] & found}:
        found |= more
    return direct, found, set(text)


def fenced(text):
    """Code blocks of a page with the number of their first line. A fence with a word opens a block, also inside one that was left open."""
    block, shell = None, ("", "sh", "bash", "shell", "console", "zsh", "text")
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*(`{3,}|~{3,})\s*(\S*)", line)
        if m:
            if block is not None and kind in shell:
                yield start, "\n".join(block)
            block, start, kind = ([], n + 1, m[2].lower()) if block is None or m[2] else (None, 0, "")
        elif block is not None:
            block.append(line)


def steps(line, env, folder, page, reading, programs):
    """Python commands of one shell line, with < > >> | and tee. Returns the steps and the folder after a `cd`."""
    found, parts, part = [], [], []
    try:
        words = shlex.split(re.sub(r"(;|&&|\|\||\|)", r" \1 ", line), comments=True)
    except ValueError:
        return found, folder
    for w in words + [";"]:
        if w in (";", "&&", "||", "|"):
            parts.append((part, w))
            part = []
        else:
            part.append(w)
    before = None                                                  # step whose output runs into this part
    for q, end in parts:
        while q and q[0] in ("export", "do", "then"):
            q = q[1:]
        while q and re.match(r"[A-Za-z_]\w*=", q[0]):
            k, v = q[0].split("=", 1)
            env[k], q = v, q[1:]
        for _ in range(3):
            q = [re.sub(r"\$\{?(\w+)\}?", lambda m: env.get(m[1], m[0]), x) for x in q]
        now = None
        if q[:1] == ["cd"] and len(q) > 1:
            folder = q[1]
        elif q[:1] == ["tee"] and before and len(q) > 1:
            before["stdout"] = q[-1]
        k = next((k for k, x in enumerate(q) if x.endswith(".py")), None)
        if k is not None:
            x = q[k].removeprefix("./")
            places = x, "experiments/" + x, folder + "/" + x, str(Path(page).parent / x)
            f = next((y for y in places if y in reading), None) or next((y for y in places if y in programs), None)
            if f:
                rest = q[k + 1:]
                cut = next((j for j, y in enumerate(rest) if re.match(r"[0-9&]*[<>]", y)), len(rest))
                now = dict(program=f, given=rest[:cut], stdin="|" if before else None, stdout=None)
                for j in range(cut, len(rest)):
                    m = re.fullmatch(r"([1&]?)(<|>>?)(.*)", rest[j])
                    to = m and (m[3] or (rest[j + 1] if j + 1 < len(rest) else ""))
                    if to and not to.startswith(("&", "/dev/")):
                        now["stdin" if m[2] == "<" else "stdout"] = to
                found.append(now)
        before = now if end == "|" else None
    return found, folder


def blocks(reading, programs):
    """[(page, line, steps)] for every block with a command of a program that reads a record. Equal commands share a number."""
    out, given = [], {}
    for page in tracked("*.md"):
        for start, text in fenced(Path(page).read_text(errors="replace")):
            env, folder, all_steps = {}, "", []
            for line in re.sub(r"\|\s*\n", "| ", re.sub(r"\\\n\s*", " ", text)).splitlines():
                now, folder = steps(re.sub(r"^\s*\$ ", "", line).strip(), env, folder, page, reading, programs)
                all_steps += now
            if any(s["program"] in reading for s in all_steps):
                out.append((page, start, all_steps))
                for s in all_steps:
                    if s["program"] in reading and s["given"] not in given.setdefault(s["program"], []):
                        given[s["program"]].append(s["given"])
    number = {(f, *a): None for f in sorted(given) for a in given[f]}
    number = {k: f"{n:04d}" for n, k in enumerate(number)}
    for _, _, all_steps in out:
        for s in all_steps:
            s["id"] = number.get((s["program"], *s["given"])) if s["program"] in reading else None
    return out, number


# ---- running them

ALIAS = dict(S06="S06", SENSORS="S06", MOTION="S06", S19A="retag.csv", WEAR="deployments.csv", D=".", RETAG="retag.csv", ROLES="retag.csv",
             CLICKS="clall.txt", S01="S01/sperm-whale-dialogues.csv", S02="pacific_coda_data.csv")
FOLDER = r"^(\$HOME/whales2human-inputs|\$PWD/\.\./[\w-]+|\$HOME/[\w-]*inputs[\w-]*|\.\./[\w-]*(inputs|data)[\w-]*|/path/outside/the/repository|/path/to|\$[A-Z]\w*)(?=/|$)"


def place(given, root, out, names):
    """Published arguments as local paths. First a file that this block has made, then an input by its place or its name. All
    other names of files are outputs and go to `out`."""
    words, done = [], []
    for a in given:
        words += a.split() if re.search(r"\s(--|\$)", a) else [a]
    for a in words:
        m = re.match(r"(--[\w-]+=)(.*)", a)
        option, a = (m[1], m[2]) if m else ("", a)
        made = out / Path(a).name
        if Path(a).suffix and made.exists():
            done.append(option + str(made))
            continue
        if "mktemp" in a:
            n = a.split("/", 1)[1].replace(")", "") if "/" in a else ""
            a = str(root / n) if not n or (root / n).exists() or Path(n).name in names else str(out / n)
        a = re.sub(r"\$\{D:.*", "$D", a)
        a = re.sub(r"^\$\{?(\w+)\}?$", lambda m: str(root / ALIAS[m[1]]) if m[1] in ALIAS else m[0], a)
        b = re.sub(FOLDER, str(root), a)
        n = Path(b).name
        if b.startswith(f"{root}/") and not Path(b).exists():
            b = str(root / "S06") if "S06" in n else str(names[n]) if n in names else \
                str(root) if "." not in n and ("input" in a or not option and not done) else str(out / n)
        elif b in ("S06", "S06_NEW") and not option:               # one folder, or two that share the records
            b = str(root / ("S06_OLD" if b == "S06" and "S06_NEW" in words else b))
        elif "/" not in b and b in names and not b.startswith("S0"):
            b = str(names[b])
        done.append(option + b)
    return done


def once(s, how, work, root, names, printed):
    """Run one step in one of the PASSES on the inputs in `root`. Returns its exit code, text, files and the S06 files it opened."""
    out, repo, log, start = work / "OUT", work / "repo", work / "log", time.time()
    log.write_text("")
    args = place(s["given"], root, out, names)
    stdin = subprocess.DEVNULL
    if s["stdin"]:
        (work / "in").write_text(printed if s["stdin"] == "|" else Path(place([s["stdin"]], root, out, names)[0]).read_text(errors="replace"))
        stdin = open(work / "in")
    helper, *mode = PASSES[how]
    command = [sys.executable, "-I", "-B", str(HERE / helper), *mode, *([str(root)] if how == "cut" else []), s["program"], *args]
    if sys.platform == "darwin":
        command = ["/usr/bin/sandbox-exec", "-p", FENCE % work.resolve(), *command]
    env = dict(PATH="/usr/bin:/bin", HOME=str(work / "home"), TMPDIR=str(out), CUT_LOG=str(log), PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", LANG="en_US.UTF-8", MPLBACKEND="Agg")
    with open(work / "o", "wb") as o, open(work / "e", "wb") as e:
        p = subprocess.Popen(command, cwd=repo, env=env, stdin=stdin, stdout=o, stderr=e, start_new_session=True)
        try:
            code = p.wait(LIMIT)
        except subprocess.TimeoutExpired:
            code = "time"
        try:
            os.killpg(p.pid, 9)
        except (ProcessLookupError, PermissionError):
            pass
        p.wait()
    printed, files = (work / "o").read_text(errors="replace"), {}
    if s["stdout"]:
        to = Path(place([s["stdout"]], root, out, names)[0])
        if to.is_relative_to(out):
            to.write_text(printed)
    for base in (repo, out):
        for d, _, fs in os.walk(base):
            for f in map(Path(d).joinpath, fs):
                if f.lstat().st_ctime < start - .01:
                    continue
                if f.stat().st_size < 5e6:
                    files[str(f.relative_to(base))] = f.read_text(errors="replace")
                if base == repo:                                   # the next command sees the published file again
                    f.unlink()
                    first = work.parent / "repo" / f.relative_to(repo)
                    if first.exists():
                        shutil.copy2(first, f)
    clean = lambda t: t.replace(str(out), "$O").replace(str(work), "W").replace(str(root), "$D")
    opened = dict(x.rsplit(" ", 1) for x in log.read_text().splitlines())
    return dict(code=code, sec=round(time.time() - start, 1), out=clean(printed), err=clean((work / "e").read_text(errors="replace"))[-2000:],
                files={k: clean(v) for k, v in files.items()}, opened=opened, args=clean(" ".join(args))), printed


def tail(s):
    """Names of the files that a step mentions: those with an ending and those in a temporary folder, such as "$(mktemp -d)/dev"."""
    words = [re.sub(r"^--[\w-]+=", "", a) for a in [*s["given"], s["stdin"] or "", s["stdout"] or ""]]
    return {Path(a).name for a in words if Path(a).suffix or "mktemp/" in a}


def run_block(work, roots, names, all_steps, before=None):
    """All steps that read a record, and before them the steps that write a file they name, in each of the PASSES that is missing in
    `before`. The last two are needed only if the first two differ."""
    todo = []
    for k in range(len(all_steps) - 1, -1, -1):
        s = all_steps[k]
        if s["id"] or any(tail(s) & tail(t) for t in todo if t["id"]) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    todo = todo[::-1]
    passes = {n: [s[n] for s in before["steps"]] for n in PASSES if before and n in before["steps"][0]}
    for name in PASSES:
        if name in passes:
            continue
        if name in ("again", "inside") and all((a["out"], a["files"]) == (b["out"], b["files"]) for a, b in zip(passes["whole"], passes["cut"])):
            break
        shutil.rmtree(work / "OUT", ignore_errors=True)
        (work / "OUT").mkdir()
        passes[name], printed, maker = [], "", {}
        for s in todo:
            if name != "whole" and passes["whole"][len(passes[name])]["code"] == "time":
                passes[name].append(passes["whole"][len(passes[name])])        # too slow once is enough
                continue
            made = set(os.listdir(work / "OUT"))
            first = {maker[n] for n in tail(s) & made if n in maker} | ({len(passes[name]) - 1} if s["stdin"] == "|" else set())
            try:
                r, printed = once(s, name, work, roots[name == "cut"], names[name == "cut"], printed)
            except FileNotFoundError as e:
                r = dict(code="stdin", sec=0, out="", err=f"input missing: {Path(str(e.filename)).name}", files={}, opened={}, args="")
            for n in set(os.listdir(work / "OUT")) - made:
                maker[n] = len(passes[name])
            passes[name].append(r | dict(first=sorted(first)))
    if "inside" not in passes:
        passes["equal"] = [True] * len(todo)
    return [dict(id=s["id"], program=s["program"], stdin=s["stdin"], first=passes["whole"][k]["first"], **{n: p[k] for n, p in passes.items()})
            for k, s in enumerate(todo)]


def run(whole, cut, work, part=""):
    direct, reading, programs = readers()
    all_blocks, number = blocks(reading, programs)
    roots, work = [Path(whole).resolve(), Path(cut).resolve()], Path(work).resolve()
    names = [{}, {}]
    for root, found in zip(roots, names):
        for f in sorted(root.rglob("*")):
            found.setdefault(f.name, f)
    wanted = {n for k, n in number.items() if part in k[0]}
    (work / "runs").mkdir(parents=True, exist_ok=True)
    if not (work / "repo").exists():
        (work / "repo").mkdir()
        tar = subprocess.run(["git", "archive", "HEAD"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(work / "repo")], input=tar, check=True)
    jobs = queue.Queue()
    for n, (page, line, all_steps) in enumerate(all_blocks):
        done = work / "runs" / f"{n:04d}.json"
        before = json.loads(done.read_text()) if done.exists() else None
        if any(s["id"] in wanted for s in all_steps) and not (before and set(before["steps"][0]) & {"inside", "equal"}):
            jobs.put((n, page, line, all_steps, before))
    print(jobs.qsize(), "blocks to run", flush=True)

    def worker(i):
        w = work / f"w{i}"
        if not (w / "repo").exists():
            shutil.copytree(work / "repo", w / "repo")
            time.sleep(1)
        (w / "home").mkdir(exist_ok=True)
        while True:
            try:
                n, page, line, all_steps, before = jobs.get_nowait()
            except queue.Empty:
                return
            try:
                done = run_block(w, roots, names, all_steps, before)
            except Exception as e:                                 # one odd block must not stop the others
                print("block", n, page, line, repr(e), flush=True)
                continue
            (work / "runs" / f"{n:04d}.json").write_text(json.dumps(dict(page=page, line=line, steps=done)))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(int(os.environ.get("AUDIT_WORKERS", (os.cpu_count() or 2) // 2)))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


# ---- sorting them

def lines(text):
    """Lines of an output with long numbers cut to nine digits. Later digits can differ between two equal runs."""
    return LONG.sub(lambda m: f"{float(m[0]):.9g}", text).splitlines()


def moved(a, b, c):
    """Does the cut run change a line that two whole runs share?"""
    texts = [{"": r["out"], **r["files"]} for r in (a, b, c or a)]
    for name in set(texts[0]) | set(texts[1]):
        x, y, z = (lines(t.get(name, "")) for t in texts)
        if len(x) == len(y) == len(z):
            if any(p != q for p, q, r in zip(x, y, z) if p == r):
                return True
        elif x != y:
            return True
    return False


def verdict(block, k, how="cut"):
    """(result, note) of one step: the whole run beside the cut run, or beside the run with inside.py."""
    s = block["steps"][k]
    a, b = s["whole"], s[how]
    last = lambda r: (r["err"].strip().splitlines() or r["out"].strip().splitlines() or [""])[-1][:110]
    came_off = lambda k: "1" in block["steps"][k]["whole"]["opened"].values() or any(map(came_off, block["steps"][k]["first"]))
    failed = lambda r: r["code"] != 0 and ("Traceback" in r["err"] or not r["opened"] and not r["out"])
    if "time" in (a["code"], b["code"]):
        return "too slow", ""
    if any(isinstance(c, int) and c < 0 for c in (a["code"], b["code"])):
        return "error", "killed"
    if failed(a):
        missing = re.search("No such file|usage|IsADir|missing|not found|SHA|sha|checksum|hash|required", last(a))
        return "error after reading a record" if a["opened"] else "input missing" if missing else "error", last(a)
    if not came_off(k):
        return ("record ends on the whale" if a["opened"] else "no record read"), ""
    if failed(b):
        return "stops on the cut records", last(b)
    return ("differs" if moved(a, b, s.get("again")) else "same"), ""


def results(work, how="cut"):
    """{(program, arguments): (result, note, block, step)}. In two blocks a command counts as differs, else as same."""
    now, rank = {}, lambda r: ORDER.index(r) if r in ORDER else -1
    for f in sorted((Path(work) / "runs").glob("*.json")):
        block = json.loads(f.read_text())
        for k, s in enumerate(block["steps"]):
            if s["id"]:
                r, key = verdict(block, k, how if how in s else "cut"), (s["program"], s["whole"]["args"])
                if key not in now or rank(r[0]) > rank(now[key][0]):
                    now[key] = (*r, block, k)
    return now


def table(work):
    """records: only the records end where the tag came off. both: later rows of S01, S19A and S429C are left out too."""
    both, records, old = results(work), results(work, "inside"), {}
    if (HERE / "commands.csv").exists():
        old = {(r["program"], r["arguments"]): (r["records"], r["both"]) for r in csv.DictReader(open(HERE / "commands.csv"))}
    with open(Path(work) / "commands.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["program", "arguments", "records", "both", "page", "note"])
        for key, (result, note, block, k) in sorted(both.items()):
            w.writerow([*key, records[key][0], result, f'{block["page"]}:{block["line"]}', records[key][1] or note])
    for name, now in (("records", records), ("both", both)):
        print(name, "| commands:", len(now), dict(Counter(v[0] for v in now.values()).most_common()))
        best = {k[0]: v[0] for k, v in sorted(now.items(), key=lambda x: ORDER.index(x[1][0]) if x[1][0] in ORDER else -1)}
        print(name, "| programs:", len(best), dict(Counter(best.values()).most_common()))
    for key in sorted(both):
        if old and (records[key][0], both[key][0]) != old.get(key):
            print(*key, "| table:", old.get(key), "| now:", records[key][0], both[key][0], both[key][1])


NUMBER = re.compile(r"[-+\u2212]?\d+\.?\d*(?:[eE][-+]?\d+)?")


def read(work, part="", how="inside"):
    """What to read next to the page. Lines with the same words are compared in their order, if there are as many of them in both
    runs. Shown are numbers that change sign or cross .01, .05 or .1, and words that only one run prints on three lines or fewer."""
    value, shape = lambda x: float(x.replace("\u2212", "-")), lambda x: NUMBER.sub("#", x)
    for (program, args), (result, note, block, k) in sorted(results(work, how).items()):
        if part not in program or result not in ORDER[1:]:
            continue
        s, hits = block["steps"][k], []
        texts = [{"": r["out"], **r["files"]} for r in (s["whole"], s[how], s.get("again", s["whole"]))]
        for name in texts[0]:
            a, b, c = ({}, {}, {})
            for text, found in zip(texts, (a, b, c)):
                for x in lines(text.get(name, "")):
                    found.setdefault(shape(x), []).append(x)
            for w in [*a, *(w for w in b if w not in a)]:
                x, y, z = a.get(w, []), b.get(w, []), c.get(w, [])
                if len(x) != len(y):
                    if max(len(x), len(y)) <= 3 and len(x) == len(z):
                        hits += [f"  - {t[:170]}" for t in x] + [f"  + {t[:170]}" for t in y]
                    continue
                for p, q, r in zip(x, y, z if len(z) == len(x) else x):
                    if p == q or p != r:
                        continue
                    for u, v in zip(NUMBER.findall(p), NUMBER.findall(q)):
                        i, j = value(u), value(v)
                        limit = any((i - t) * (j - t) < 0 for t in (.01, .05, .1)) and 0 <= i <= 1 and 0 <= j <= 1 and "." in u
                        if i * j < 0 or limit and re.search(r"\bp\b|p=|p_|_p\b|sided|chance|share", p):
                            hits.append(f"  {'SIGN' if i * j < 0 else 'LIMIT'} {u} -> {v} | {p[:140]}")
        print(f"## {program} {args}\n   {block['page']}:{block['line']} | {result} {note}")
        print("\n".join(hits[:60] + [f"  and {len(hits) - 60} more"] * (len(hits) > 60)))


if __name__ == "__main__":
    what, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "list":
        direct, reading, programs = readers()
        found, number = blocks(reading, programs)
        print(f"{len(direct)} programs read a record, {len(reading)} with those that import them")
        print(f"{len({k[0] for k in number})} have a published command, {len(number)} commands in {len(found)} blocks")
        for k, n in number.items():
            print(n, *k)
    elif what == "run" and len(rest) in (3, 4):
        run(*rest)
    elif what == "table" and len(rest) == 1:
        table(*rest)
    elif what == "read" and len(rest) in (1, 2, 3):
        read(*rest)
    else:
        print(__doc__)
