"""Compare reviewed commands before and after one correction.

--run executes trusted study code. Use an isolated environment without credentials,
with the checkout and inputs mounted read-only. See recheck.md.
"""
import argparse
import csv
import difflib
import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
from itertools import islice
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = ("depth", "end", "compass-mag", "compass-acc", "compass-mixed")
# Allow imports next to the reviewed study, as the two published wrappers do.
RAW = """import runpy, sys, os
sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name='__main__')"""


def catalog(path):
    """Keep separate commands even if they run the same program."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)) or not {"program", "arguments"} <= set(fields):
            raise ValueError("Expected unique columns including program and arguments")
        result = {}
        for n, row in enumerate(reader, 1):
            key = row.get("id", str(n))
            if None in row or None in row.values() or not key or key in result:
                raise ValueError(f"Invalid row or duplicate id at record {n}")
            result[key] = row
    return result


def program_path(program):
    p = (ROOT / program).resolve()
    if not program.startswith("experiments/") or not p.is_relative_to(ROOT / "experiments"):
        raise ValueError("Only repository experiments can run")
    if p.suffix != ".py" or not p.is_file():
        raise ValueError("Missing Python program")
    return p


def arguments(text, data, out):
    """Substitute roots after splitting. Never interpret a shell command."""
    args = []
    for word in shlex.split(text):
        if any(c in word for c in "|;&<>*?\x60\\") or ".." in word.split("/"):
            raise ValueError("Requires manual replay")
        root, _, tail = word.partition("/")
        if root in ("$D", "$O"):
            base = data if root == "$D" else out
            path = (base / tail).resolve()
            if not path.is_relative_to(base) or "$" in tail:
                raise ValueError("Invalid path placeholder")
            if root == "$D" and not path.exists():
                raise FileNotFoundError(word)
            word = str(path)
        elif root == "experiments":
            path = (ROOT / word).resolve()
            if not path.is_relative_to(ROOT / "experiments") or "$" in tail:
                raise ValueError("Invalid repository path")
            word = str(path)
        elif "$" in word or word.startswith(("/", "~")) or ":" in word:
            raise ValueError("Unsupported argument")
        args.append(word)
    return args


def launch(mode):
    if mode == "end":
        return [str(ROOT / "tools/s06.py"), "run"]
    if mode in ("depth", "depth-raw"):
        # mended.py sets the worker start method on both sides of a depth replay.
        return [str(ROOT / "experiments/fault-audit/mended.py"), "run" if mode == "depth" else "raw"]
    if mode.startswith("compass-"):
        return [str(ROOT / "experiments/compass-audit/repaired.py"), mode.removeprefix("compass-")]
    return ["-c", RAW]


def evidence(mode, log, errors):
    """An unchanged printout alone cannot show that a repair reached the reader."""
    if mode == "end":
        trace = re.search(r"(?m)^s06\.py: sw\d\d_\d{3}[a-z]: ends at \d+ s, where the tag came off", errors)
        return "end reported" if trace else "unobserved"
    if mode == "depth":
        lines = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
        if any(line.endswith(" 1") for line in lines):
            return "applied"
        return "no fault" if lines else "unobserved"
    if mode.startswith("compass-"):
        return "applied" if re.search(r"(?m)^repaired sw14_(106b|114b|119b)$", errors) else "unobserved"
    return "input comparison" if mode == "inputs" else "baseline"


def once(program, text, data, mode, timeout):
    """Fresh process, home, working directory and output directory on every pass."""
    with tempfile.TemporaryDirectory(prefix="recheck-") as path:
        work = Path(path).resolve()
        out, log = work / "out", work / "depth.log"
        out.mkdir()
        try:
            args = arguments(text, data, out)
        except FileNotFoundError as exc:
            return {"status": "missing input", "error": str(exc)}
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "WINDIR") if k in os.environ}
        env.update(HOME=str(work), USERPROFILE=str(work), TMPDIR=str(work), TMP=str(work),
                   TEMP=str(work), MPLBACKEND="Agg", OMP_NUM_THREADS="1",
                   OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        if mode == "depth":
            env["MENDED_LOG"] = str(log)
        if mode == "end":
            env["S06_REPAIR"] = "end"
        cmd = [sys.executable, "-I", "-B", "-X", "utf8", *launch(mode), str(program), *args]
        # A child holding an inherited pipe open could otherwise defeat the timeout.
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            with subprocess.Popen(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                  stdout=stdout, stderr=stderr, start_new_session=True) as p:
                try:
                    p.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    if os.name == "posix":
                        try:
                            os.killpg(p.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                    else:
                        p.kill()
                    return {"status": "timeout"}
            stdout.seek(0)
            stderr.seek(0)
            output, errors = stdout.read(), stderr.read()

        def normalize(raw):
            s = raw.decode("utf-8").replace("\r\n", "\n")
            roots = {out: "$O", work: "$WORK", data: "$D", ROOT: "$REPO"}
            for folder in sorted(roots, key=lambda p: len(p.parts), reverse=True):
                for name in (repr(str(folder))[1:-1], str(folder), folder.as_posix()):
                    s = s.replace(name, roots[folder])
            return s

        stderr = normalize(errors)
        if p.returncode:
            reason = "missing input" if "FileNotFoundError:" in stderr else "error"
            return {"status": reason, "exit": p.returncode, "error": stderr.strip()[-400:]}
        files = {}
        for file in sorted(out.rglob("*")):
            if file.is_symlink() or not (file.is_dir() or file.is_file()):
                return {"status": "unsupported output"}
            if file.is_file():
                with file.open("rb") as stream:
                    files[file.relative_to(out).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
        return {"status": "ok", "trace": evidence(mode, log, stderr),
                "stdout": normalize(output), "files": files}


def compare(row, data, mode, other=None, timeout=300, verdict=None, details=False):
    """Compare only stable, successful pairs. A verdict needs its own explicit rule."""
    if row.get("first"):
        return {"status": "needs prerequisite", "first": row["first"]}
    text = row["arguments"]
    if mode == "inputs" and not any(x == "$D" or x.startswith("$D/") for x in shlex.split(text)):
        return {"status": "no data argument"}
    program = program_path(row["program"])
    runs = []
    for stage, root in (("raw", data), (mode, other or data)):
        driver = "depth-raw" if stage == "raw" and mode == "depth" else stage
        for repeat in range(2):
            result = once(program, text, root, driver, timeout)
            if result["status"] != "ok":
                return dict(result, stage=stage, attempt=repeat + 1)
            if repeat and result != runs[-1]:
                return {"status": "unstable", "stage": stage}
            if not repeat:
                runs.append(result)
    raw, changed = runs
    a, b = raw["stdout"], changed["stdout"]
    files = sorted(k for k in raw["files"].keys() | changed["files"].keys()
                   if raw["files"].get(k) != changed["files"].get(k))
    status = "differs" if a != b or files else "same"
    if not (a.strip() or b.strip() or raw["files"] or changed["files"]):
        status = "no output"
    elif changed["trace"] in ("no fault", "unobserved"):
        status = "no correction observed"
    report = dict(status=status, trace=changed["trace"], stdout_changed=a != b,
                  changed_files=files, verdict="unknown")
    if verdict and status in ("same", "differs"):
        x, y = verdict.findall(a), verdict.findall(b)
        if len(x) == len(y) == 1 and x[0] and y[0]:
            report.update(verdict="same" if x == y else "changed", before=x[0], after=y[0])
    if details:
        diff = difflib.unified_diff(a.split("\n"), b.split("\n"), "raw", mode, n=0, lineterm="")
        report["diff"] = list(islice(diff, 40))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path, help="reviewed commands.csv")
    parser.add_argument("--match", default="", help="list entries containing this text")
    parser.add_argument("--run", nargs="+", metavar="ID", help="explicit IDs to run (default: only list)")
    parser.add_argument("--data", type=Path, help="original input directory ($D)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--repair", choices=MODES, help="apply a published S06 repair in memory")
    group.add_argument("--against", type=Path, help="compare with a second prepared input directory")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per pass")
    parser.add_argument("--verdict", help="one capture group for a published decision line")
    parser.add_argument("--diff", action="store_true", help="include up to 40 lines of stdout diff")
    args = parser.parse_args()
    try:
        rows = catalog(args.table)
        pattern = re.compile(args.verdict, re.MULTILINE) if args.verdict else None
    except (OSError, ValueError, csv.Error, re.error) as exc:
        parser.error(str(exc))
    if pattern and pattern.groups != 1:
        parser.error("--verdict needs one capture group")
    if not args.run:
        for key, row in rows.items():
            item = dict(id=key, program=row["program"], arguments=row["arguments"],
                        first=row.get("first", ""), page=row.get("page", ""))
            if any(args.match in v for v in item.values()):
                print(json.dumps(item, ensure_ascii=False))
        return 0
    if args.match or args.timeout <= 0:
        parser.error("Use --match only for listing and a positive --timeout")
    if set(args.run) - rows.keys() or len(set(args.run)) != len(args.run):
        parser.error("Check for unknown or repeated IDs")
    if not args.data or not args.data.is_dir() or not (args.repair or args.against):
        parser.error("Specify --data and either --repair or --against")
    data = args.data.resolve()
    other = args.against.resolve() if args.against else None
    if other and (not other.is_dir() or other.samefile(data)):
        parser.error("Choose a different existing directory for --against")
    mode = args.repair or "inputs"
    incomplete = False
    for key in args.run:
        row = rows[key]
        try:
            result = compare(row, data, mode, other, args.timeout, pattern, args.diff)
        except (ValueError, OSError) as exc:
            result = {"status": "cannot run", "error": str(exc)}
        incomplete |= result["status"] not in ("same", "differs")
        print(json.dumps(dict(id=key, program=row["program"], arguments=row["arguments"],
                              page=row.get("page", ""), mode=mode, **result)), flush=True)
    return int(incomplete)


if __name__ == "__main__":
    sys.exit(main())
