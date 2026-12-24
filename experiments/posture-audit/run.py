"""Runs the audited commands as published and with the posture put right, and once more as published if the two differ.

  python3 run.py --lay FILES DATA               makes DATA, a folder of links with all the names of inputs.csv, from the files anywhere
                                                under FILES; it knows them by their checksums and says which are missing
  python3 run.py DATA [ID ...]                  all lists but the third
  python3 run.py DATA --tables COPY [ID ...]    the third list; tables.py makes COPY, in which the programs run for the second time

Run it from the top folder of a copy of the repository at bf37bffd4 to which experiments/nose-axis and experiments/posture-audit have
been added. Use a copy: some programs write files beside themselves. Without IDs all commands of commands.csv with a `ran` entry run,
one after another. Prints id, status, how many numbers of the page came out, and how many would by luck. Needs NumPy, SciPy, pandas,
openpyxl and xlrd, for a few programs also pygeomag and scikit-learn.

`ran` is one command or several joined by &&. $D is DATA, $W a folder of hard links to it that the program may write to, $F the same
with all files at its top, OUT a new empty folder. A program that stops before it finds an S06 file under $D gets $F in its place.
NAME=value goes to the environment. -O before a program: it runs without its own stops, assertions off and the lines of STOPS
replaced. -S: only those lines are replaced.
"""
import bisect
import csv
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWN = "experiments/posture-audit"
TABLE = Path("experiments/galapagos-ocean/extensions/dominica/retag_context.csv")
STOPS = {                                                          # how some programs stop themselves when a number is not the published one
    "raise ValueError('recheck the #509 sample')": "pass",
    "raise ValueError('April reproduction failed')": "pass",
    'raise ValueError(f"Check {label} against long-return.csv")': "pass",
    "((table, TABLE), (cases, CASES))": "((table, TABLE),)",         # in turn_credit.py, the checksum of a table that holds the angles
    "if not same(published, seen):": "if False:",
    "if not __debug__:": "if False:",
    "rebuilt = sample(streams, marks, name == 'screened')": "rebuilt = list(sample(streams, marks, name == 'screened'))",
    "\n        summarize(name, rows)": "\n        summarize(name, rebuilt if len(sys.argv) == 3 else rows)",
}
LIMIT = 600                                                        # seconds for one step


def links(data, to, flat):
    for f in sorted(p for p in data.rglob("*") if p.is_file()):
        for new in [to / f.relative_to(data)] + ([to / f.name] if flat else []):
            if not new.exists():
                new.parent.mkdir(parents=True, exist_ok=True)
                try:
                    os.link(os.path.realpath(f), new)
                except OSError:
                    shutil.copy2(f, new)


def lay(files, data):
    from hashlib import sha256
    sizes, found = {}, {}
    rows = list(csv.DictReader(open(HERE / "inputs.csv", newline="")))
    for r in rows:
        sizes.setdefault(int(r["bytes"]), set()).add(r["sha256"])
    for f in [p for p in files.rglob("*") if p.is_file()] + [Path(r["source"]) for r in rows if "/" in r["source"]]:
        if f.stat().st_size in sizes:
            found.setdefault(sha256(f.read_bytes()).hexdigest(), f)
    for r in rows:
        for name in r["names"].split() if r["sha256"] in found else []:
            (data / name).parent.mkdir(parents=True, exist_ok=True)
            (data / name).symlink_to(os.path.realpath(found[r["sha256"]]))
        if r["sha256"] not in found:
            print("missing:", r["source"], r["names"].split()[0])


def call(words, **more):
    """like subprocess.run, but the workers that a program starts end with it, also when the time is up or the run is broken off"""
    p = subprocess.Popen(words, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True, **more)
    try:
        out, err = p.communicate(timeout=LIMIT)
        return subprocess.CompletedProcess(words, p.returncode, out, err)
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        p.wait()


def run(line, mode, data, where, flat=False):
    """exit status, text, tables and the fields handed over, for the last step; where is the copy of the repository to run in"""
    line = line.replace("$D", "$F") if flat else line
    with tempfile.TemporaryDirectory() as folder:
        top = Path(folder)
        out = top / "OUT"
        out.mkdir()
        for mark in ("$W", "$F"):
            if mark in line:
                links(data, top / mark[1:], mark == "$F")
                if (top / mark[1:] / TABLE.name).exists():             # this one is a table of the repository
                    (top / mark[1:] / TABLE.name).unlink()
                    shutil.copy2(where / TABLE, top / mark[1:])
        fill = lambda x: x.replace("$D", str(data)).replace("$W", str(top / "W")).replace("$F", str(top / "F")).replace("OUT", str(out))
        fields, kept = set(), set()
        for step in line.split(" && "):
            words = shlex.split(step)
            free = words[0] if words[0] in ("-O", "-S") else ""
            words = words[bool(free):]
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", TMPDIR=str(out))
            while re.match(r"[A-Z_]+=", words[0]):
                name, value = words.pop(0).split("=", 1)
                env[name] = str(where / value)
            ways = {w: fill(words.pop(words.index(w) + 1)) for w in ("<", ">") if w in words}
            words = [w for w in words if w not in ways]
            program = where / words[0]
            before = {}
            try:
                for f in program.parent.glob("*.py") if free else []:
                    text = f.read_text()
                    if any(old in text for old in STOPS):
                        before[f] = f.read_bytes()
                        for old, new in STOPS.items():
                            text = text.replace(old, new)
                        f.write_text(text)
                p = call([sys.executable, *(["-O"] if free == "-O" else []), str(where / OWN / "turned.py"), mode, *map(fill, words)], cwd=where, env=env, stdin=open(ways["<"]) if "<" in ways else subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                return "time", "", {}, fields
            finally:
                for f, x in before.items():
                    f.write_bytes(x)
            if ">" in ways:
                Path(ways[">"]).write_text(p.stdout)
                kept.add(Path(ways[">"]).name)
            for m in re.finditer(r"^handed sw\S+ (\S+)$", p.stderr, re.M):
                fields |= set(m[1].split(","))
            if p.returncode:
                break
        tables = {str(f.relative_to(out)): f.read_text(errors="replace") for f in sorted(out.rglob("*")) if f.suffix in (".csv", ".txt", ".json", ".tsv", ".md") and f.name not in kept}
        def clean(s):                                                  # folders and run times out
            for x in (folder, data, where):
                s = s.replace(os.path.realpath(x), "").replace(str(x), "")
            s = re.sub(r"\b\d+(\.\d+)?\s*(s|sec|secs|seconds|min|minutes)\b(?=[^a-z]|$)(?=.*(elapsed|took|time))", "", s)
            s = re.sub(r"(?mi)^(\s*(?:loaded \d+ tags in|runtime)) \d+ s\b", r"\1", s)
            return re.sub(r"(elapsed|took|runtime|wall)[^\n]*", "", s)

        return p.returncode, clean(p.stdout), {k: clean(v) for k, v in tables.items()}, fields


def numbers(text):
    """number of a page -> its decimals and digits. Only numbers with three digits or more"""
    text = re.sub(r"\]\([^)]*\)|<[^>]*>|https?://\S+|\b\d{4}-\d\d-\d\d\b|\bT-?\d+\b|#\d+|sw\d+\S*|\b\d{2,3}[a-c]\b", " ", text)
    text = re.sub(r"[–×%°]", " ", text.replace("−", "-"))
    out = {}
    for m in re.findall(r"(?<![\w./#-])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)?(?:\.\d+)?(?![\w/]|\.\d|-\d)", text):
        s = m.replace(",", "").lstrip("+")
        digits = len(re.sub(r"\D", "", s).lstrip("0"))
        if digits >= 3 and not re.fullmatch(r"-?(19|20)\d\d", s):
            out[s] = abs(float(s)), len(s.split(".")[1]) if "." in s else 0, digits
    return out


def on_page(text, program, page):
    """how many numbers of the page and of the sections that show the command stand in the output, of how many, and by luck.
    By luck: the same numbers with the last digit moved by 3 to 7. Numbers of five digits count first, then of four and of three."""
    parts = [s for f in Path(".").rglob("*.md") if f.name not in ("LOG.md", "SOURCES.md", "DISCOVERY_REVIEWS.md") for s in re.split(r"(?m)^(?=#{1,4} )", f.read_text(errors="replace")) if program in s]
    want = numbers("\n".join(parts + ([Path(page).read_text(errors="replace")] if page else [])))
    have = sorted({abs(float(m.replace(",", ""))) for m in re.findall(r"(?<![\w.])[-+]?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)?(?:\.\d+)?(?:e[-+]?\d+)?", text.replace("−", "-")) if re.search(r"\d", m)})

    def has(x, d):
        for f in (1, 100, .01):
            a, b = (abs(x) - .5000001 * 10 ** -d) / f, (abs(x) + .5000001 * 10 ** -d) / f
            i = bisect.bisect_left(have, a)
            if i < len(have) and have[i] <= b:
                return True
        return False

    for least in (5, 4, 3):
        some = [(x, d) for x, d, n in want.values() if n >= least]
        found = sum(has(x, d) for x, d in some)
        luck = sum(has(x + k * 10 ** -d, d) for x, d in some for k in (3, -4, 5, -6, 7)) / 5
        good = found >= 2 and found - luck > 3 * (luck * (1 - luck / max(len(some), 1)) + .25) ** .5
        if good:
            break
    return good, f"{found} of {len(some)}, {luck:.1f} by luck"


def main():
    if sys.argv[1] == "--lay":
        return lay(*map(Path, sys.argv[2:4]))
    data, here, ids = Path(sys.argv[1]).resolve(), Path.cwd(), sys.argv[2:]
    copy = here
    if ids[:1] == ["--tables"]:
        copy, ids = Path(ids[1]).resolve(), ids[2:]
    for r in csv.DictReader(open(HERE / "commands.csv", newline="")):
        if not r["ran"] or (ids and r["id"] not in ids) or (r["list"] == "3") != (copy != here):
            continue
        raw, flat = run(r["ran"], "raw", data, here), False
        if raw[0] not in (0, "time") and not raw[3]:
            other = run(r["ran"], "raw", data, here, True)
            if other[3] or other[0] == 0:
                raw, flat = other, True
        numbers_ = ""
        if raw[0] == "time":
            status = "too long"
        elif copy == here and not raw[3] & {"pitch", "head", "roll", "Aw", "Mw"}:
            status = "input missing or error" if raw[0] else "reads no angle"
        elif raw[0]:
            status = "stops with an error"
        else:
            new = run(r["ran"], "whole" if copy != here or raw[3] & {"roll", "Aw", "Mw"} else "both", data, copy, flat)
            if new[0]:
                status = "too long" if new[0] == "time" else "stops on its own check"
            elif new[1:3] == raw[1:3]:
                status = "same output"
            else:
                status = "other output" if run(r["ran"], "raw", data, here, flat)[1:3] == raw[1:3] else "random"
            numbers_ = on_page(raw[1] + "\n".join(raw[2].values()), r["program"], r["page"])[1]
        print(r["id"], status, numbers_, sep=" | ", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    main()
