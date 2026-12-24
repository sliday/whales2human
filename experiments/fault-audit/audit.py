"""The audit behind commands.csv: which published programs print another result once the faults of #1927 are mended?

  python3 audit.py list                             programs that read S06 depth, and their published commands
  python3 audit.py run INPUTS WORK [part of a name] run them raw and mended, every block of a page in its own order
  python3 audit.py table WORK                       sort the runs and compare them with commands.csv

Start it in the root of a checkout. INPUTS holds the inputs under the names that the commands use, WORK is a new folder outside
the checkout. The numbers in commands.csv are those of main at 4ba6d7d26. On macOS the programs have no network, write only to
their own folder and cannot read keys. On other systems nothing stops them: use a container. About three hours of processor time
for everything, and 2 GB of disk for the copies of the repository in WORK. A few of the programs start several processes of their own.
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
TESTED = ("same", "differs")
LONG = re.compile(r"-?\d+\.\d{8,}(?:[eE][-+]?\d+)?|-?\d(?:\.\d+)?[eE]-\d+")
HOME = str(Path.home())
FENCE = ('(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "%s")(subpath "/dev"))(deny file-read* '
         + "".join(f'(subpath "{HOME}/{x}")' for x in (".ssh", ".aws", ".config", ".claude", "Library/Keychains", "Documents")) + ")")


# ---- which programs, which commands

def tracked(kind):
    names = subprocess.run(["git", "ls-files", kind], capture_output=True, text=True, check=True).stdout.split()
    return [f for f in names if not f.startswith("experiments/fault-audit/")]


def readers():
    """Programs that hold `loadmat`, the variable p and `prh` or S06, and all programs that import one of them."""
    text = {f: Path(f).read_text(errors="replace") for f in tracked("*.py")}
    direct = {f for f, s in text.items() if "loadmat" in s and re.search(r"""["']p["']|\.p\b""", s) and re.search(r"prh|S06", s)}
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


def steps(line, env, folder, page, depth, programs):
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
            f = next((y for y in places if y in depth), None) or next((y for y in places if y in programs), None)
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


def blocks(depth, programs):
    """[(page, line, steps)] for every block with a command of a program that reads depth. Equal commands share a number."""
    out, given = [], {}
    for page in tracked("*.md"):
        for start, text in fenced(Path(page).read_text(errors="replace")):
            env, folder, all_steps = {}, "", []
            for line in re.sub(r"\|\s*\n", "| ", re.sub(r"\\\n\s*", " ", text)).splitlines():
                now, folder = steps(re.sub(r"^\s*\$ ", "", line).strip(), env, folder, page, depth, programs)
                all_steps += now
            if any(s["program"] in depth for s in all_steps):
                out.append((page, start, all_steps))
                for s in all_steps:
                    if s["program"] in depth and s["given"] not in given.setdefault(s["program"], []):
                        given[s["program"]].append(s["given"])
    number = {(f, *a): None for f in sorted(given) for a in given[f]}
    number = {k: f"{n:04d}" for n, k in enumerate(number)}
    for _, _, all_steps in out:
        for s in all_steps:
            s["id"] = number.get((s["program"], *s["given"])) if s["program"] in depth else None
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
        elif "/" not in b and b in names and not b.startswith("S0"):
            b = str(names[b])
        done.append(option + b)
    return done


def once(s, mode, work, root, names, printed):
    """Run one step. Returns its exit code, text, files and the S06 files it opened."""
    out, repo, log, start = work / "OUT", work / "repo", work / "log", time.time()
    log.write_text("")
    args = place(s["given"], root, out, names)
    stdin = subprocess.DEVNULL
    if s["stdin"]:
        (work / "in").write_text(printed if s["stdin"] == "|" else Path(place([s["stdin"]], root, out, names)[0]).read_text(errors="replace"))
        stdin = open(work / "in")
    command = [sys.executable, "-I", "-B", str(HERE / "mended.py"), mode, s["program"], *args]
    if sys.platform == "darwin":
        command = ["/usr/bin/sandbox-exec", "-p", FENCE % work.resolve(), *command]
    env = dict(PATH="/usr/bin:/bin", HOME=str(work / "home"), TMPDIR=str(out), MENDED_LOG=str(log), PYTHONDONTWRITEBYTECODE="1",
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


def run_block(work, root, names, all_steps):
    """All steps that read depth, and before them the steps that write a file they name. Raw, mended and, if needed, raw again."""
    todo = []
    for k in range(len(all_steps) - 1, -1, -1):
        s = all_steps[k]
        if s["id"] or any(tail(s) & tail(t) for t in todo if t["id"]) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    todo, passes = todo[::-1], {}
    for name, mode in (("raw", "raw"), ("mended", "run"), ("again", "raw")):
        if name == "again" and all((a["out"], a["files"]) == (b["out"], b["files"]) for a, b in zip(passes["raw"], passes["mended"])):
            break
        shutil.rmtree(work / "OUT", ignore_errors=True)
        (work / "OUT").mkdir()
        passes[name], printed, maker = [], "", {}
        for s in todo:
            if name != "raw" and passes["raw"][len(passes[name])]["code"] == "time":
                passes[name].append(passes["raw"][len(passes[name])])          # too slow once is enough
                continue
            made = set(os.listdir(work / "OUT"))
            first = {maker[n] for n in tail(s) & made if n in maker} | ({len(passes[name]) - 1} if s["stdin"] == "|" else set())
            try:
                r, printed = once(s, mode, work, root, names, printed)
            except FileNotFoundError as e:
                r = dict(code="stdin", sec=0, out="", err=f"input missing: {Path(str(e.filename)).name}", files={}, opened={}, args="")
            for n in set(os.listdir(work / "OUT")) - made:
                maker[n] = len(passes[name])
            passes[name].append(r | dict(first=sorted(first)))
    return [dict(id=s["id"], program=s["program"], stdin=s["stdin"], first=passes["raw"][k]["first"], **{n: p[k] for n, p in passes.items()})
            for k, s in enumerate(todo)]


def run(root, work, part=""):
    direct, depth, programs = readers()
    all_blocks, number = blocks(depth, programs)
    root, work = Path(root).resolve(), Path(work).resolve()
    names = {}
    for f in root.rglob("*"):
        names.setdefault(f.name, f)
    wanted = {n for k, n in number.items() if part in k[0]}
    (work / "runs").mkdir(parents=True, exist_ok=True)
    if not (work / "repo").exists():
        (work / "repo").mkdir()
        tar = subprocess.run(["git", "archive", "HEAD"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(work / "repo")], input=tar, check=True)
    jobs = queue.Queue()
    for n, (page, line, all_steps) in enumerate(all_blocks):
        if any(s["id"] in wanted for s in all_steps) and not (work / "runs" / f"{n:04d}.json").exists():
            jobs.put((n, page, line, all_steps))
    print(jobs.qsize(), "blocks to run", flush=True)

    def worker(i):
        w = work / f"w{i}"
        if not (w / "repo").exists():
            shutil.copytree(work / "repo", w / "repo")
            time.sleep(1)
        (w / "home").mkdir(exist_ok=True)
        while True:
            try:
                n, page, line, all_steps = jobs.get_nowait()
            except queue.Empty:
                return
            try:
                done = run_block(w, root, names, all_steps)
            except Exception as e:                                 # one odd block must not stop the others
                print("block", n, page, line, repr(e), flush=True)
                continue
            (work / "runs" / f"{n:04d}.json").write_text(json.dumps(dict(page=page, line=line, steps=done)))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(max(1, (os.cpu_count() or 2) * 2 // 3))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


# ---- sorting them

def lines(text):
    """Lines of an output with long numbers cut to nine digits. Later digits can differ between two equal runs."""
    return LONG.sub(lambda m: f"{float(m[0]):.9g}", text).splitlines()


def moved(a, b, c):
    """Does the mended run change a line that two raw runs share?"""
    texts = [{"": r["out"], **r["files"]} for r in (a, b, c or a)]
    for name in set(texts[0]) | set(texts[1]):
        x, y, z = (lines(t.get(name, "")) for t in texts)
        if len(x) == len(y) == len(z):
            if any(p != q for p, q, r in zip(x, y, z) if p == r):
                return True
        elif x != y:
            return True
    return False


def verdict(block, k):
    """(result, note) of one step."""
    s = block["steps"][k]
    a, b = s["raw"], s["mended"]
    last = (a["err"].strip().splitlines() or a["out"].strip().splitlines() or [""])[-1][:110]
    faulty = lambda k: "1" in block["steps"][k]["raw"]["opened"].values() or any(map(faulty, block["steps"][k]["first"]))
    if "time" in (a["code"], b["code"]):
        return "too slow", ""
    if any(isinstance(c, int) and c < 0 for c in (a["code"], b["code"])):
        return "error", "killed"
    if a["code"] != 0 and ("Traceback" in a["err"] or not a["opened"]):
        if a["opened"]:
            return "error after reading depth", last
        return "input missing" if re.search("No such file|usage|IsADir|missing|not found|SHA|sha|checksum|hash|required", last) else "error", last
    if not faulty(k):
        return ("no faulty file" if a["opened"] else "no S06 depth read"), ""
    return ("differs" if moved(a, b, s.get("again")) else "same"), ""


def table(work):
    """The result of each command beside commands.csv. A command in two blocks counts as differs, else as same, else as untested."""
    now, rank = {}, lambda r: TESTED.index(r) if r in TESTED else -1
    old = {(r["program"], r["arguments"]): r for r in csv.DictReader(open(HERE / "commands.csv"))}
    for f in sorted((Path(work) / "runs").glob("*.json")):
        block = json.loads(f.read_text())
        for k, s in enumerate(block["steps"]):
            if s["id"]:
                r, key = verdict(block, k), (s["program"], s["raw"]["args"])
                first = " ".join(block["steps"][j]["id"] or block["steps"][j]["program"] for j in s["first"])
                if key not in now or rank(r[0]) > rank(now[key][0]):
                    now[key] = (*r, first, f'{block["page"]}:{block["line"]}')
    print("commands:", len(now), dict(Counter(v[0] for v in now.values())))
    for key, v in sorted(now.items()):
        was = old[key]["result"] if key in old else "not there"
        if v[0] != was:
            print(*key, "| table:", was, "| now:", *v)


if __name__ == "__main__":
    what, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "list":
        direct, depth, programs = readers()
        found, number = blocks(depth, programs)
        print(f"{len(direct)} programs read depth, {len(depth)} with those that import them")
        print(f"{len({k[0] for k in number})} have a published command, {len(number)} commands in {len(found)} blocks")
        for k, n in number.items():
            print(n, *k)
    elif what == "run" and len(rest) in (2, 3):
        run(*rest)
    elif what == "table" and len(rest) == 1:
        table(*rest)
    else:
        print(__doc__)
