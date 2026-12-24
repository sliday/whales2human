"""Run the published commands again on corrected inputs and list the ones that print something else.

  python3 tools/rerun.py list                         the published commands
  python3 tools/rerun.py run WORK INPUTS NAME=FOLDER [NAME=FOLDER ...]    run them, then print the tables
  python3 tools/rerun.py table WORK NAME [OUT.csv]    the result of every command for one correction
  python3 tools/rerun.py show WORK NAME PART          the lines that differ, for programs whose path holds PART

  --reads REGEX   only programs that hold REGEX, for example 'prh|S06': in their text, in a list of files that they name, in a program that they
                  import, name or are given
  --only PART     only programs whose path holds PART        --limit 120   seconds for one command
  --jobs 4        commands at a time                         --unfenced    run although nothing fences the programs in

Start it in the root of a checkout. INPUTS holds the inputs under the names that the commands use. FOLDER holds the corrected files
only, each at its place in INPUTS. WORK is a new folder outside the checkout. See tools/rerun.md.

The reading of commands and the comparison come from experiments/fault-audit/audit.py (#2032) by @sergey-nechaev.
"""
import csv
import difflib
import hashlib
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

HERE, KINDS = Path(__file__).resolve(), ("md5", "sha1", "sha256", "sha512")
HOME = str(Path.home())
LISTS = (".sha256", ".json", ".txt", ".csv", ".tsv", ".toml")
OWN = re.compile(r"(?<![\w$/.-])(?:\$(?![DO]\b)\w+|(?:\$[DO]/)?[A-Z][A-Z0-9]*_[A-Z0-9_]+)(?![\w.])")   # a name in a page that the reader must fill in
FENCE = ('(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "%s")(subpath "/dev"))(deny file-read* '
         + "".join(f'(subpath "{HOME}/{x}")' for x in (".ssh", ".aws", ".config", ".claude", "Library/Keychains", "Documents")) + ")")


# ---- inside the process of a program

def child(log, hashes, program, *arguments):
    """Run a program as it is. Note every file it opens, and let a corrected input pass a check of the hash or size of the published one."""
    import multiprocessing
    import runpy
    if "fork" in multiprocessing.get_all_start_methods():
        multiprocessing.set_start_method("fork")                   # the workers of a pool are then noted too
    to = os.open(log, os.O_WRONLY | os.O_APPEND)

    def hook(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            os.write(to, os.path.abspath(os.fsdecode(args[0])).encode() + b"\n")
        elif event == "subprocess.Popen":
            os.write(to, b"[another program]\n")

    published = json.loads(Path(hashes).read_text())
    if published:
        class Hash:
            def __init__(self, real): self.real = real
            def hexdigest(self, *a): return published.get(self.real.hexdigest(*a), self.real.hexdigest(*a))
            def digest(self, *a): return bytes.fromhex(self.hexdigest(*a))
            def copy(self): return Hash(self.real.copy())
            def __getattr__(self, name): return getattr(self.real, name)
        for kind in (*KINDS, "new"):
            setattr(hashlib, kind, lambda *a, _real=getattr(hashlib, kind), **k: Hash(_real(*a, **k)))
        real = os.stat

        def stat(path, *a, **k):
            r = real(path, *a, **k)
            size = None if isinstance(path, int) else published.get(os.path.abspath(os.fsdecode(path)))
            if size is None:
                return r
            return os.stat_result((*r[:6], size, *r[7:10]), {n: getattr(r, n) for n in dir(r) if n.startswith("st_") and n != "st_size"})
        os.stat = stat
    sys.addaudithook(hook)
    sys.argv = [program, *arguments]
    sys.path[0] = str(Path(program).resolve().parent)
    runpy.run_path(program, run_name="__main__")


# ---- which programs, which commands

def tracked(kind):
    return subprocess.run(["git", "ls-files", kind], capture_output=True, text=True, check=True).stdout.splitlines()


def chosen(reads, only):
    """All programs, those to run, and those that belong to them but have no command in a page. A program is chosen if its path holds `only`
    and `reads` is found in its text, in a list of files beside it that it names, in a program that it imports or names (as for `run_path`),
    or in what a published command hands to it."""
    read = lambda f: Path(f).read_text(errors="replace")
    text = {f: read(f) for f in tracked("*.py")}
    named, lists, uses = defaultdict(list), {}, {}
    for f in text:
        named[Path(f).name].append(f)
    for f in tracked("*"):
        if f.endswith(LISTS) and Path(f).is_file() and Path(f).stat().st_size < 1e6:
            lists[f] = None
    found = set()
    for f, s in text.items():
        beside = {str(Path(f).with_name(n)) for n in re.findall(r"[\"'/]([\w.-]+\.\w+)[\"']", s)}
        if re.search(reads, s) or any(re.search(reads, read(g)) for g in beside if g in lists):
            found.add(f)
        names = [n.split(".")[-1] + ".py" for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", s, re.M) for n in re.split(r"[, ]+", m[1] or m[2])]
        names += [Path(n).name for n in re.findall(r"[\"']([\w./-]+\.py)[\"']", s)]
        near = lambda g, same: len(same) == 1 or Path(g).parent == Path(f).parent or Path(g).parent.name in s
        uses[f] = {g for n in names for g in named.get(n, []) if near(g, named[n])}
    given = defaultdict(set)
    for k in blocks(set(text), set(text))[1]:
        given[k[0]].update(k[1:])
    for f, words in given.items():
        if any(re.search(reads, a) for a in words):
            found.add(f)
        uses[f].update(g for a in words if a.endswith(".py") for g in named.get(Path(a).name, []) if g.endswith(a.removeprefix("./")))
    while more := {f for f in text if f not in found and uses[f] & found}:
        found |= more
    found = {f for f in found if only in f and Path(f).resolve() != HERE}
    return set(text), found, sorted(f for f in found if f not in given and re.search("__main__|sys.argv", text[f]))


def fenced(text):
    """Code blocks of a page with the number of their first line."""
    block = None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*(`{3,}|~{3,})\s*(\S*)", line)
        if m and block is None:
            block, start, kind = [], n + 1, m[2].lower()
        elif m:
            if kind in ("", "sh", "bash", "shell", "console", "zsh", "text"):
                yield start, "\n".join(block)
            block = None
        elif block is not None:
            block.append(line)


def steps(line, env, folder, page, wanted, programs):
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
            f = next((y for y in places if y in wanted), None) or next((y for y in places if y in programs), None)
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


def blocks(wanted, programs):
    """[(page, line, steps)] for every block with a command of a wanted program, and the commands. Equal commands share a number."""
    out, given = [], {}
    for page in tracked("*.md"):
        for start, text in fenced(Path(page).read_text(errors="replace")):
            env, folder, all_steps = {}, "", []
            for line in re.sub(r"\|\s*\n", "| ", re.sub(r"\\\n\s*", " ", text)).splitlines():
                now, folder = steps(re.sub(r"^\s*\$ ", "", line).strip(), env, folder, page, wanted, programs)
                all_steps += now
            if any(s["program"] in wanted for s in all_steps):
                out.append((page, start, all_steps))
                for s in all_steps:
                    if s["program"] in wanted and s["given"] not in given.setdefault(s["program"], []):
                        given[s["program"]].append(s["given"])
    number = {k: n for n, k in enumerate((f, *a) for f in sorted(given) for a in given[f])}
    for _, _, all_steps in out:
        for s in all_steps:
            s["id"] = number.get((s["program"], *s["given"])) if s["program"] in wanted else None
    return out, number


# ---- the inputs

ALIAS = dict(S06="S06", SENSORS="S06", MOTION="S06", S19A="retag.csv", WEAR="deployments.csv", D=".", RETAG="retag.csv", ROLES="retag.csv",
             CLICKS="clall.txt", S01="S01/sperm-whale-dialogues.csv", S02="pacific_coda_data.csv")
FOLDER = r"^(\$HOME/whales2human-inputs|\$PWD/\.\./[\w-]+|\$HOME/[\w-]*inputs[\w-]*|\.\./[\w-]*(inputs|data)[\w-]*|/path/outside/the/repository|/path/to|\$[A-Z]\w*)(?=/|$)"


def digests(path):
    made = [hashlib.new(kind) for kind in KINDS]
    with open(path, "rb") as f:
        while part := f.read(1 << 20):
            for h in made:
                h.update(part)
    return [h.hexdigest() for h in made]


def trees(inputs, fixes, work):
    """One folder of inputs per correction and a plain one, all alike but for the corrected files. No symbolic links: some programs
    refuse them. Returns the folders, and for each correction its files."""
    place, changed = {}, {}
    files = {str(Path(d, f).relative_to(inputs)): Path(d, f).resolve() for d, _, fs in os.walk(inputs, followlinks=True) for f in fs}
    for name, folder in {"plain": None, **fixes}.items():
        root = place[name] = work / "in" / name
        new = {str(p.relative_to(folder)): p.resolve() for p in sorted(folder.rglob("*")) if p.is_file()} if folder else {}
        if extra := sorted(set(new) - set(files)):
            sys.exit(f"{name}: not in INPUTS: {extra}")
        by_file = {files[k]: p for k, p in new.items()}            # one input can have several names
        changed[name] = sorted(k for k, p in files.items() if p in by_file)
        if root.exists():
            continue
        for k, p in files.items():
            to, p = root / k, by_file.get(p, p)
            to.parent.mkdir(parents=True, exist_ok=True)
            try:
                if sys.platform != "darwin":                       # no fence there: a program must not reach the originals
                    raise OSError
                os.link(p, to)
            except OSError:
                shutil.copyfile(p, to)
        pairs = {str(root / k): p.stat().st_size for k, p in files.items() if p in by_file}
        for p, q in by_file.items():
            pairs.update(zip(digests(q), digests(p)))
        (work / f"{name}.hashes").write_text(json.dumps(pairs))
    return place, changed


def put(given, root, out, names):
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
        elif re.match(r"(/private)?/tmp/", a):
            n = Path(a).name
            a = str(root / names[n]) if n in names else str(out / n)
        a = "$D" if a == "DATA" else re.sub(r"\$\{D:.*", "$D", a)
        a = re.sub(r"^\$\{?(\w+)\}?$", lambda m: str(root / ALIAS[m[1]]) if m[1] in ALIAS else m[0], a)
        b = re.sub(FOLDER, lambda m: str(root), a)
        n = Path(b).name
        if b.startswith(f"{root}/") and not Path(b).exists():
            b = str(root / "S06") if "S06" in n else str(root / names[n]) if n in names else \
                str(root) if "." not in n and ("input" in a or not option and not done) else str(out / n)
        elif "/" not in b and b in names and not b.startswith("S0"):
            b = str(root / names[b])
        elif re.fullmatch(r"\w+", b) and (root / b).is_dir() and not Path(b).exists() and not option and not (done and done[-1].startswith("-")):
            b = str(root / b)                                      # a folder of the inputs by its bare name
        done.append(option + b)
    return done


# ---- running them

def once(s, name, home, work, names, printed, limit):
    """Run one step on the inputs called `name`. Returns its exit code, text, files and the inputs it opened."""
    out, repo, log, root, start = home / "OUT", home / "repo", home / "log", work / "in" / name, time.time()
    log.write_text("")
    args = put(s["given"], root, out, names)
    stdin = subprocess.DEVNULL
    if s["stdin"]:
        (home / "in").write_text(printed if s["stdin"] == "|" else Path(put([s["stdin"]], root, out, names)[0]).read_text(errors="replace"))
        stdin = open(home / "in")
    command = [sys.executable, "-P", "-s", "-B", str(HERE), "--child", str(log), str(work / f"{name}.hashes"), s["program"], *args]
    if sys.platform == "darwin":
        command = ["/usr/bin/sandbox-exec", "-p", FENCE % home.resolve(), *command]
    env = dict(PATH="/usr/bin:/bin", HOME=str(home / "home"), TMPDIR=str(out), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", LANG="en_US.UTF-8", MPLBACKEND="Agg",
               PYTHONHASHSEED="0")                                      # a set prints in the same order in every run
    with open(home / "o", "wb") as o, open(home / "e", "wb") as e:
        p = subprocess.Popen(command, cwd=repo, env=env, stdin=stdin, stdout=o, stderr=e, start_new_session=True)
        try:
            code = p.wait(limit)
        except subprocess.TimeoutExpired:
            code = "time"
        try:
            os.killpg(p.pid, 9)
        except (ProcessLookupError, PermissionError):
            pass
        p.wait()
    printed, files = (home / "o").read_text(errors="replace"), {}
    if s["stdout"]:
        to = Path(put([s["stdout"]], root, out, names)[0])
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
                    first = work / "repo" / f.relative_to(repo)
                    if first.exists():
                        shutil.copy2(first, f)
    clean = lambda t: t.replace(str(out), "$O").replace(str(home), "W").replace(str(root), "$D").replace(HOME, "~")
    paths = set(log.read_text(errors="replace").splitlines())
    opened = sorted(x[len(str(root)) + 1:] for x in paths if x.startswith(f"{root}/"))
    return dict(code=code, sec=round(time.time() - start, 1), out=clean(printed), err=clean((home / "e").read_text(errors="replace"))[-2000:],
                files={k: clean(v) for k, v in files.items()}, opened=opened, other="[another program]" in paths, args=clean(" ".join(args))), printed


def tail(s):
    """Names of the files that a step mentions: those with an ending and those in a temporary folder, such as "$(mktemp -d)/dev"."""
    words = [re.sub(r"^--[\w-]+=", "", a) for a in [*s["given"], s["stdin"] or "", s["stdout"] or ""]]
    return {Path(a).name for a in words if Path(a).suffix or "mktemp/" in a}


def reached(plain, k, changed):
    """Did step k open a corrected file, itself or through a step whose output it reads?"""
    return bool(changed & set(plain[k]["opened"])) or any(reached(plain, j, changed) for j in plain[k]["first"])


def late(steps, k):
    """Did a step whose output step k reads run out of time?"""
    return any(steps[j]["code"] == "time" or late(steps, j) for j in steps[k]["first"])


def run_block(home, work, names, all_steps, changed, limit, passes):
    """The wanted steps of a block, and before them the steps that write a file they name. Plain, corrected and, if needed, plain again.
    `passes` holds what an earlier call has done."""
    todo = []
    for k in range(len(all_steps) - 1, -1, -1):
        s = all_steps[k]
        if s["id"] is not None or any(tail(s) & tail(t) for t in todo if t["id"] is not None) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    todo, same = todo[::-1], lambda a, b: all((x["out"], x["files"]) == (y["out"], y["files"]) for x, y in zip(a, b))
    for name in ("plain", *changed, "again"):
        if name in passes or name == "again" and all(same(passes["plain"], p) for p in passes.values()):
            continue
        if name in changed and not any(reached(passes["plain"], k, set(changed[name])) for k in range(len(todo))):
            continue
        shutil.rmtree(home / "OUT", ignore_errors=True)
        (home / "OUT").mkdir()
        passes[name], printed, maker = [], "", {}
        for s in todo:
            k = len(passes[name])
            if name != "plain" and passes["plain"][k]["code"] == "time":
                passes[name].append(passes["plain"][k])            # too slow once is enough
                continue
            made = set(os.listdir(home / "OUT"))
            first = {maker[n] for n in tail(s) & made if n in maker} | ({k - 1} if s["stdin"] == "|" else set())
            try:
                r, printed = once(s, "plain" if name == "again" else name, home, work, names, printed, limit)
            except FileNotFoundError as e:
                r = dict(code="stdin", sec=0, out="", err=f"input missing: {Path(str(e.filename)).name}", files={}, opened=[], other=False, args="")
            for n in set(os.listdir(home / "OUT")) - made:
                maker[n] = k
            passes[name].append(r | dict(first=sorted(first)))
    return dict(steps=[dict(id=s["id"], program=s["program"]) for s in todo], passes=passes)


def run(work, inputs, fixes, reads, only, limit, jobs):
    programs, wanted, alone = chosen(reads, only)
    all_blocks, number = blocks(wanted, programs)
    work.mkdir(parents=True, exist_ok=True)
    place, changed = trees(inputs, fixes, work)
    old = work / "changed.json"
    old.write_text(json.dumps({**(json.loads(old.read_text()) if old.exists() else {}), **changed}))
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    (work / "runs").mkdir(exist_ok=True)
    if not (work / "repo").exists():
        (work / "repo").mkdir()
        tar = subprocess.run(["git", "archive", "HEAD"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(work / "repo")], input=tar, check=True)
    (work / "inputs.json").write_text(json.dumps(sorted(str(f.relative_to(place["plain"])) for f in place["plain"].rglob("*") if f.is_file())))
    corrected, todo = {k: v for k, v in changed.items() if k != "plain"}, queue.Queue()
    for n, (page, line, all_steps) in enumerate(all_blocks):
        f = work / "runs" / f"{n:04d}.json"
        before = json.loads(f.read_text()) if f.exists() else dict(page=page, line=line, done=[], passes={})
        if (before["page"], before["line"]) != (page, line):
            sys.exit("WORK holds runs of another revision or another --reads or --only. Take a new folder.")
        if set(corrected) - set(before["done"]):                   # a correction can be added later
            todo.put((n, all_steps, before))
    print(f"{len(number)} commands in {len(all_blocks)} blocks, {todo.qsize()} blocks to run", flush=True)
    print(f"not run, no command in a page: {len(alone)} programs", *alone, sep="\n  ", flush=True)

    def worker(i):
        home = work / f"w{i}"
        if not (home / "repo").exists():
            shutil.copytree(work / "repo", home / "repo")
            time.sleep(1)
        (home / "home").mkdir(exist_ok=True)
        while True:
            try:
                n, all_steps, before = todo.get_nowait()
            except queue.Empty:
                return
            try:
                now = run_block(home, work, names, all_steps, corrected, limit, before["passes"])
            except Exception as e:                                 # one odd block must not stop the others
                print("block", n, before["page"], before["line"], repr(e), flush=True)
                continue
            (work / "runs" / f"{n:04d}.json").write_text(json.dumps({**before, **now, "done": sorted({*before["done"], *corrected})}))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


# ---- sorting them

TEMP = re.compile(r"\btmp[a-z0-9_]{8}\b")
LONG = re.compile(r"-?\d+\.\d{8,}(?:[eE][-+]?\d+)?|-?\d(?:\.\d+)?[eE]-\d+")
NUMBER = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
P = re.compile(r"(?i)\bp(?:[ _=:<≤]|\s(?:shift|value)\s?)+\s*(0?\.\d+|1\.0+|[\d.]+e-\d+)")
WORD = re.compile(r"(?i)\b(not shown|shown|pass(?:es|ed)?|fail(?:s|ed)?|held|holds|supported|retired?|inconclusive|undecided|unclear|open|true|false|yes|no|"
                  r"confirmed|refuted|transferred|repeated|advances?|rejected|not met|met)\b")


def lines(text):
    """Lines of an output with long numbers cut to nine digits. Later digits can differ between two equal runs."""
    return LONG.sub(lambda m: f"{float(m[0]):.9g}", text).splitlines()


def texts(r):
    """What a run printed and wrote, by file. The random part of the name of a temporary file is cut."""
    found = {"": [r["out"]]}
    for name, text in r["files"].items():
        found.setdefault(TEMP.sub("tmp", name), []).append(text)
    return {name: "\n".join(sorted(t)) for name, t in found.items()}


def moved(a, b, c):
    """Does the corrected run b change a line that the two plain runs a and c share?"""
    a, b, c = texts(a), texts(b), texts(c or a)
    for name in set(a) | set(b):
        x, y, z = (lines(t.get(name, "")) for t in (a, b, c))
        if len(x) == len(y) == len(z):
            if any(p != q for p, q, r in zip(x, y, z) if p == r):
                return True
        elif x != y:
            return True
    return False


def difference(a, b):
    """The lines that differ, and what to look at first: a word of verdict, a p across .05, .025 or .01, a sign."""
    found, kind, a, b = [], set(), texts(a), texts(b)
    for name in sorted({*a, *b}):
        x, y = (lines(t.get(name, "")) for t in (a, b))
        d = [l for l in difflib.unified_diff(x, y, n=0, lineterm="") if not l.startswith(("---", "+++", "@@"))]
        found += ([f"[{name}]"] if name and d else []) + d
        for p, q in zip([l[1:] for l in d if l[0] == "-"], [l[1:] for l in d if l[0] == "+"]):
            if [w.lower() for w in WORD.findall(p)] != [w.lower() for w in WORD.findall(q)]:
                kind.add("word")
            if any((float(u) <= t) != (float(v) <= t) for u, v in zip(P.findall(p), P.findall(q)) for t in (.05, .025, .01)):
                kind.add("p")
            if any(float(u) * float(v) < 0 and max(abs(float(u)), abs(float(v))) > 1e-4 for u, v in zip(NUMBER.findall(p), NUMBER.findall(q))):
                kind.add("sign")
    return found, " ".join(sorted(kind))


def crashed(r):
    """Did the program end with an error message of Python? The start of a long one is cut."""
    return r["code"] not in (0, "time", "stdin") and re.search(r'Traceback|^  File "', r["err"], re.M) is not None


def verdict(block, k, name, changed):
    """(result, note) of one step under one correction."""
    plain = block["passes"]["plain"]
    a, b = plain[k], block["passes"].get(name, plain)[k]
    last = lambda r: (r["err"].strip().splitlines() or r["out"].strip().splitlines() or [""])[-1][:110]
    if a["code"] == "time":
        return "too slow", ""
    if a["code"] == "stdin" or isinstance(a["code"], int) and (a["code"] < 0 or crashed(a) or a["code"] and not a["opened"]):
        return "error", last(a)
    if not reached(plain, k, changed):
        return ("not known", "it starts another program") if a["other"] else ("not read", "")
    if b["code"] == "time" or late(block["passes"].get(name, plain), k):
        return "too slow", "on the corrected inputs only" if b["code"] == "time" else "an earlier step, on the corrected inputs only"
    if b["code"] != a["code"] and crashed(b):
        return "stops", last(b)
    if not moved(a, b, block["passes"].get("again", [None] * len(plain))[k]):
        return "same", ""
    return "differs", difference(a, b)[1]


def results(work, name):
    """One row for each command. In two blocks it counts as stops or differs, else as same, else as untested."""
    changed, rows = set(json.loads((work / "changed.json").read_text())[name]), {}
    real = set(json.loads((work / "inputs.json").read_text()))     # programs also try names that are not there
    rank = ("same", "differs", "stops")
    for f in sorted((work / "runs").glob("*.json")):
        block = json.loads(f.read_text())
        for k, s in enumerate(block["steps"]):
            if s["id"] is None or name not in block["done"]:
                continue
            a = block["passes"]["plain"][k]
            result, note = verdict(block, k, name, changed)
            if result in (*rank, "not read") and (own := OWN.findall(a["args"])):
                note = f"partly tested: {' '.join(own)} not filled in" + (f"; {note}" if note else "")
            row = dict(program=s["program"], arguments=a["args"], result=result, note=note, opened=" ".join(Path(x).name for x in a["opened"] if x in real),
                       page=block["page"], seconds=a["sec"], file=f.name, step=k)
            key = row["program"], row["arguments"]
            if key not in rows or (rank.index(result) if result in rank else -1) > (rank.index(rows[key]["result"]) if rows[key]["result"] in rank else -1):
                rows[key] = row
    return [rows[k] for k in sorted(rows)]


def table(work, name, out=None):
    rows = results(work, name)
    print(f"{name}: {len(rows)} commands,", ", ".join(f"{n} {k}" for k, n in Counter(r["result"] for r in rows).most_common()))
    for r in rows:
        if r["result"] in ("differs", "stops"):
            print(f'  {r["result"]:8}{r["program"]} {r["arguments"]}' + (f'  [{r["note"]}]' if r["note"] else ""))
    if out:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, ("program", "arguments", "result", "note", "opened", "page"), extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def show(work, name, part):
    for r in results(work, name):
        if part in r["program"] and r["result"] in ("differs", "stops"):
            passes = json.loads((work / "runs" / r["file"]).read_text())["passes"]
            print("##", r["program"], r["arguments"], "|", r["result"], r["note"])
            print("\n".join(difference(passes["plain"][r["step"]], passes[name][r["step"]])[0]))


def main():
    if sys.argv[1:2] == ["--child"]:
        return child(*sys.argv[2:])
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or later is needed")
    words, option = sys.argv[1:], dict(reads="", only="", limit="120", jobs="4")
    unfenced = "--unfenced" in words
    words = [w for w in words if w != "--unfenced"]
    for k in option:
        if f"--{k}" in words[:-1]:
            i = words.index(f"--{k}")
            option[k], words = words[i + 1], words[:i] + words[i + 2:]
    what, rest = (words[:1] or [""])[0], words[1:]
    if what == "list" and not rest:
        programs, wanted, alone = chosen(option["reads"], option["only"])
        for n, k in enumerate(blocks(wanted, programs)[1]):
            print(n, *k)
        print(f"no command in a page: {len(alone)} programs", *alone, sep="\n  ")
    elif what == "run" and len(rest) > 2 and all(re.match(r"[\w-]+=.", x) for x in rest[2:]):
        fixes = {k: Path(v).resolve() for k, v in (x.split("=", 1) for x in rest[2:])}
        if {"plain", "again"} & set(fixes) or not all(p.is_dir() for p in fixes.values()):
            sys.exit("a FOLDER is missing, or a correction is called plain or again")
        fence = sys.platform == "darwin" and subprocess.run(["/usr/bin/sandbox-exec", "-p", FENCE % "/tmp", "/usr/bin/true"], capture_output=True).returncode == 0
        if not fence and not unfenced:
            sys.exit("Nothing keeps the programs from the network and from your files here. Use a container and add --unfenced.")
        run(Path(rest[0]).resolve(), Path(rest[1]).resolve(), fixes, option["reads"], option["only"], float(option["limit"]), int(option["jobs"]))
        for name in fixes:
            table(Path(rest[0]), name)
    elif what == "table" and len(rest) in (2, 3):
        table(Path(rest[0]), *rest[1:])
    elif what == "show" and len(rest) == 3:
        show(Path(rest[0]), *rest[1:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
